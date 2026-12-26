"""PartyGrid V8.1 cloud transport. Existing server.py remains the dependency-free LAN entry point."""
import asyncio, functools, json, os, threading, time, contextlib, re, secrets
from pathlib import Path
from urllib.parse import urlparse
from aiohttp import web, WSMsgType
import server as g

LIMIT=16000
MAX_STREAMS=96
STATIC={'index.html','tv.html','tv.js','tv.css','style.css','app.js','art.js','extra_drive.js','extra_table.js','extra_party.js','platform_art.js','v7_party.js','v7_table.js','v7_sports.js','v7_ui.js','v8_table.js','v8_stack.js','v8_bump.js','manifest.webmanifest','sw.js','icon.svg','icon-192.png','icon-512.png','local_p2p.js','local_worker.js','local-engine.zip'}
MIME={'.js':'application/javascript','.css':'text/css','.html':'text/html','.svg':'image/svg+xml','.webmanifest':'application/manifest+json','.png':'image/png','.zip':'application/zip'}
STATIC_ROUTES={'/':'index.html','/tv':'tv.html','/tv/':'tv.html'}
SAFE_PEER_FIELDS={'id','name','avatar','color','score','alive','finished','team','bot','ready'}
SLOW_MODES={'cards','bingo','ludo','chess','memory','trivia','mines','draw','relay'}

def dumps(obj):return json.dumps(obj,separators=(',',':'),ensure_ascii=False)
def response(obj,status=200):
    return web.Response(text=dumps(obj),content_type='application/json',headers={'Cache-Control':'no-store'},status=status)
def apply(a):
    if not isinstance(a,dict):raise ValueError('Invalid request')
    with g.lock:return g.Handler.api(None,a)

def state(code,token,view='',initial=False,host=''):
    with g.lock:
        r=g.rooms.get(code);p=g.auth(r,token)
        if not p:return None
        p['last']=g.now();g.finalize(r)
        s=g.snapshot(r,p)
        if not initial and r['phase']!='lobby':s.pop('catalog',None)
        if not initial and r['phase']=='lobby':s.pop('catalog',None)
        if s['phase']!='lobby':
            s.pop('game_config',None);s.pop('chat',None);s.pop('votes',None)
            if s.get('tournament'):s['tournament']={k:v for k,v in s['tournament'].items() if k!='history'}
        if view=='tv':
            s.pop('chat',None);s.pop('votes',None)
        if s.get('controller') and s['phase']!='lobby':
            s['players']=[q if q['id']==s['you'] else {k:v for k,v in q.items() if k in SAFE_PEER_FIELDS} for q in s['players']]
    if host.split(':')[0] in ('localhost','127.0.0.1'):
        port=host.rsplit(':',1)[-1] if ':' in host else os.environ.get('PORT','8765')
        s['lan_urls']=[f'http://{ip}:{port}' for ip in g.lan_ips()]
    return s

async def api_post(request):
    try:return response(apply(await request.json()))
    except (ValueError,TypeError,KeyError,AttributeError,OverflowError) as e:return response({'error':str(e) or 'Bad request'},400)
async def api_state(request):
    s=state(request.query.get('code',''),request.headers.get('X-Party-Token',''),request.query.get('view',''),True,request.host)
    return response(s if s else {'error':'Room or session expired'},200 if s else 404)
async def catalog(request):return response(g.MODES)
async def health(request):return response({'ok':True,'transport':'websocket-v8.1','local_transport':'webrtc-browser-v9'})
@functools.lru_cache(maxsize=64)
def make_qr(url):
    qr=g.QRCode(None,g.QRErrorCorrectLevel.M);qr.addData(url);qr.make();n=qr.getModuleCount()
    p=''.join(f'M{x+4},{y+4}h1v1h-1z' for y in range(n) for x in range(n) if qr.isDark(y,x))
    return f'<svg xmlns="http://www.w3.org/2000/svg" viewBox="0 0 {n+8} {n+8}" shape-rendering="crispEdges"><rect width="100%" height="100%" fill="white"/><path fill="#101827" d="{p}"/></svg>'
async def qr(request):
    url=request.query.get('url','');parsed=urlparse(url)
    if len(url)>256 or parsed.scheme not in ('http','https') or not parsed.hostname or not parsed.query.startswith('room='):raise web.HTTPBadRequest()
    try:data=await asyncio.to_thread(make_qr,url)
    except Exception:raise web.HTTPBadRequest()
    return web.Response(text=data,content_type='image/svg+xml',headers={'Cache-Control':'no-cache'})
