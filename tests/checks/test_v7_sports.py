"""Regression checks for the new Slime Volleyball arena."""
import json
import unittest
from partygrid.games import volleyball as v

def room(n=2,config=None):
    return dict(mode='volley',phase='playing',until=105,data={},game_config=config or {},
                players={str(i):dict(id=str(i),name='Slime '+str(i),team=i%2,color='#54b9fa',dx=0,dy=0,alive=True) for i in range(n)})

class VolleyballTests(unittest.TestCase):
    def test_config_and_random_fallback(self):
        r=room(config={'volley':{'map':'space','goalLimit':3,'powerups':False}})
        v.start(r);d=r['data']
        self.assertEqual(d['map'],'space')
        self.assertEqual(d['gravity'],465)
        self.assertEqual(d['goals'],[0,0])
        self.assertEqual(d['goalLimit'],3)
        self.assertFalse(d['powerups'])
        self.assertEqual({p['mapName'] for p in r['players'].values()},{'Moon Dome'})
        r=room(config={'volley':{'map':[],'goalLimit':False}})
        v.start(r);self.assertEqual(r['data']['map'],'beach');self.assertEqual(r['data']['goalLimit'],5)

    def test_jump_and_half_bounds(self):
        r=room();v.start(r);d=r['data'];p=r['players']['0'];d['pause']=0
        v.action(r,p,{},0)
        self.assertFalse(p['grounded']);self.assertLess(p['vy'],0)
        p['dx']=1
        for i in range(22):v.tick(r,.03,i*.03)
        self.assertLess(p['y'],v.FLOOR-v.PLAYER_R)
        self.assertLessEqual(p['x'],v.NET_X-v.NET_W/2-v.PLAYER_R)

    def test_low_ball_bounces_on_net(self):
        r=room();v.start(r);d=r['data'];d['pause']=0
        b=d['ball'];b.update(x=456,y=d['netTop']+27,vx=330,vy=0)
        v.tick(r,.055,1)
        self.assertLess(b['vx'],0);self.assertLessEqual(b['x'],v.NET_X-v.NET_W/2-v.BALL_R)

    def test_power_bounce(self):
        r=room();v.start(r);d=r['data'];d['pause']=0
        p=r['players']['0'];p['hits']=2
        b=d['ball'];b.update(x=p['x']+3,y=p['y']-v.PLAYER_R-v.BALL_R+2,vx=0,vy=230)
        v.tick(r,.012,1)
        self.assertEqual(p['hits'],3)
        self.assertEqual(p['feedback'],'SUPER BOUNCE!')
        self.assertLess(b['vy'],-400)
        self.assertEqual(d['rally'],1)
        self.assertGreater(b['flash'],.1)

    def test_point_pause_and_serve(self):
        r=room();v.start(r);d=r['data'];d['pause']=0
        d['ball'].update(x=115,y=v.FLOOR-v.BALL_R-.2,vx=0,vy=180)
        v.tick(r,.03,1)
        self.assertEqual(d['goals'],[0,1]);self.assertEqual(d['lastTeam'],1)
        self.assertEqual(r['players']['1']['score'],1)
        self.assertEqual(d['serve'],1)
        for i in range(12):v.tick(r,.12,i)
        self.assertEqual(d['lastTeam'],-1);self.assertGreater(d['pause'],0)
        self.assertEqual(d['goals'],[0,1])
        json.dumps(r)

    def test_auto_serve_crosses_net_and_scores(self):
        r=room();v.start(r);d=r['data'];serve=d['serve'];crossed=False
        for i in range(160):
            v.tick(r,.03,i*.03)
            if (serve==0 and d['ball']['x']>v.NET_X) or (serve==1 and d['ball']['x']<v.NET_X):crossed=True
            if sum(d['goals']):break
        self.assertTrue(crossed)
        self.assertEqual(d['goals'][serve],1)

    def test_target_wins_and_timeout(self):
        r=room(config={'volley':{'goalLimit':3}});v.start(r);d=r['data']
        for i in range(3):v._point(r,1)
        self.assertEqual(r['phase'],'results')
        self.assertEqual(d['goals'],[3,0]);self.assertEqual(r['players']['0']['score'],3)
        r=room();v.start(r);v.timeout(r)
        self.assertEqual(r['phase'],'results');self.assertIn('tied',r['message'])

if __name__=='__main__':unittest.main()
