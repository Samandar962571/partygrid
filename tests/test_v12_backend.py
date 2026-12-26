"""V12 admission, fault isolation, viewer projection and delta frame regressions.

These use only local or in-process clients. Run with pytest or unittest.
"""
import asyncio
import copy
import json
import os
import random
import threading
import unittest
from unittest.mock import patch
from http.server import ThreadingHTTPServer
from urllib.request import Request, urlopen
from urllib.error import HTTPError

from partygrid import engine as g, runtime, browser_bridge as bridge
from partygrid.access import Limited, CREATE_BURST, FAIL_PER_SOURCE, FAIL_PER_ROOM, ACTIVE_ROOMS_PER_SOURCE, LOBBY_IDLE_SECONDS
from partygrid.common import end
from partygrid.lan_server import Handler


def reset():
    g.rooms.clear()
    g.ADMISSION.reset()


def create(name='A', source=None, **kw):
    return g.api({'op':'create','name':name,**kw},source)


def join(h,name='B', source=None, **kw):
    return g.api({'op':'join','code':h['code'],'name':name,**kw},source)


def send(x,op,**kw):
    return g.api({**x,'op':op,**kw})


def snap(session,initial=True):
    return g.transport_state(session['code'],session['token'],initial=initial)


def unpack_patch(prev,frame):
    answer=copy.deepcopy(prev)
    for k in frame['remove']:answer.pop(k,None)
    answer.update(frame['set'])
    for k in frame['dataRemove']:answer['data'].pop(k,None)
    answer['data'].update(frame['dataSet'])
    return answer


