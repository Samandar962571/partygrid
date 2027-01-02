"""PartyGrid V8.1 cloud transport. Existing server.py remains the dependency-free LAN entry point."""
import asyncio, functools, json, os, threading, time, contextlib, re, secrets
from pathlib import Path
from urllib.parse import urlparse
from aiohttp import web, WSMsgType
from . import engine as g,runtime,__version__
from .assets import WEB_ROOT,resolve_asset,mime
from .qrencoder import QRCode,QRErrorCorrectLevel
from .access import AdmissionGuard,Limited,TrafficBudget

HTTP_BUDGET=TrafficBudget()
LIMIT=80000
MAX_STREAMS=96
# Search metadata identifies the official hosted site, never a LAN/private host.
PUBLIC_HOST='partygrid.onrender.com'
def official_host(request):
    # Render forwards the original Host header. Never derive sitemap/canonical
    # URLs from an untrusted request Host or forwarded host header.
    return request.host.lower() in (PUBLIC_HOST, PUBLIC_HOST+':443')

async def robots(request):
    if not official_host(request):
        return web.Response(text='User-agent: *\nDisallow: /\n',content_type='text/plain')
    return web.FileResponse(WEB_ROOT/'robots.txt',headers={'Content-Type':'text/plain; charset=utf-8','Cache-Control':'no-cache'})

async def sitemap(request):
    if not official_host(request):raise web.HTTPNotFound()
    return web.FileResponse(WEB_ROOT/'sitemap.xml',headers={'Content-Type':'application/xml; charset=utf-8','Cache-Control':'no-cache'})
SLOW_MODES={'cards','bingo','ludo','chess','memory','trivia','mines','draw','relay'}

def dumps(obj):return json.dumps(obj,separators=(',',':'),ensure_ascii=False)
def response(obj,status=200):
    return web.Response(text=dumps(obj),content_type='application/json',headers={'Cache-Control':'no-store','X-Robots-Tag':'noindex'},status=status)
def apply(a,source=None):
    if not isinstance(a,dict):raise ValueError('Invalid request')
    with runtime.lock:return g.api(a,source=source)

def state(code,token,view='',initial=False,host=''):
    with runtime.lock:
        s=g.transport_state(code,token,view,initial)
        if s is None:return None
    if host.split(':')[0] in ('localhost','127.0.0.1'):
        port=host.rsplit(':',1)[-1] if ':' in host else os.environ.get('PORT','8765')
        s['lan_urls']=[f'http://{ip}:{port}' for ip in runtime.lan_ips()]
    return s

def request_source(request):
    peer=request.transport.get_extra_info('peername') if request.transport else None
    return runtime.client_source(peer[0] if peer else request.remote,request.headers,proxy=True)

def delta_frame(previous,current,base,rev):
    """Patch already-redacted snapshots; no patch can read the engine room."""
    old,cur=previous.get('data',{}),current.get('data',{})
    return {'type':'delta','base':base,'rev':rev,
        'set':{k:v for k,v in current.items() if k!='data' and (k not in previous or previous[k]!=v)},
        'remove':[k for k in previous if k!='data' and k not in current],
        'dataSet':{k:v for k,v in cur.items() if k not in old or old[k]!=v},
        'dataRemove':[k for k in old if k not in cur]}

def delta_empty(frame):
    return not any(frame[k] for k in ('set','remove','dataSet','dataRemove'))

def metric_traffic(full_size,payload_size,delta=False):
    with runtime.lock:g.record_traffic(full_size,payload_size,delta)

async def api_post(request):
    source=request_source(request)
    if not HTTP_BUDGET.allow(source):return response({'error':'Too many requests','retry':True},429)
    try:
        raw=await request.read();a=json.loads(raw)
        if len(raw)>16000 and (not isinstance(a,dict) or a.get('op')!='content_pack'):raise ValueError('Request too large')
        if isinstance(a,dict) and a.get('token') and not HTTP_BUDGET.allow(source,a['token']):
            return response({'error':'Too many requests','retry':True},429)
        return response(apply(a,source))
    except Limited as e:return response({'error':str(e),'retry':True},429)
    except (ValueError,TypeError,KeyError,AttributeError,OverflowError) as e:return response({'error':str(e) or 'Bad request'},400)