async def static(request):
    path=request.path;name=STATIC_ROUTES.get(path,path[1:])
    if name not in STATIC and not (name.startswith('thumb-') and name.endswith('.png') and name[6:-4] in g.MODES):raise web.HTTPNotFound()
    file=g.ROOT/name
    if not file.is_file():raise web.HTTPNotFound()
    return web.FileResponse(file,headers={'Content-Type':MIME.get(file.suffix,'application/octet-stream'),'Cache-Control':'no-cache'})
async def websocket(request):
    # Tokens travel in the first encrypted message, never in the URL.
    origin=request.headers.get('Origin','')
    if origin and urlparse(origin).netloc.lower()!=request.host.lower():raise web.HTTPForbidden()
    streams=request.app['streams']
    if len(streams)>=MAX_STREAMS:raise web.HTTPServiceUnavailable()
    ws=web.WebSocketResponse(heartbeat=25,compress=True,max_msg_size=LIMIT)
    streams.add(ws);publisher=None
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
        # Repeated state frames push updates without opening a new HTTP request.
        await ws.send_str(dumps({'type':'state','state':initial}))
        async def publish():
            previous_phase=initial['phase']
            while not ws.closed:
                interval=.28 if previous_phase!='playing' else .135 if initial['controller'] else .080
                await asyncio.sleep(interval)
                s=state(code,token,view,False,request.host)
                if s is None:
                    await ws.send_str(dumps({'type':'error','error':'Room or session expired'}));await ws.close(code=1008);return
                previous_phase=s['phase']
                if previous_phase=='playing' and s['mode'] in SLOW_MODES:await asyncio.sleep(.10)
                # One latest snapshot at a time; never accumulate an unbounded send queue.
                await asyncio.wait_for(ws.send_str(dumps({'type':'state','state':s})),timeout=5)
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
                if m.get('type')!='op':continue
                a=m.get('action')
                if not isinstance(a,dict) or a.get('op') in ('create','join','spectate'):raise ValueError('Invalid stream operation')
                a={**a,'code':code,'token':token};result=apply(a)
                if m.get('rid') is not None:await ws.send_str(dumps({'type':'ack','rid':m['rid'],'result':result}))
            except (ValueError,TypeError,KeyError,AttributeError,OverflowError) as e:
                if isinstance(locals().get('m'),dict) and m.get('rid') is not None:await ws.send_str(dumps({'type':'ack','rid':m['rid'],'error':str(e) or 'Bad request'}))
    except (asyncio.TimeoutError,ConnectionError,ValueError,TypeError):pass
    finally:
        if publisher:
            publisher.cancel()
            with contextlib.suppress(asyncio.CancelledError,Exception):await publisher
        streams.discard(ws)
        with contextlib.suppress(Exception):await ws.close()
    return ws

async def local_signal(request):
    """Rendezvous only. Never receives room passwords, game state or game input."""
    origin=request.headers.get('Origin','')
    if origin and urlparse(origin).netloc.lower()!=request.host.lower():raise web.HTTPForbidden()
    registry=request.app['local_signals'];clients=request.app['signal_clients']
    if len(clients)>=192:raise web.HTTPServiceUnavailable()
    ws=web.WebSocketResponse(max_msg_size=24000,compress=False)
    clients.add(ws);room=None;peer=None;role=None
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
            if code in registry or len(registry)>=64:
                await ws.send_json({'type':'error','error':'Local room already registered or signaling server full'});return ws
            room={'host':ws,'peers':{},'code':code};registry[code]=room
            await ws.send_json({'type':'registered','code':code})
        elif role=='join':
            room=registry.get(code)
            if not room or room['host'].closed:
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
        clients.discard(ws)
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

def create_app():
    app=web.Application(client_max_size=LIMIT)
    app['streams']=set();app['local_signals']={};app['signal_clients']=set()
    app.router.add_post('/api',api_post);app.router.add_get('/api/state',api_state);app.router.add_get('/api/catalog',catalog);app.router.add_get('/api/qr',qr);app.router.add_get('/health',health);app.router.add_get('/ws',websocket);app.router.add_get('/local-signal',local_signal);app.router.add_get('/{tail:.*}',static)
    return app
if __name__=='__main__':
    threading.Thread(target=g.loop,daemon=True).start()
    web.run_app(create_app(),host='0.0.0.0',port=int(os.getenv('PORT','8765')),access_log=None)
