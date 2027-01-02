"""Dependency-free LAN HTTP adapter."""
import json,os,threading,gzip
from http.server import BaseHTTPRequestHandler,ThreadingHTTPServer
from urllib.parse import urlparse,parse_qs
from . import engine as g,runtime,__version__
from .assets import resolve_asset,mime
from .qrencoder import QRCode,QRErrorCorrectLevel
from .access import Limited,TrafficBudget
budget=TrafficBudget()
class BoundedLANServer(ThreadingHTTPServer):
    daemon_threads=True
    allow_reuse_address=True
    def __init__(self,*args,**kwargs):
        self.slots=threading.BoundedSemaphore(64)
        super().__init__(*args,**kwargs)
    def process_request(self,request,client_address):
        if not self.slots.acquire(blocking=False):
            try:request.sendall(b'HTTP/1.1 503 Service Unavailable\r\nConnection: close\r\nContent-Length: 0\r\n\r\n')
            except OSError:pass
            self.shutdown_request(request);return
        try:super().process_request(request,client_address)
        except BaseException:self.slots.release();raise
    def process_request_thread(self,request,client_address):
        try:super().process_request_thread(request,client_address)
        finally:self.slots.release()

class Handler(BaseHTTPRequestHandler):
    protocol_version='HTTP/1.1'
    def setup(self):
        self.request.settimeout(15)
        super().setup()
    def end_headers(self):
        self.send_header('X-Content-Type-Options','nosniff')
        self.send_header('Referrer-Policy','no-referrer')
        self.send_header('X-Frame-Options','SAMEORIGIN')
        super().end_headers()
    def log_message(self,*args):pass
    def sendjson(self,val,status=200,traffic=False):
        b=json.dumps(val,separators=(',',':'),ensure_ascii=False).encode();raw_size=len(b);compressed=len(b)>1024 and 'gzip' in self.headers.get('Accept-Encoding','').lower()
        if compressed:b=gzip.compress(b,compresslevel=3)
        if traffic:
            with runtime.lock:g.record_traffic(raw_size,len(b))
        self.send_response(status);self.send_header('Content-Type','application/json');self.send_header('Cache-Control','no-store');self.send_header('Vary','Accept-Encoding')
        if compressed:self.send_header('Content-Encoding','gzip')
        self.send_header('Content-Length',str(len(b)));self.end_headers();self.wfile.write(b)
    def do_GET(self):
        u=urlparse(self.path)
        if u.path=='/api/state':
            if not budget.allow(self.client_address[0],self.headers.get('X-Party-Token',''),'state'):
                return self.sendjson({'error':'Too many requests','retry':True},429)
            q=parse_qs(u.query)
            with runtime.lock:
                code=q.get('code',[''])[0].upper();r=g.rooms.get(code)
                initial=q.get('compact',[''])[0]!='1' or q.get('initial',[''])[0]=='1'
                data=g.transport_state(code,self.headers.get('X-Party-Token',''),q.get('view',[''])[0],initial)
            if data is None:return self.sendjson({'error':'Room or session expired'},404)
            host=self.headers.get('Host','').split(':')[0].lower()
            if host in ('localhost','127.0.0.1'):
                data['lan_urls']=[f'http://{ip}:{self.server.server_port}' for ip in runtime.lan_ips()]
            return self.sendjson(data,traffic=True)
        if u.path=='/api/qr':
            q=parse_qs(u.query);url=q.get('url',[''])[0];parsed=urlparse(url)
            if len(url)>256 or parsed.scheme not in ('http','https') or not parsed.hostname or not parsed.query.startswith('room='):
                self.send_error(400);return
            qr=QRCode(None,QRErrorCorrectLevel.M);qr.addData(url);qr.make();n=qr.getModuleCount()
            path=''.join(f'M{x+4},{y+4}h1v1h-1z' for y in range(n) for x in range(n) if qr.isDark(y,x))
            b=f'<svg xmlns="http://www.w3.org/2000/svg" viewBox="0 0 {n+8} {n+8}" shape-rendering="crispEdges"><rect width="100%" height="100%" fill="white"/><path fill="#101827" d="{path}"/></svg>'.encode()
            self.send_response(200);self.send_header('Content-Type','image/svg+xml');self.send_header('Content-Length',str(len(b)));self.end_headers();self.wfile.write(b);return
        if u.path=='/api/catalog':return self.sendjson(g.MODES)
        if u.path=='/health':return self.sendjson({'ok':True,'version':__version__})
        if u.path=='/metrics':
            with runtime.lock:m=g.metrics()
            return self.sendjson(m)
        file=resolve_asset(u.path)
        if not file:self.send_error(404);return
        b=file.read_bytes();self.send_response(200);self.send_header('Content-Type',mime(file));self.send_header('Cache-Control','no-cache');self.send_header('Content-Length',str(len(b)));self.end_headers();self.wfile.write(b)
    def do_POST(self):
        if self.path!='/api':self.send_error(404);return
        if not budget.allow(self.client_address[0]):
            self.close_connection=True;return self.sendjson({'error':'Too many requests','retry':True},429)
        try:
            n=int(self.headers.get('Content-Length','0'))
            if n>80000 or n<0:self.close_connection=True;raise ValueError('Request too large')
            a=json.loads(self.rfile.read(n))
            if n>16000 and (not isinstance(a,dict) or a.get('op')!='content_pack'):raise ValueError('Request too large')
            if isinstance(a,dict) and a.get('token') and not budget.allow(self.client_address[0],a['token']):
                return self.sendjson({'error':'Too many requests','retry':True},429)
            with runtime.lock:
                result=g.api(a,source=runtime.client_source(self.client_address[0]))
            self.sendjson(result)
        except Limited as e:self.sendjson({'error':str(e),'retry':True},429)
        except (ValueError,TypeError,KeyError,AttributeError,OverflowError) as e:self.sendjson({'error':str(e) or 'Bad request'},400)

def run():
    stop=threading.Event();worker=threading.Thread(target=runtime.loop,args=(stop,),daemon=True);worker.start()
    port=int(os.environ.get('PORT','8765'));srv=BoundedLANServer(('0.0.0.0',port),Handler)
    print(f'PartyGrid is running! PC: http://localhost:{port}',flush=True)
    for ip in runtime.lan_ips():print(f'Same Wi-Fi: http://{ip}:{port}',flush=True)
    try:srv.serve_forever()
    except KeyboardInterrupt:pass
    finally:
        srv.server_close();stop.set();worker.join(timeout=3)

if __name__ == "__main__":
    run()
