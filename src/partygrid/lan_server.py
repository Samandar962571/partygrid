"""Dependency-free LAN HTTP adapter."""
import json,os,threading,gzip
from http.server import BaseHTTPRequestHandler,ThreadingHTTPServer
from urllib.parse import urlparse,parse_qs
from . import engine as g,runtime,__version__
from .assets import resolve_asset,mime
from .qrencoder import QRCode,QRErrorCorrectLevel
from .access import Limited
class Handler(BaseHTTPRequestHandler):
    protocol_version='HTTP/1.1'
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
            q=parse_qs(u.query)
            with runtime.lock:
                code=q.get('code',[''])[0].upper();r=g.rooms.get(code)
                initial=(r is not None and r.get('phase')=='lobby') or q.get('initial',[''])[0]=='1'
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
        try:
            n=int(self.headers.get('Content-Length','0'))
            if n>80000 or n<0:self.close_connection=True;raise ValueError('Request too large')
            a=json.loads(self.rfile.read(n))
            if n>16000 and (not isinstance(a,dict) or a.get('op')!='content_pack'):raise ValueError('Request too large')
            with runtime.lock:
                result=g.api(a,source=runtime.client_source(self.client_address[0]))
            self.sendjson(result)
        except Limited as e:self.sendjson({'error':str(e),'retry':True},429)
        except (ValueError,TypeError,KeyError,AttributeError,OverflowError) as e:self.sendjson({'error':str(e) or 'Bad request'},400)

def run():
    threading.Thread(target=runtime.loop,daemon=True).start()
    port=int(os.environ.get('PORT','8765'));srv=ThreadingHTTPServer(('0.0.0.0',port),Handler)
    print(f'PartyGrid is running! PC: http://localhost:{port}',flush=True)
    for ip in runtime.lan_ips():print(f'Same Wi-Fi: http://{ip}:{port}',flush=True)
    try:srv.serve_forever()
    except KeyboardInterrupt:pass
    finally:srv.server_close()

if __name__ == "__main__":
    run()
