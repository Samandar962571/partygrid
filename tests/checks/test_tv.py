"""Verify the compatibility TV host page and shared room API."""
from _helpers import free_port, verify_page_assets
import json,os,subprocess,sys,time,urllib.request
P=free_port();BASE='http://127.0.0.1:'+P
proc=subprocess.Popen([sys.executable,'server.py'],env={**os.environ,'PORT':P},stdout=subprocess.DEVNULL,stderr=subprocess.PIPE)
def get(path,token=None):
    req=urllib.request.Request(BASE+path,headers={'X-Party-Token':token} if token else {})
    with urllib.request.urlopen(req,timeout=3) as f:return f.read()
def post(a,session=None):
    req=urllib.request.Request(BASE+'/api',data=json.dumps({**(session or {}),**a}).encode(),headers={'Content-Type':'application/json'})
    with urllib.request.urlopen(req,timeout=3) as f:return json.load(f)
try:
    for _ in range(30):
        try:get('/health');break
        except Exception:time.sleep(.1)
    assert b'START TV ROOM' in get('/tv')
    paths=verify_page_assets(get,'/tv');assert '/bundles/tv-games.js' in paths
    src=get('/tv.js').decode();assert 'XMLHttpRequest' in src and 'fetch(' not in src and '=>' not in src and '?.' not in src
    assert 'button:focus' in get('/tv.css').decode()
    h=post({'op':'create','name':'TV Host','layout':'shared'})
    a=post({'op':'join','name':'A','code':h['code']});b=post({'op':'join','name':'B','code':h['code']})
    post({'op':'start','mode':'tag'},h)
    tv=json.loads(get('/api/state?code='+h['code'],h['token']));phone=json.loads(get('/api/state?code='+a['code'],a['token']))
    assert tv['display'] and 'platforms'in tv['data'] and phone['controller'] and 'platforms' not in phone['data']
    assert 40<=tv['data']['countdown']<=60
    print('PASS: legacy TV assets, direct shared room, phone controllers and V6 platform timer')
finally:
    proc.terminate();proc.wait(timeout=5)
