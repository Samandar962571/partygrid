"""Dependency-free smoke tests for original arcade drive / sports modes."""
import json
import math
import unittest
from partygrid.games import driving as e

def room(mode,n=4):
    return {
        'mode':mode,'phase':'playing','until':100,'data':{},
        'players':{str(i):dict(id=str(i),name=f'Player {i+1}',color='#65aaff',
         x=0,y=0,dx=0,dy=0,score=0,alive=True,finished=False,team=None)
         for i in range(n)}
    }

class DriveTests(unittest.TestCase):
    def test_three_laps_complete_in_order(self):
        r=room('race');e.start(r)
        p=r['players']['0']
        self.assertEqual(p['gate'],0)
        for i in range(12):
            a=e.GATES[i%4]
            p.update(x=e.CX+e.RX*math.cos(a),y=e.CY+e.RY*math.sin(a),vx=0,vy=0)
            e.tick(r,.05,i)
        self.assertEqual(r['phase'],'results')
        self.assertTrue(p['finished'])
        self.assertEqual(r['data']['order'],['0'])
        json.dumps(r)

    def test_track_bounds_and_boost_cooldown(self):
        r=room('race');e.start(r)
        p=r['players']['0']
        e.action(r,p,{},1)
        self.assertGreater(p['boostTime'],0)
        p['dx']=1
        for i in range(200):
            e.tick(r,.05,i*.05)
            q=math.hypot((p['x']-e.CX)/e.RX,(p['y']-e.CY)/e.RY)
            self.assertGreaterEqual(q,.719)
            self.assertLessEqual(q,1.201)
        self.assertEqual(p['boostCooldown'],0)

    def test_turbo_transfer_and_score(self):
        r=room('turbo');e.start(r);d=r['data']
        p=r['players'][d['holder']]
        q=next(a for a in r['players'].values() if a is not p)
        q.update(x=p['x'],y=p['y'])
        d['lockTime']=0
        e.tick(r,.05,1)
        self.assertEqual(d['holder'],q['id'])
        for _ in range(5):e.tick(r,.05,1)
        self.assertGreater(q['score'],0)
        old=d['holder'];del r['players'][old]
        e.tick(r,.05,2)
        self.assertIn(d['holder'],r['players'])
        json.dumps(r)

    def test_soccer_kick_score_and_victory(self):
        r=room('soccer');e.start(r);d=r['data']
        self.assertEqual({p['team'] for p in r['players'].values()},{0,1})
        p=r['players']['0']
        d['pause']=0
        p.update(x=448,y=270)
        e.action(r,p,{},1)
        self.assertGreater(d['ball']['vx'],0)
        self.assertGreater(p['kickCooldown'],0)
        for i in range(5):
            d['pause']=0;d['ball'].update(x=942,y=270,vx=250,vy=0)
            e.tick(r,.05,i)
        self.assertEqual(d['goals'],[5,0])
        self.assertEqual(r['phase'],'results')
        self.assertEqual(p['score'],5)
        json.dumps(r)

    def test_race_pad_recharges_and_gate_feedback(self):
        r=room('race');e.start(r);p=r['players']['0']
        pad=r['data']['boostPads'][0]
        p.update(x=pad['x'],y=pad['y'],boostCooldown=2.4,boostTime=0)
        e.tick(r,.03,0)
        self.assertEqual(p['boostCooldown'],0)
        self.assertGreater(p['boostTime'],0)
        self.assertEqual(p['feedback'],'NITRO READY!')
        self.assertGreater(p['padCooldown'],2)
        p.update(x=e.CX,y=e.CY-e.RY,vx=0,vy=0,boostTime=0)
        e.tick(r,.03,1)
        self.assertEqual(p['score'],1)
        self.assertEqual(p['feedback'],'CHECKPOINT!')

    def test_turbo_shared_pad_and_transfer_feedback(self):
        r=room('turbo');e.start(r);p=r['players']['0'];pad=r['data']['chargePads'][0]
        p.update(x=pad['x'],y=pad['y'],boostCooldown=2,vx=0,vy=0)
        e.tick(r,.03,0)
        self.assertEqual(p['boostCooldown'],0)
        self.assertGreater(pad['wait'],3.9)
        holder=r['players'][r['data']['holder']]
        new=next(q for q in r['players'].values() if q is not holder)
        new.update(x=holder['x'],y=holder['y'],vx=0,vy=0)
        r['data']['lockTime']=0
        e.tick(r,.03,1)
        self.assertEqual(new['feedback'],'SPARK CLAIMED!')
        self.assertEqual(holder['feedback'],'TAGGED!')

    def test_kick_queue_and_duel_length(self):
        r=room('soccer',2);e.start(r)
        d=r['data'];p=r['players']['0'];d['pause']=0
        self.assertEqual(d['goalLimit'],3)
        self.assertEqual(p['goalLimit'],3)
        p.update(x=400,y=270,dx=1,dy=0)
        e.action(r,p,{},0);self.assertGreater(p['kickBuffer'],0)
        p['x']=425
        e.tick(r,.03,.03)
        self.assertEqual(p['kickBuffer'],0)
        self.assertGreater(d['ball']['vx'],500)
        self.assertEqual(d['ball']['lastTouch'],p['id'])
        self.assertEqual(p['feedback'],'SUPER KICK!')
        e.tick(r,.03,.06)
        self.assertGreater(d['ball']['vx'],500)
        self.assertTrue(p['kickCooldown']>0)
        for i in range(3):
            d['pause']=0;d['ball'].update(x=942,y=270,vx=250,vy=0)
            e.tick(r,.05,i+1)
        self.assertEqual(r['phase'],'results')
        self.assertEqual(d['goals'],[3,0])

    def test_configurable_tracks_and_laps(self):
        r=room('race');r['game_config']={'race':{'map':'night','laps':2,'powerups':False}}
        e.start(r);d=r['data'];p=r['players']['0']
        self.assertEqual(d['track']['inner'],.80);self.assertEqual(d['laps'],2)
        self.assertEqual(d['boostPads'],[])
        for i in range(8):
            a=e.GATES[i%4];tr=d['track'];p.update(x=e.CX+tr['rx']*math.cos(a),y=e.CY+tr['ry']*math.sin(a),vx=0,vy=0)
            e.tick(r,.03,i)
        self.assertEqual(r['phase'],'results');self.assertEqual(p['lap'],2)
        self.assertEqual(d['totalGates'],8)

    def test_turbo_variants_and_disabled_powerups(self):
        r=room('turbo',8);r['game_config']={'turbo':{'map':'cross','powerups':False}}
        e.start(r);d=r['data'];self.assertEqual(len(d['blocks']),3);self.assertEqual(d['chargePads'],[])
        for p in r['players'].values():
            self.assertEqual(e._turbo_bound(p,p['x'],p['y'],d),(p['x'],p['y']))
        r['game_config']['turbo']['map']='open';e.start(r)
        self.assertEqual(r['data']['blocks'],[])

    def test_soccer_map_goals_and_power_shot(self):
        r=room('soccer');r['game_config']={'soccer':{'map':'wide','goalLimit':7,'powerups':True}}
        e.start(r);d=r['data'];self.assertEqual(d['goalMin'],177);self.assertEqual(d['goalLimit'],7)
        p=r['players']['0'];d['pause']=0;p.update(x=445,y=270,kicks=2)
        e.action(r,p,{},0)
        self.assertEqual(p['feedback'],'POWER SHOT!');self.assertGreater(d['ball']['vx'],650)
        e.timeout(r);self.assertEqual(r['phase'],'playing');self.assertTrue(d['goldenGoal'])
        e.timeout(r);self.assertEqual(r['phase'],'results')

    def test_map_options_invalid_fallback(self):
        r=room('race');r['game_config']={'race':{'map':[],'laps':False}}
        e.start(r);self.assertEqual(r['data']['map'],'classic');self.assertEqual(r['data']['laps'],3)

if __name__=='__main__':unittest.main()
