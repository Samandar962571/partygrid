"""PartyGrid one-click LAN host. Uses only Python's standard library by default."""
import argparse, importlib.util, ipaddress, json, os, socket, subprocess, sys, time, urllib.request, webbrowser
from pathlib import Path
ROOT=Path(__file__).resolve().parent
PRIVATE=(ipaddress.ip_network('10.0.0.0/8'),ipaddress.ip_network('172.16.0.0/12'),ipaddress.ip_network('192.168.0.0/16'))
def lan_ipv4():
    found=set()
    try:found.update(socket.gethostbyname_ex(socket.gethostname())[2])
    except OSError:pass
    try:found.update(a[4][0] for a in socket.getaddrinfo(socket.gethostname(),None,socket.AF_INET,socket.SOCK_DGRAM))
    except OSError:pass
    route=None
    # UDP connect only selects a local route; it sends no packets.
    try:
        with socket.socket(socket.AF_INET,socket.SOCK_DGRAM) as s:
            s.connect(('192.0.2.1',9));route=s.getsockname()[0];found.add(route)
    except OSError:pass
    def valid(v):
        try:return any(ipaddress.ip_address(v) in network for network in PRIVATE)
        except ValueError:return False
    return sorted((v for v in found if valid(v)),key=lambda v:(v!=route,not v.startswith('192.168.'),v))
def health(port):
    try:
        opener=urllib.request.build_opener(urllib.request.ProxyHandler({}))
        with opener.open(f'http://127.0.0.1:{port}/health',timeout=.6) as r:return json.load(r).get('ok') is True
    except (OSError,ValueError):return False

def run():
    args=argparse.ArgumentParser(description='One-click PartyGrid Local Wi-Fi host')
    args.add_argument('--port',type=int,default=int(os.getenv('PORT','8765')))
    args.add_argument('--no-browser',action='store_true')
    args.add_argument('--http-only',action='store_true',help='Use standard library even if aiohttp is installed')
    a=args.parse_args()
    if not 1024<=a.port<=65535:args.error('Port must be from 1024 to 65535')
    # Do not terminate an existing process or automatically change its port.
    with socket.socket() as check:
        check.settimeout(.3);occupied=check.connect_ex(('127.0.0.1',a.port))==0
    if occupied:
        print(f'Port {a.port} already in use. Stop the previous server (Ctrl+C), then launch again.',flush=True);return 1
    ws=not a.http_only and importlib.util.find_spec('aiohttp') is not None
    script='online_server.py' if ws else 'server.py'
    proc=subprocess.Popen([sys.executable,'-u',str(ROOT/script)],cwd=ROOT,env={**os.environ,'PORT':str(a.port)})
    try:
        for _ in range(50):
            if proc.poll() is not None:raise RuntimeError('Server could not start')
            if health(a.port):break
            time.sleep(.2)
        else:raise RuntimeError('Server did not respond to health check')
        ips=lan_ipv4();links=[f'http://{ip}:{a.port}' for ip in ips]
        print('\nPARTYGRID LOCAL WI-FI PLAY',flush=True)
        print('Transport: '+('WebSocket + HTTP fallback' if ws else 'Local HTTP (no extra install)'),flush=True)
        print('This host:',f'http://127.0.0.1:{a.port}',flush=True)
        if links:
            for u in links:print('Friends:',u,'  Shared TV:',u+'/tv',flush=True)
        else:print('No private IPv4 detected. Check Wi-Fi or run ipconfig to find your LAN IPv4.',flush=True)
        print('Keep this window running. Same trusted Wi-Fi required. Ctrl+C stops your server.',flush=True)
        if not a.no_browser:
            # Prefer the real LAN address so the host QR is ready for phones.
            webbrowser.open(links[0] if links else f'http://127.0.0.1:{a.port}')
        return proc.wait()
    except KeyboardInterrupt:
        print('\nStopping local PartyGrid host...',flush=True);return 0
    finally:
        if proc.poll() is None:
            proc.terminate()
            try:proc.wait(timeout=5)
            except subprocess.TimeoutExpired:proc.kill();proc.wait()

if __name__=='__main__':raise SystemExit(run())
