"""Regression tests for audited game-state transitions and input validation."""
import tempfile
import unittest
from pathlib import Path
from partygrid import engine as g
from partygrid.storage import CheckpointStore


class AuditStability(unittest.TestCase):
    def setUp(self):
        g.rooms.clear()
        g.ADMISSION.reset()

    def tearDown(self):
        g.rooms.clear()
        g.ADMISSION.reset()

    def room(self, count=2, layout='devices'):
        host=g.api({'op':'create','name':'Host','layout':layout})
        peers=[host]
        for i in range(count-1):
            peers.append(g.api({'op':'join','code':host['code'],'name':f'Guest {i}'}))
        return g.rooms[host['code']],peers

    @staticmethod
    def op(peer, operation, **kw):
        return g.api({**peer,'op':operation,**kw})

    def test_draw_artist_leaves_without_partial_award(self):
        r,peers=self.room(3)
        self.op(peers[0],'start',mode='draw')
        artist=next(p for p in peers if p['id']==r['data']['drawer'])
        guesser=next(p for p in peers if p['id']!=artist['id'])
        word=r['data']['word']
        self.op(artist,'leave')
        self.assertEqual(r['phase'],'lobby')
        self.assertEqual(r['data'],{})
        self.assertEqual(r['players'][guesser['id']]['score'],0)

    def test_result_commits_before_lobby_or_leave(self):
        r,peers=self.room()
        self.op(peers[0],'start',mode='draw')
        guesser=next(p for p in peers if p['id']!=r['data']['drawer'])
        self.op(guesser,'action',guess=r['data']['word'])
        self.assertEqual(r['phase'],'results')
        self.assertTrue(r['scored'])
        self.assertTrue(all(p.get('matches')==1 for p in r['players'].values()))
        self.op(peers[0],'lobby')
        self.assertTrue(all(p.get('matches')==1 for p in r['players'].values()))

    def test_tied_complete_series_does_not_resume(self):
        r,peers=self.room()
        self.op(peers[0],'configure',format='tournament',round_count=3)
        ids=[p['id'] for p in peers]
        r.update(phase='results',scored=True,tournament={
            'round':3,'target':3,'points':dict.fromkeys(ids,6),
            'winner':None,'ties':ids,
            'history':[{'mode':'draw','round':i,'scores':dict.fromkeys(ids,0)} for i in (1,2,3)]})
        with tempfile.TemporaryDirectory() as d:
            store=CheckpointStore(Path(d)/'rooms.sqlite')
            store.save(store.project(g.rooms))
            restored=store.load()[r['code']]
        self.assertFalse(restored['recover_pending'])
        g.rooms[r['code']]=restored
        self.op(peers[0],'start',mode='draw')
        self.assertEqual(restored['tournament']['round'],1)

    def test_invalid_settings_are_atomic(self):
        r,peers=self.room()
        before=dict(r['game_config'])
        with self.assertRaises(ValueError):
            self.op(peers[0],'room_settings',game='not-a-mode',settings={'duration':'bad','powerups':'false','map':'x'*1000})
        self.assertEqual(r['game_config'],before)
        with self.assertRaises(ValueError):
            self.op(peers[0],'room_settings',game='race',settings={'laps':True,'map':'snow'})
        self.assertEqual(r['game_config'],before)
        self.op(peers[0],'room_settings',game='race',settings={'map':'snow','laps':1,'powerups':True})
        self.assertEqual(r['game_config']['race']['laps'],1)

    def test_spectator_and_unknown_operation_rejected(self):
        r,peers=self.room()
        viewer=g.api({'op':'spectate','code':r['code'],'name':'Viewer'})
        with self.assertRaises(ValueError):self.op(viewer,'vote_game',mode='tag')
        self.assertNotIn(viewer['id'],r['votes'])
        with self.assertRaises(ValueError):self.op(peers[0],'invalid-op')

    def test_shared_display_leave_closes_room(self):
        r,peers=self.room(3,layout='shared')
        code=r['code']
        self.op(peers[0],'leave')
        self.assertNotIn(code,g.rooms)


if __name__=='__main__':unittest.main()

def test_jump_buffer_consumed_on_landing():
    from partygrid.games import platformer as p
    actor={'id':'a','color':'#fff','alive':True,'finished':False,'x':200.,'y':480.,'vx':0.,'vy':100.,
           'grounded':False,'jumps_left':0,'dx':0,'dy':0,'ground_id':''}
    room={'mode':'tag','data':{'platforms':[p.pt(0,505,960,'ground',id='floor')],'events':[]},'players':{'a':actor}}
    p.jump(room,actor,10.)
    assert actor['_jump_buffer_until']==10.1
    p.step(room,actor,.05,10.05,{})
    assert actor['vy']<0 and actor['jumps_left']==1 and '_jump_buffer_until' not in actor

def test_stale_round_and_deadline_cannot_score():
    c=AuditStability();c.setUp()
    try:
        r,peers=c.room()
        c.op(peers[0],'start',mode='draw')
        guesser=next(p for p in peers if p['id']!=r['data']['drawer'])
        import pytest
        with pytest.raises(ValueError):c.op(guesser,'action',round_id='old',guess=r['data']['word'])
        r['until']=g.now()-1
        with pytest.raises(ValueError):c.op(guesser,'action',round_id=r['round_id'],guess=r['data']['word'])
        assert r['phase']=='results' and r['players'][guesser['id']]['score']==0
    finally:c.tearDown()

def test_host_migration_preserves_seat_and_unique_names():
    c=AuditStability();c.setUp()
    try:
        r,peers=c.room()
        duplicate=g.api({'op':'join','code':r['code'],'name':'Host'})
        assert r['players'][duplicate['id']]['name']=='Host (2)'
        t=g.now();r['players'][peers[0]['id']]['last']=t-31
        g._advance_room(r['code'],r,0,t)
        assert r['host']==peers[1]['id'] and peers[0]['id'] in r['players']
    finally:c.tearDown()

def test_departure_policy_all_games():
    c=AuditStability();c.setUp()
    try:
        for mode in g.MODES:
            g.rooms.clear();g.ADMISSION.reset()
            r,peers=c.room(max(g.MODES[mode][2],min(4,g.MODES[mode][3])))
            c.op(peers[0],'start',mode=mode)
            c.op(peers[1],'leave')
            assert r['phase']=='lobby' and r['data']=={},mode
            assert peers[1]['id'] not in r['players'],mode
            assert all(p['score']==0 for p in r['players'].values()),mode
    finally:c.tearDown()

def test_http_budget_refill_and_bounded_keys():
    from partygrid.access import TrafficBudget
    b=TrafficBudget(max_keys=8)
    assert all(b.allow('home','token','state',now=0) for _ in range(600))
    assert not b.allow('home','token','state',now=0)
    assert b.allow('home','token','state',now=1)
    for i in range(30):b.allow(str(i),str(i),'action',now=2)
    assert len(b.buckets)<=8