class Backend(unittest.TestCase):
    def setUp(self):reset()
    def tearDown(self):reset()

    def test_failed_tick_recovers_one_room_without_secret_log(self):
        bad=create('PRIVATE_NICKNAME',password='PRIVATE_PASSWORD');join(bad,password='PRIVATE_PASSWORD')
        good=create();q=join(good)
        send(bad,'start',mode='color');send(good,'start',mode='tag')
        other=g.rooms[good['code']];other['players'][q['id']]['dx']=1;other['players'][q['id']]['last_input']=g.now()
        x=other['players'][q['id']]['x']
        orig=g.tick
        def sometimes(r,dt,t):
            if r['code']==bad['code']:raise RuntimeError('PRIVATE_PASSWORD '+bad['token'])
            return orig(r,dt,t)
        with self.assertLogs('partygrid',level='WARNING') as logs, patch.object(g,'tick',sometimes):
            g.advance(.06)
        recovered=g.rooms[bad['code']]
        assert recovered['phase']=='lobby' and recovered['data']=={}
        assert other['phase']=='playing' and other['players'][q['id']]['x']!=x
        assert not any(s in ' '.join(logs.output) for s in ['PRIVATE_NICKNAME','PRIVATE_PASSWORD',bad['token'],bad['code']])
        assert g.metrics()['room_errors']>=1 and g.metrics()['tick_sample_count']>=1

    def test_ip_and_room_password_failure_windows(self):
        clock=[100.]
        with patch.object(g,'now',lambda:clock[0]):
            h=create(password='correct',source='creator')
            for _ in range(FAIL_PER_SOURCE):
                with self.assertRaisesRegex(ValueError,'password'):
                    join(h,password='wrong',source='a')
            with self.assertRaises(Limited):join(h,password='correct',source='a')
            assert join(h,password='correct',source='b')['id']
            clock[0]+=46
            assert join(h,password='correct',source='a')['id']
            for i in range(FAIL_PER_ROOM):
                with self.assertRaisesRegex(ValueError,'password'):
                    join(h,password='wrong',source='distributed'+str(i))
            with self.assertRaises(Limited):join(h,password='correct',source='new-device')
            clock[0]+=46
            assert join(h,password='correct',source='new-device')['id']

    def test_creation_limits_active_cap_and_idle_cleanup(self):
        clock=[100.]
        with patch.object(g,'now',lambda:clock[0]):
            for _ in range(CREATE_BURST):create(source='a')
            with self.assertRaises(Limited):create(source='a')
            create(source='b')
            clock[0]+=61
            for _ in range(ACTIVE_ROOMS_PER_SOURCE-CREATE_BURST):create(source='a')
            with self.assertRaises(Limited):create(source='a')
            # Active polling keeps one lobby alive; old idle rooms are released.
            keep=create(source='c')
            clock[0]+=LOBBY_IDLE_SECONDS+1
            assert snap(keep)
            g.advance(.03,clock[0])
            assert set(g.rooms)=={keep['code']}
            clock[0]+=LOBBY_IDLE_SECONDS+1
            g.advance(.03,clock[0])
            assert not g.rooms
            assert g.metrics()['idle_lobbies_removed']>=1
            assert create(source='a')['id']

    def test_forwarded_headers_not_trusted_from_direct_clients(self):
        headers={'X-Forwarded-For':'203.0.113.7, 198.51.100.8, 10.0.1.4','CF-Connecting-IP':'203.0.113.9'}
        with patch.dict(os.environ,{'PARTYGRID_TRUSTED_PROXY_CIDRS':'10.0.0.0/8','RENDER':'true'}):
            assert runtime.client_source('203.0.113.1',headers,proxy=True)=='ip:203.0.113.1'
            assert runtime.client_source('10.0.0.2',headers,proxy=False)=='ip:10.0.0.2'
            assert runtime.client_source('10.0.0.2',headers,proxy=True)=='ip:198.51.100.8'
        with patch.dict(os.environ,{'PARTYGRID_TRUSTED_PROXY_CIDRS':'','RENDER':'true'}):
            assert runtime.client_source('10.0.0.2',headers,proxy=True)=='ip:203.0.113.9'
            assert runtime.client_source('10.0.0.2',{'CF-Connecting-IP':'fake, list'},proxy=True)=='ip:10.0.0.2'

    def test_same_view_privacy_all_transports(self):
        from partygrid.online_server import state
        h=create(layout='shared',password='never leak');a=join(h,password='never leak');b=join(h,password='never leak')
        spec=g.api({'op':'spectate','name':'Guest','code':h['code'],'password':'never leak'})
        send(h,'start',mode='cards')
        direct=snap(a);browser=json.loads(bridge.states(json.dumps([{**a,'initial':True}])))[0]
        online=state(a['code'],a['token'],initial=True)
        for view in (direct,browser,online):
            assert 'hands' not in view['data'] and 'deck' not in view['data']
            peer=next(q for q in view['players'] if q['id']==b['id'])
            assert 'x' not in peer and 'vx' not in peer
            assert view['bot_modes'] and 'token' not in json.dumps(view)
            assert 'never leak' not in json.dumps(view)
        assert not snap(spec)['data']['hand'] and not snap(h)['data']['hand']
        assert set(c['id'] for c in direct['data']['hand']).isdisjoint(c['id'] for c in snap(b)['data']['hand'])
        send(h,'lobby');send(h,'start',mode='prop')
        assert not any('hiders' in snap(x)['data'] for x in (a,b,h,spec))
        hidden_members=[q for q in g.rooms[h['code']]['data']['hiders']]
        assert hidden_members
        for x in (h,spec):
            assert 'own_prop' not in snap(x)['data']
        send(h,'lobby');send(h,'start',mode='draw')
        hidden=next(x for x in (a,b) if g.rooms[h['code']]['data']['drawer']!=x['id'])
        assert not snap(hidden)['data']['word']
        assert not snap(spec)['data']['word']

    def test_lan_http_throttle_and_privacy(self):
        host=create(layout='shared',password='private');a=join(host,password='private');b=join(host,password='private')
        send(host,'start',mode='cards')
        server=ThreadingHTTPServer(('127.0.0.1',0),Handler)
        thread=threading.Thread(target=server.serve_forever,daemon=True);thread.start()
        base='http://127.0.0.1:'+str(server.server_port)
        def post(body,spoof):
            try:
                request=Request(base+'/api',data=json.dumps(body).encode(),headers={'Content-Type':'application/json','X-Forwarded-For':spoof})
                with urlopen(request,timeout=3) as resp:return resp.status,json.load(resp)
            except HTTPError as exc:return exc.code,json.load(exc)
        try:
            request=Request(base+'/api/state?code='+a['code'],headers={'X-Party-Token':a['token']})
            with urlopen(request,timeout=3) as res:body=json.load(res)
            assert 'x' not in next(p for p in body['players'] if p['id']==b['id'])
            assert len(body['data']['hand'])==7
            for i in range(FAIL_PER_SOURCE):
                status,_=post({'op':'join','code':host['code'],'name':'X','password':'bad'},f'192.0.2.{i}')
                assert status==400
            status,_=post({'op':'join','code':host['code'],'name':'X','password':'private'},'192.0.2.99')
            assert status==429
            with urlopen(base+'/metrics',timeout=3) as res:assert json.load(res)['admission_rejected']>=1
        finally:
            server.shutdown();server.server_close();thread.join(timeout=2)

    def test_queue_promotes_same_token_at_safe_boundary(self):
        h=create();a=join(h);send(h,'start',mode='chess')
        q=join(h,'Queued')
        assert q['queued'] and snap(q)['queued'] and snap(q)['queued_count']==1
        r=g.rooms[h['code']];assert len(r['players'])==2
        end(r);g.finalize(r)
        send(h,'restart') # chess only permits two players, so stay queued
        assert snap(q)['queued'] and len(r['players'])==2
        send(h,'lobby')
        assert not snap(q)['queued'] and not snap(q)['display'] and len(r['players'])==3
        assert g.auth(r,q['token'])['id']==q['id']

    def test_party_night_five_votes_double_finale_and_awards(self):
        random.seed(14)
        h=create();a=join(h);r=g.rooms[h['code']]
        send(h,'configure',format='party_night',round_count=3)
        assert r['round_count']==5
        for round_n in range(1,6):
            ballot=snap(h)['party_night']
            assert len(ballot['options'])==3 and ballot['options']==snap(a)['party_night']['options']
            assert all(g.can_play(r,m) for m in ballot['options'])
            wanted=ballot['options'][-1]
            with self.assertRaises(ValueError):send(a,'vote_game',mode='not offered')
            send(a,'vote_game',mode=wanted)
            assert snap(a)['party_night']['my_vote']==wanted
            assert snap(h)['party_night']['counts'][wanted]==1
            send(h,'start',mode='random') if round_n==1 else send(h,'next')
            assert r['mode']==wanted and r['tournament']['round']==round_n
            playing=snap(h)['party_night'];assert playing['finale']==(round_n==5) and not playing['options']
            r['players'][h['id']]['score']=4
            r['players'][a['id']]['score']=2
            r['_last_deadline']=g.now()+5
            end(r)
            results=snap(h)
            assert results['tournament']['points'][h['id']]==2*round_n+(2 if round_n==5 else 0)
            assert results['awards'][0]['title']=='Round star' and results['awards'][0]['player_ids']==[h['id']]
            assert any(x['title']=='Last-second hero' for x in results['awards'])
        done=snap(h)['party_night']
        assert done['finished'] and not done['options']
        with self.assertRaisesRegex(ValueError,'finished'):send(h,'next')
        assert r['tournament']['winner']==h['id']

    def test_delta_reconstructs_exact_snapshot_and_reduces_bytes(self):
        from partygrid.online_server import delta_frame,dumps
        random.seed(12)
        h=create();a=join(h);send(h,'start',mode='tag')
        old=snap(h,False);full=0;wire=0
        r=g.rooms[h['code']];p=r['players'][h['id']]
        for i in range(1,21):
            p['dx']=1;p['last_input']=g.now();g.advance(.03)
            cur=snap(h,False);frame=delta_frame(old,cur,i,i+1)
            assert unpack_patch(old,frame)==cur
            full+=len(dumps({'type':'state','state':cur,'rev':i+1}).encode())
            wire+=len(dumps(frame).encode())
            old=cur
        print(f'V12 delta benchmark (20 tag frames, raw UTF-8 JSON): full={full}, delta={wire}, saved={100*(full-wire)/full:.1f}%')
        assert wire<full*.8

    def test_50_active_rooms_tick(self):
        for i in range(50):
            h=create();join(h);send(h,'start',mode='color')
        before=g.metrics()['room_errors']
        for _ in range(20):g.advance(.03)
        after=g.metrics()
        assert after['active_rooms']==50 and after['playing_rooms']==50 and after['room_errors']==before
        print('V12 50-room in-process simulated tick:',after['tick_avg_ms'],'ms recent average;',after['tick_p95_ms'],'ms p95')


