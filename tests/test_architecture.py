"""V10 tests for the shared engine, ZIP package, persistence and static boundary."""
import json
from pathlib import Path
import subprocess
import sys
from zipfile import ZipFile

import pytest

from partygrid import engine
from partygrid.assets import resolve_asset
from partygrid.storage import CheckpointStore

ROOT=Path(__file__).resolve().parents[1]

@pytest.fixture
def rooms():
    """Direct calls are isolated from all LAN/online subprocesses."""
    engine.rooms.clear()
    yield engine.rooms
    engine.rooms.clear()

def member(session,op,**payload):
    return engine.api({**session, 'op':op, **payload})

def test_registry_discovers_every_game_plugin():
    assert len(engine.MODES)==32
    assert set(engine.MODES)==set(engine.REGISTRY.plugins)
    assert {'tag','race','cards','bump','volley','relay','stack'}<=set(engine.MODES)
    for mode,meta in engine.MODES.items():
        plugin=engine.REGISTRY[mode]
        assert len(meta)==7 and 2<=meta[2]<=meta[3]<=8
        assert plugin.__name__.startswith('partygrid.games.')
        assert all(callable(getattr(plugin,name)) for name in ('start','tick','action'))

def test_authoritative_api_shared_controller_parity(rooms):
    screen=engine.api({'op':'create','name':'Screen','layout':'shared','password':'example only'})
    with pytest.raises(ValueError):
        engine.api({'op':'join','name':'Invalid','code':screen['code'],'password':'wrong'})
    a=engine.api({'op':'join','name':'A','code':screen['code'],'password':'example only'})
    b=engine.api({'op':'join','name':'B','code':screen['code'],'password':'example only'})
    with pytest.raises(ValueError,match='Host only'):
        member(a,'start',mode='cards')
    member(screen,'start',mode='cards')
    r=rooms[screen['code']]
    snapshots=[engine.snapshot(r,engine.auth(r,x['token'])) for x in (screen,a,b)]
    tv,first,second=snapshots
    assert tv['display'] and not tv['data']['hand']
    assert first['controller'] and second['controller']
    assert len(first['data']['hand'])==len(second['data']['hand'])==7
    assert not set(x['id'] for x in first['data']['hand']) & set(x['id'] for x in second['data']['hand'])
    for snap in snapshots:
        text=json.dumps(snap)
        assert 'example only' not in text
        assert 'deck' not in snap['data'] and 'hands' not in snap['data']
        for person in (screen,a,b):assert person['token'] not in text
    member(screen,'lobby')
    assert r['phase']=='lobby'

def test_browser_zip_contains_unmodified_source_and_runs_without_transport(tmp_path):
    archive=ROOT/'web'/'local-engine.zip'
    source=ROOT/'src'/'partygrid'
    assert archive.is_file(), 'Run python build_browser_engine.py first'
    with ZipFile(archive) as z:
        names=set(z.namelist())
        assert 'partygrid/engine.py' in names and 'partygrid/browser_bridge.py' in names
        assert not {'partygrid/lan_server.py','partygrid/online_server.py','partygrid/runtime.py','partygrid/storage.py'} & names
        for name in names:
            if name.endswith('.py'):
                assert z.read(name)==(source/name.removeprefix('partygrid/')).read_bytes(), name
        assert z.testzip() is None
    # -I ignores local PYTHONPATH and user site packages. Only the generated
    # ZIP is inserted, proving the actual distribution imports and runs.
    script=r"""
import json,sys
sys.path.insert(0,sys.argv[1])
from partygrid import engine, browser_bridge as bridge
assert sys.argv[1] in engine.__file__, engine.__file__
def op(**payload):
    answer=json.loads(bridge.request(json.dumps(payload)))
    assert answer['ok'],answer
    return answer['value']
host=op(op='create',name='TV',layout='shared')
first=op(op='join',name='One',code=host['code'])
second=op(op='join',name='Two',code=host['code'])
third=op(op='join',name='Three',code=host['code'])
for mode,meta in engine.MODES.items():
    if not (meta[2]<=3<=meta[3]):continue
    op(**host,op='start',mode=mode)
    views=json.loads(bridge.states(json.dumps([dict(host,initial=True),dict(first,initial=True)])))
    assert views[0]['mode']==views[1]['mode']==mode
    assert views[0]['display'] and views[1]['controller']
    assert len(views[0]['catalog'])==32
    bridge.advance()
    op(**host,op='lobby')
assert len(engine.MODES)==32
assert not any(n in sys.modules for n in ('partygrid.lan_server','partygrid.online_server','partygrid.runtime','partygrid.storage'))
print('Browser archive direct-state smoke passed')
"""
    result=subprocess.run([sys.executable,'-I','-c',script,str(archive)],cwd=tmp_path,
                          capture_output=True,text=True,timeout=30)
    assert result.returncode==0,result.stdout+'\n'+result.stderr

def test_room_checkpoint_recovers_lobby_not_transient_game_state(rooms,tmp_path):
    host=engine.api({'op':'create','name':'Host','layout':'devices','password':'sample'})
    guest=engine.api({'op':'join','name':'Guest','code':host['code'],'password':'sample'})
    member(host,'configure',format='tournament',round_count=3)
    member(host,'start',mode='tag')
    r=rooms[host['code']]
    assert r['phase']=='playing' and r['tournament']['round']==1
    p=engine.auth(r,guest['token']);p['wins']=2;p['matches']=5
    store=CheckpointStore(tmp_path/'rooms.sqlite')
    projection=store.project(rooms)
    assert 'data' not in projection[host['code']] and 'platforms' not in projection[host['code']]
    store.save(projection)
    recovered=store.load()[host['code']]
    assert recovered['phase']=='lobby' and recovered['data']=={}
    assert recovered['tournament']['round']==0
    assert recovered['recover_pending']
    q=engine.auth(recovered,guest['token'])
    assert q['wins']==2 and q['matches']==5

def test_static_routes_do_not_serve_source_or_traversal():
    assert resolve_asset('/')==ROOT/'web'/'index.html'
    assert resolve_asset('/tv')==ROOT/'web'/'tv.html'
    assert resolve_asset('/bundles/modern-games.js')
    for path in ('/../server.py','/src/partygrid/engine.py','/../pyproject.toml','/../README.md','/.gitignore','/bundles/../.env','/..\\server.py','/tests/test_architecture.py','/not-real.zip'):
        assert resolve_asset(path) is None,path