async def api_state(request):
    if not HTTP_BUDGET.allow(request_source(request),request.headers.get('X-Party-Token',''),'state'):
        return response({'error':'Too many requests','retry':True},429)
    s=state(request.query.get('code','').upper(),request.headers.get('X-Party-Token',''),request.query.get('view',''),request.query.get('compact')!='1',request.host)
    if s is not None:
        body=dumps(s);metric_traffic(len(body.encode('utf-8')),len(body.encode('utf-8')))
    return response(s if s else {'error':'Room or session expired'},200 if s else 404)
async def catalog(request):return response(g.MODES)
async def health(request):return response({'ok':True,'transport':'websocket','local_transport':'webrtc-browser','version':__version__})
async def metrics(request):
    with runtime.lock:m=g.metrics()
    return response(m)
@functools.lru_cache(maxsize=64)
def make_qr(url):
    qr=QRCode(None,QRErrorCorrectLevel.M);qr.addData(url);qr.make();n=qr.getModuleCount()
    p=''.join(f'M{x+4},{y+4}h1v1h-1z' for y in range(n) for x in range(n) if qr.isDark(y,x))
    return f'<svg xmlns="http://www.w3.org/2000/svg" viewBox="0 0 {n+8} {n+8}" shape-rendering="crispEdges"><rect width="100%" height="100%" fill="white"/><path fill="#101827" d="{p}"/></svg>'
async def qr(request):
    url=request.query.get('url','');parsed=urlparse(url)
    if len(url)>256 or parsed.scheme not in ('http','https') or not parsed.hostname or not parsed.query.startswith('room='):raise web.HTTPBadRequest()
    try:data=await asyncio.to_thread(make_qr,url)
    except Exception:raise web.HTTPBadRequest()
    return web.Response(text=data,content_type='image/svg+xml',headers={'Cache-Control':'no-cache','X-Robots-Tag':'noindex'})
async def static(request):
    file=resolve_asset(request.path)
    if not file:raise web.HTTPNotFound()
    headers={'Content-Type':mime(file),'Cache-Control':'no-cache'}
    # Invite URLs can carry private room codes. Return normal HTML so the
    # existing join flow works, but instruct crawlers not to index these URLs.
    if file.suffix.lower()=='.html' and (request.query_string or not official_host(request)):
        headers['X-Robots-Tag']='noindex'
    return web.FileResponse(file,headers=headers)