class Online(unittest.IsolatedAsyncioTestCase):
    async def asyncSetUp(self):
        reset()
        from aiohttp.test_utils import TestClient,TestServer
        from partygrid.online_server import create_app
        self.client=TestClient(TestServer(create_app()))
        await self.client.start_server()
    async def asyncTearDown(self):
        await self.client.close();reset()

    async def test_ws_delta_resync_and_legacy(self):
        h=create();a=join(h);send(h,'start',mode='tag')
        ws=await self.client.ws_connect('/ws')
        await ws.send_json({'type':'auth','code':h['code'],'token':h['token'],'delta':1})
        first=await ws.receive_json(timeout=2);assert first['type']=='state' and first['rev']==1
        p=g.rooms[h['code']]['players'][h['id']];p['x']+=15
        patch_frame=await ws.receive_json(timeout=2);assert patch_frame['type']=='delta' and patch_frame['base']==first['rev']
        reconstructed=unpack_patch(first['state'],patch_frame)
        assert next(q for q in reconstructed['players'] if q['id']==h['id'])['x']==p['x']
        await ws.send_json({'type':'resync'})
        full=await ws.receive_json(timeout=2);assert full['type']=='state' and full['rev']>patch_frame['rev']
        legacy=await self.client.ws_connect('/ws')
        await legacy.send_json({'type':'auth','code':a['code'],'token':a['token']})
        frame=await legacy.receive_json(timeout=2);assert frame['type']=='state' and 'rev' not in frame
        # Admitting new rooms/players is denied from authenticated streams.
        await legacy.send_json({'type':'op','rid':9,'action':{'op':'create','name':'Spam'}})
        while True:
            answer=await legacy.receive_json(timeout=2)
            if answer.get('rid')==9:break
        assert 'error' in answer
        assert len(g.rooms)==1
        await legacy.close();await ws.close()

    async def test_online_password_and_create_throttle(self):
        h=create(password='secret')
        for i in range(FAIL_PER_SOURCE):
            res=await self.client.post('/api',json={'op':'join','name':'X','code':h['code'],'password':'wrong'},headers={'X-Forwarded-For':f'192.0.2.{i}'})
            assert res.status==400;await res.read()
        res=await self.client.post('/api',json={'op':'join','name':'X','code':h['code'],'password':'secret'})
        assert res.status==429;await res.read()
        for i in range(CREATE_BURST):
            res=await self.client.post('/api',json={'op':'create','name':'X'})
            assert res.status==200;await res.read()
        res=await self.client.post('/api',json={'op':'create','name':'X'})
        assert res.status==429;await res.read()


if __name__=='__main__':unittest.main()
