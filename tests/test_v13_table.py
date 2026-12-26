"""V13 table sports upgrades: authoritative clocks, spin, rink physics and renderer variants."""
import copy
import json
import math
import shutil
import subprocess
import time
import unittest
from pathlib import Path

from partygrid.games import table_sports as game

ROOT = Path(__file__).resolve().parents[1]


def room(mode, settings=None):
    started = time.monotonic()
    r = dict(mode=mode, phase='playing', started=started, until=started+480, data={},
             game_config={mode:settings or {}}, players={str(i):dict(id=str(i),name='Player '+str(i+1),score=0,
                 x=0.,y=0.,dx=0.,dy=0.,vx=0.,vy=0.,color=('#69c8ef','#fa838d')[i]) for i in range(2)})
    game.start(r)
    return r


def act(r, pid, **a):
    game.action(r,r['players'][pid],a,r['started'])


class V13TableSportsTests(unittest.TestCase):
    def test_pool_spin_selectors_own_turn_only(self):
        r=room('pool',{'map':'sapphire','hints':False});d=r['data'];owner=d['turn'];other=next(x for x in d['order'] if x!=owner)
        self.assertEqual(d['map'],'sapphire');self.assertFalse(d['pool_hints'])
        act(r,other,x=140,y=485);act(r,other,kind='spin',spin=1)
        self.assertEqual(d['pool_spin'],0)
        act(r,owner,x=140,y=485)
        self.assertEqual(d['pool_spin'],-1);self.assertEqual(d['shot'],0);self.assertFalse(d['moving'])
        act(r,owner,x=290,y=485)
        self.assertEqual(d['pool_spin'],1)
        act(r,owner,kind='spin',spin=True);self.assertEqual(d['pool_spin'],1)
        act(r,owner,x=620,y=270)
        self.assertTrue(d['moving']);self.assertEqual(d['shot'],1)
        self.assertEqual(d['pool_spin'],0);self.assertEqual(d['balls'][0]['spin'],1)
        act(r,owner,kind='spin',spin=-1);self.assertEqual(d['pool_spin'],0)

    def test_pool_side_spin_affects_cushion_bounded(self):
        outcomes=[]
        for spin in (-1.,0.,1.):
            r=room('pool');d=r['data'];d['moving']=True
            cue=d['balls'][0];cue.update(x=game.PL+game.R+.1,y=200.,vx=-400.,vy=0.,spin=spin)
            game.pool_tick(r,.009,r['started']+.009)
            self.assertGreater(cue['vx'],0.)
            self.assertLessEqual(math.hypot(cue['vx'],cue['vy']),400.)
            self.assertLessEqual(abs(cue['spin']),abs(spin))
            outcomes.append(cue['vy'])
        self.assertLess(outcomes[0],0);self.assertAlmostEqual(outcomes[1],0.);self.assertGreater(outcomes[2],0)

    def test_pool_clock_default_and_expiry(self):
        r=room('pool',{'turnTime':0});d=r['data'];old=d['turn']
        game.pool_tick(r,60,r['started']+60);self.assertEqual(d['turn'],old)
        r=room('pool',{'turnTime':8});d=r['data'];owner=d['turn']
        game.pool_tick(r,7.9,r['started']+7.9);self.assertEqual(d['turn'],owner)
        game.pool_tick(r,.2,r['started']+8.1);self.assertNotEqual(d['turn'],owner)
        self.assertTrue(d['ball_in_hand']);self.assertIn('clock',d['pool_foul']);self.assertEqual(d['pool_shot_remaining'],8.)
        act(r,d['turn'],x=210,y=200);self.assertFalse(d['ball_in_hand'])
        act(r,d['turn'],x=620,y=270);left=d['pool_shot_remaining'];game.pool_tick(r,.02,r['started']+8.12)
        self.assertEqual(d['pool_shot_remaining'],left)

    def test_chess_clock_changes_only_active_side(self):
        r=room('chess',{'map':'midnight','chessClock':60,'hints':False});d=r['data']
        self.assertEqual(d['map'],'midnight');self.assertFalse(d['chess_hints'])
        game.tick(r,5,r['started']+5);self.assertEqual(d['chess_clock'],{'w':55.,'b':60.})
        # e2->e4 is legal even when dots are hidden.
        act(r,d['white'],x=game.BXS+4*game.BS+27,y=game.BYS+6*game.BS+27)
        act(r,d['white'],x=game.BXS+4*game.BS+27,y=game.BYS+4*game.BS+27)
        self.assertEqual(d['side'],'b');self.assertEqual(d['board'][36],'P')
        game.tick(r,60,r['started']+65)
        self.assertEqual(r['phase'],'results');self.assertEqual(r['players'][d['white']]['score'],10)
        self.assertIn('wins on time',r['message'])
        visible=game.public(r,{'id':'0'},copy.deepcopy(d));self.assertNotIn('positions',visible)
        self.assertEqual(visible['chess_clock']['b'],0.)
        r=room('chess');game.tick(r,100,r['started']+100);self.assertEqual(r['phase'],'playing')

    def test_hockey_map_difficulty_and_match_point(self):
        r=room('hockey',{'map':'space','difficulty':'hard','goalLimit':5,'powerups':True});d=r['data']
        self.assertEqual(d['goal_limit'],5);self.assertEqual(d['mallet_radius'],23);self.assertEqual(d['puck_drag'],.06)
        p=r['players']['0'];p.update(x=480.-11,dx=1.)
        game.hockey_tick(r,.03,r['started']+.03);self.assertLessEqual(p['x'],480-d['mallet_radius'])
        p['score']=3;d['puck'].update(x=game.HR-game.PU-.5,y=270.,vx=400.,vy=0)
        game.hockey_tick(r,.03,r['started']+.06)
        self.assertEqual(p['score'],4);self.assertTrue(d['match_point']);self.assertTrue(d['power_puck'])
        d['serve_until']=0;d['puck'].update(x=game.HR-game.PU-.5,y=270.,vx=400.,vy=0)
        game.hockey_tick(r,.03,r['started']+2.)
        self.assertEqual(p['score'],5);self.assertEqual(r['phase'],'results')
        r=room('hockey',{'map':'INVALID','goalLimit':999,'difficulty':False});d=r['data'];self.assertEqual((d['map'],d['goal_limit'],d['mallet_radius']),('classic',7,26))

    def test_hockey_space_friction_is_lower(self):
        speeds=[]
        for theme in ('classic','space'):
            r=room('hockey',{'map':theme});d=r['data'];b=d['puck'];b.update(x=480.,y=150.,vx=300.,vy=0.)
            game.hockey_tick(r,.1,r['started']+.1);speeds.append(math.hypot(b['vx'],b['vy']))
        self.assertGreater(speeds[1],speeds[0])

    def test_modern_renderer_variants_native_canvas(self):
        if not shutil.which('node'):self.skipTest('node not available')
        prerequisite=subprocess.run(['node','-e',"require('@napi-rs/canvas')"],cwd=ROOT,capture_output=True)
        if prerequisite.returncode:self.skipTest('native Canvas not installed')
        snapshots=[]
        for mode,themes in [('pool',('classic','ruby','sapphire')),('chess',('classic','marble','midnight')),('hockey',('classic','space','neon'))]:
            for theme in themes:
                r=room(mode,{'map':theme,'turnTime':8,'chessClock':60,'goalLimit':5,'powerups':True})
                d=game.public(r,{'id':'0'},copy.deepcopy(r['data']))
                snapshots.append({'mode':mode,'phase':'playing','data':d,'players':list(r['players'].values()),'you':'0'})
        result=subprocess.run(['node','-e',"""
          const assert=require('node:assert/strict');const {createCanvas}=require('@napi-rs/canvas');
          const renderer=require('./web/games/modern/tabletop_core.js');
          const states=JSON.parse(require('node:fs').readFileSync(0,'utf8'));
          for(const reduced of [false,true]){globalThis.PG_REDUCED_MOTION=reduced;
            for(const s of states){const c=createCanvas(960,540),ctx=c.getContext('2d');renderer.draw(ctx,s,{},0);
              assert.equal(ctx.getImageData(0,0,1,1).data[3],255);}}
        """],cwd=ROOT,input=json.dumps(snapshots),capture_output=True,text=True)
        self.assertEqual(result.returncode,0,result.stderr)

if __name__=='__main__':unittest.main()
