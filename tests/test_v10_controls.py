"""V10 integration of moderation, AFK assistance and private packs."""
import json
import pytest
from partygrid import engine as g
from partygrid.games import table_sports
def room():
    g.rooms.clear()
    h=g.api({'op':'create','name':'Host','profile_id':'player-12345678'})
    a=g.api({'op':'join','name':'A','code':h['code']})
    return h,a,g.rooms[h['code']]
def send(s,op,**kw):return g.api({**s,'op':op,**kw})
def test_lock_mute_audience():
    h,a,r=room()
    with pytest.raises(ValueError):send(a,'lock_room',locked=True)
    send(h,'lock_room',locked=True)
    with pytest.raises(ValueError):g.api({'op':'join','name':'B','code':h['code']})
    send(h,'lock_room',locked=False)
    audience=g.api({'op':'spectate','name':'Viewer','code':h['code']})
    send(h,'mute',player=audience['id'],muted=True)
    with pytest.raises(ValueError):send(audience,'cheer',reaction='👏')
    send(h,'mute',player=audience['id'],muted=False);send(audience,'cheer',reaction='👏')
    s=g.snapshot(r,g.auth(r,h['token']));assert s['cheers'][-1]['reaction']=='👏'
    assert s['spectators'][0]['name']=='Viewer' and 'token' not in s['spectators'][0]
    assert 'profile_id' not in s['players'][0]
    send(h,'kick',player=audience['id']);assert not r['spectators']
def test_pack_private_and_afk():
    h,a,r=room()
    pack={'name':'Private test','words':['alpha','bravo','charlie','delta','echo','foxtrot','golf','hotel']}
    with pytest.raises(ValueError):send(a,'content_pack',mode='draw',pack=pack)
    send(h,'content_pack',mode='draw',pack=pack)
    public=g.snapshot(r,g.auth(r,a['token']));assert 'content_packs' not in public and 'alpha' not in json.dumps(public)
    send(h,'start',mode='draw')
    p=g.auth(r,a['token']);state=g.snapshot(r,p)
    if state['data']['drawer']!=a['id']:assert state['data']['word']==''
    send(h,'lobby');send(h,'room_settings',afk_skip=True)
    send(h,'start',mode='chess');d=r['data'];turn=d['white'];d['afk_turn']=turn;d['afk_elapsed']=19.95
    table_sports.tick(r,.06,g.now());assert d['move_count']==1 and d['side']=='b'
    assert 'AFK' in d['notice']
def test_kick_during_match_returns_to_lobby():
    h,a,r=room();send(h,'start',mode='tag');send(h,'kick',player=a['id'])
    assert r['phase']=='lobby' and a['id'] not in r['players']