async def websocket(request):
    # Tokens travel in the first encrypted message, never in the URL.
    origin=request.headers.get('Origin','')
    if origin and urlparse(origin).netloc.lower()!=request.host.lower():raise web.HTTPForbidden()
    streams=request.app['streams'];sources=request.app['stream_sources'];source=request_source(request)
    if len(streams)>=MAX_STREAMS or sum(v==source for v in sources.values())>=24:raise web.HTTPServiceUnavailable()
    ws=web.WebSocketResponse(heartbeat=25,compress=True,max_msg_size=LIMIT)
    streams.add(ws);sources[ws]=source;publisher=None
    try:
        await ws.prepare(request)
        first=await asyncio.wait_for(ws.receive(),timeout=8)
        if first.type!=WSMsgType.TEXT:await ws.close(code=1008);return ws
        hello=json.loads(first.data)
        if not isinstance(hello,dict) or hello.get('type')!='auth':await ws.close(code=1008);return ws
        code=str(hello.get('code','')).upper();token=str(hello.get('token',''));view='tv' if hello.get('view')=='tv' else ''
        initial=state(code,token,view,True,request.host)
        if initial is None:
            await ws.send_str(dumps({'type':'error','error':'Room or session expired'}));await ws.close(code=1008);return ws
        # Older clients get exactly the legacy full-frame protocol. Opt-in
        # clients receive only viewer-redacted deltas, with a revision and a
        # periodic full frame (also on phase/round transitions or resync).
        delta_enabled=hello.get('delta')==1
        rev=1;previous=initial;last_full=time.monotonic();resync_requested=False
        first=dumps({'type':'state','state':initial,**({'rev':rev} if delta_enabled else {})})
        await ws.send_str(first);metric_traffic(len(first.encode("utf-8")),len(first.encode("utf-8")))
        async def publish():
            nonlocal rev,previous,last_full,resync_requested
            while not ws.closed:
                interval=.28 if previous['phase']!='playing' else .135 if previous['controller'] else .080
                if previous['phase']=='playing' and previous['mode'] in SLOW_MODES:interval+=.10
                await asyncio.sleep(interval)
                resync=resync_requested;resync_requested=False
                s=state(code,token,view,resync,request.host)
                if s is None:
                    await ws.send_str(dumps({'type':'error','error':'Room or session expired'}));await ws.close(code=1008);return
                full={'type':'state','state':s}
                if delta_enabled:full['rev']=rev+1
                full_payload=dumps(full);payload=full_payload;is_delta=False
                full_size=len(full_payload.encode('utf-8'));payload_size=full_size
                t=time.monotonic()
                transition=any(previous.get(k)!=s.get(k) for k in ('phase','mode','round_id','spectator','controller'))
                if delta_enabled and not transition and not resync and t-last_full<5:
                    patch=delta_frame(previous,s,rev,rev+1)
                    if delta_empty(patch):
                        continue
                    candidate=dumps(patch)
                    candidate_size=len(candidate.encode('utf-8'))
                    if candidate_size<full_size:
                        payload=candidate;payload_size=candidate_size;is_delta=True
                # Back-pressure: one latest snapshot at a time, no send queue.
                await asyncio.wait_for(ws.send_str(payload),timeout=5)
                metric_traffic(full_size,payload_size,is_delta)
                if not is_delta:last_full=t
                rev+=1;previous=s
        publisher=asyncio.create_task(publish())
        def close_on_error(task):
            if not task.cancelled() and task.exception() is not None and not ws.closed:asyncio.create_task(ws.close())
        publisher.add_done_callback(close_on_error)
        window=time.monotonic();count=0
        async for message in ws:
            if message.type!=WSMsgType.TEXT:continue
            t=time.monotonic()
            if t-window>=1:window=t;count=0
            count+=1
            if count>75:await ws.close(code=1008,message=b'rate limit');break
            m=None
            try:
                m=json.loads(message.data)
                if not isinstance(m,dict):raise ValueError('Invalid message')
                if m.get('type')=='ping':
                    await ws.send_str(dumps({'type':'pong','stamp':m.get('stamp')}));continue
                if m.get('type')=='resync' and delta_enabled:
                    resync_requested=True;continue
                if m.get('type')!='op':continue
                a=m.get('action')
                if len(message.data.encode('utf-8'))>16000 and (not isinstance(a,dict) or a.get('op')!='content_pack'):raise ValueError('Request too large')
                if not isinstance(a,dict) or a.get('op') in ('create','join','spectate'):raise ValueError('Invalid stream operation')
                a={**a,'code':code,'token':token};result=apply(a,source)
                if m.get('rid') is not None:await ws.send_str(dumps({'type':'ack','rid':m['rid'],'result':result}))
            except (ValueError,TypeError,KeyError,AttributeError,OverflowError) as e:
                if isinstance(locals().get('m'),dict) and m.get('rid') is not None:await ws.send_str(dumps({'type':'ack','rid':m['rid'],'error':str(e) or 'Bad request'}))
    except (asyncio.TimeoutError,ConnectionError,ValueError,TypeError):pass
    finally:
        if publisher:
            publisher.cancel()
            with contextlib.suppress(asyncio.CancelledError,Exception):await publisher
        streams.discard(ws);sources.pop(ws,None)
        with contextlib.suppress(Exception):await ws.close()
    return ws

