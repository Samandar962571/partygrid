"""Regression checks for the nonviolent Cosmic Bumpers paint party."""
import json
import math
import unittest
from partygrid.games import cosmic_bumpers as b

def room(n=2,mapid='nebula',powerups=True,format='casual'):
    return dict(mode='bump',phase='playing',until=65,format=format,data={},
      game_config={'bump':{'map':mapid,'powerups':powerups}},
      players={str(i):dict(id=str(i),name='Roller '+str(i),color=['#4ae0f0','#fd8aaf','#bce784','#d2a1ed'][i%4],team=i%2,
          dx=0.,dy=0.,alive=True) for i in range(n)})

class CosmicTests(unittest.TestCase):
    def test_all_maps_spawns_clear_and_paths_open(self):
        for mode in b.MAPS:
            r=room(8,mode);b.start(r);d=r['data']
            self.assertEqual(d['map'],mode)
            self.assertEqual(len(d['tiles']),b.COLS*b.ROWS)
            self.assertEqual(len(d['bumpers']),3)
            self.assertTrue(all(b._free(d,p['x'],p['y']) for p in b.players(r)))
            self.assertTrue(all(d['tiles'][k] is None for k in d['blocked']))
            for mover in d['bumpers']:
                for i in range(21):
                    a=i*math.tau/20;x=mover['baseX']+mover['ampX']*math.sin(a);y=mover['baseY']+mover['ampY']*math.sin(a)
                    self.assertTrue(b._free(d,x,y,mover['r']),f'{mode} bumper path intersects a wall')
            json.dumps(r)

    def test_roll_and_pop_claim_tiles(self):
        r=room(powerups=False);b.start(r);p=r['players']['0'];d=r['data'];old=p['score']
        p['dx']=1
        for i in range(12):b.tick(r,.03,i*.03)
        self.assertGreater(p['x'],b.center(1,1)[0]);self.assertGreater(p['painted'],old)
        old=p['score'];b.action(r,p,{},1)
        self.assertGreater(p['score'],old);self.assertEqual(p['popCooldown'],b.POP_COOLDOWN)
        scored=p['score'];b.action(r,p,{},1.1);self.assertEqual(p['score'],scored)
        self.assertEqual(len(d['pickups']),0)

    def test_contact_tags_are_soft_and_scoring(self):
        r=room(powerups=False);b.start(r);p,q=b.players(r)
        p.update(x=420,y=430,vx=200,vy=0,dx=1,dy=0)
        q.update(x=453,y=430,vx=-55,vy=0,dx=0,dy=0)
        b.tick(r,.02,0)
        self.assertEqual(p['tags'],1);self.assertEqual(q['tags'],0)
        self.assertEqual(p['feedback'],'PAINT TAG!')
        self.assertEqual(p['score'],p['painted']+3)
        self.assertTrue(p['alive'] and q['alive'])
        p.update(x=420,y=430,vx=200,vy=0,dx=1,dy=0)
        q.update(x=453,y=430,vx=-55,vy=0,dx=0,dy=0)
        b.tick(r,.02,.02)
        self.assertEqual(p['tags'],1)

    def test_team_tiles_are_not_stolen_by_teammates(self):
        r=room(4,format='teams',powerups=False);b.start(r)
        p,q=r['players']['0'],r['players']['2'];x,y=b.center(7,0)
        b._paint(r,p,x,y,0);changed=b._paint(r,q,x,y,0)
        self.assertEqual(changed,0);self.assertEqual(r['data']['tiles'][7],p['id'])

    def test_pickups_and_moving_rubber_bumper(self):
        r=room();b.start(r);d=r['data'];p=r['players']['0']
        item={'id':100,'kind':'rainbow','x':p['x'],'y':p['y']};d['pickups'].append(item)
        b.tick(r,.01,0);self.assertNotIn(item,d['pickups']);self.assertGreater(p['wideTime'],5)
        mover=d['bumpers'][0];old=mover['x']
        b.tick(r,.08,.1);self.assertNotEqual(mover['x'],old)
        p.update(x=mover['x'],y=mover['y'],heading=0.,vx=0.,vy=0.)
        b.tick(r,.02,.12)
        self.assertGreater(math.hypot(p['x']-mover['x'],p['y']-mover['y']),b.R)
        self.assertTrue(p['alive'])

    def test_invalid_map_and_time_up(self):
        r=room(mapid=[]);b.start(r);self.assertEqual(r['data']['map'],'nebula')
        p=r['players']['0'];b.action(r,p,{},0);b.timeout(r)
        self.assertEqual(r['phase'],'results');self.assertIn(p['name'],r['message'])

if __name__=='__main__':unittest.main()