async def local_signal(request):
    """Rendezvous only. Never receives room passwords, game state or game input."""
    origin=request.headers.get('Origin','')
    if origin and urlparse(origin).netloc.lower()!=request.host.lower():raise web.HTTPForbidden()
    registry=request.app['local_signals'];clients=request.app['signal_clients'];sources=request.app['signal_sources'];guard=request.app['signal_guard'];source=request_source(request)
    if len(clients)>=192 or sum(v==source for v in sources.values())>=32:raise web.HTTPServiceUnavailable()
    ws=web.WebSocketResponse(max_msg_size=24000,compress=False)
    clients.add(ws);sources[ws]=source;room=None;peer=None;role=None
    try:
        await ws.prepare(request)
        first=await asyncio.wait_for(ws.receive(),timeout=10)
        if first.type!=WSMsgType.TEXT:return ws
        hello=json.loads(first.data)
        if not isinstance(hello,dict):return ws
        code=str(hello.get('code','')).upper();role=hello.get('type')
        if not re.fullmatch('[A-Z2-9]{6}',code):
            await ws.send_json({'type':'error','error':'Enter a valid six-character Local room code'});return ws
        if role=='host':
            try:guard.create(source,registry,time.monotonic())
            except Limited as exc:await ws.send_json({'type':'error','error':str(exc)});return ws
            if code in registry or len(registry)>=64:
                await ws.send_json({'type':'error','error':'Local room already registered or signaling server full'});return ws
            room={'host':ws,'peers':{},'code':code,'_admission_source':source};registry[code]=room
            await ws.send_json({'type':'registered','code':code})
        elif role=='join':
            room=registry.get(code)
            try:guard.join(source,bool(room),code,time.monotonic())
            except Limited as exc:await ws.send_json({'type':'error','error':str(exc)});return ws
            if not room or room['host'].closed:
                if room and registry.get(code) is room:registry.pop(code,None)
                guard.failed_join(source,False,code,time.monotonic())
                await ws.send_json({'type':'error','error':'Local room is not available. Ask the host to keep the tab open.'});return ws
            if len(room['peers'])>=16:
                await ws.send_json({'type':'error','error':'Local signaling room full'});return ws
            peer=secrets.token_urlsafe(9);room['peers'][peer]=ws
            await ws.send_json({'type':'joined','peer':peer})
            await room['host'].send_json({'type':'peer_join','peer':peer})
        else:return ws
        count=0;window=time.monotonic()
        async for msg in ws:
            if msg.type!=WSMsgType.TEXT:continue
            now=time.monotonic()
            if now-window>=1:count=0;window=now
            count+=1
            if count>90:await ws.close(code=1008);break
            try:m=json.loads(msg.data)
            except ValueError:continue
            if not isinstance(m,dict) or m.get('type') not in ('offer','answer','ice'):continue
            typ=m['type']
            if typ in ('offer','answer'):
                value=m.get('description')
                if not isinstance(value,dict) or value.get('type')!=typ or not isinstance(value.get('sdp'),str) or len(value['sdp'])>18000:continue
                body={'type':typ,'description':{'type':typ,'sdp':value['sdp']}}
            else:
                value=m.get('candidate')
                if not isinstance(value,dict) or not isinstance(value.get('candidate'),str) or len(value['candidate'])>2048:continue
                body={'type':typ,'candidate':{k:value[k] for k in ('candidate','sdpMid','sdpMLineIndex','usernameFragment') if k in value}}
            if role=='host':
                key=str(m.get('peer',''));dest=room['peers'].get(key)
                if dest and not dest.closed and typ!='answer':
                    with contextlib.suppress(ConnectionError):await dest.send_json({**body,'peer':key})
            elif role=='join' and not room['host'].closed and typ!='offer':
                with contextlib.suppress(ConnectionError):await room['host'].send_json({**body,'peer':peer})
    except (asyncio.TimeoutError,ConnectionError,ValueError,TypeError):pass
    finally:
        clients.discard(ws);sources.pop(ws,None)
        if room:
            if role=='host' and room.get('host') is ws:
                if registry.get(room['code']) is room:registry.pop(room['code'],None)
                for p in list(room['peers'].values()):
                    with contextlib.suppress(Exception):await p.close()
            elif peer:
                room['peers'].pop(peer,None)
                if not room['host'].closed:
                    with contextlib.suppress(Exception):await room['host'].send_json({'type':'peer_signal_closed','peer':peer})
        with contextlib.suppress(Exception):await ws.close()
    return ws

@web.middleware
async def security_headers(request, handler):
    try:
        response = await handler(request)
    except web.HTTPException as exc:
        response = exc
        response.headers.update({'X-Content-Type-Options':'nosniff','Referrer-Policy':'no-referrer','X-Frame-Options':'SAMEORIGIN'})
        raise
    if not response.prepared:
        response.headers.update({'X-Content-Type-Options':'nosniff','Referrer-Policy':'no-referrer','X-Frame-Options':'SAMEORIGIN'})
    return response

def create_app():
    app=web.Application(client_max_size=LIMIT, middlewares=[security_headers])
    app['streams']=set();app['stream_sources']={};app['local_signals']={};app['signal_clients']=set();app['signal_sources']={};app['signal_guard']=AdmissionGuard()
    app.router.add_post('/api',api_post);app.router.add_get('/api/state',api_state);app.router.add_get('/api/catalog',catalog);app.router.add_get('/api/qr',qr);app.router.add_get('/health',health);app.router.add_get('/metrics',metrics);app.router.add_get('/ws',websocket);app.router.add_get('/local-signal',local_signal);app.router.add_get('/robots.txt',robots);app.router.add_get('/sitemap.xml',sitemap);app.router.add_get('/{tail:.*}',static)
    return app
def run():
    stop=threading.Event();worker=threading.Thread(target=runtime.loop,args=(stop,),daemon=True);worker.start()
    try:web.run_app(create_app(),host='0.0.0.0',port=int(os.getenv('PORT','8765')),access_log=None)
    finally:stop.set();worker.join(timeout=3)

if __name__ == "__main__":
    run()
