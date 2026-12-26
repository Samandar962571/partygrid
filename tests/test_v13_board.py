"""V13 board-family authoritative variants and privacy regressions."""
import copy
import json
import sys
import time
import unittest
from pathlib import Path
from unittest.mock import patch

sys.path.insert(0, str(Path(__file__).resolve().parents[1] / 'src'))
from partygrid.games import board_cards as b


def room(mode, settings=None, n=2, teams=False):
    t = time.monotonic()
    r = {'mode':mode,'phase':'playing','started':t,'until':t+b.MODES[mode][1],
         'data':{},'game_config':{mode:settings or {}},'format':'teams' if teams else 'casual',
         'players':{str(i):{'id':str(i),'name':'P'+str(i),'score':0,'team':i%2,'color':'#66bbff'} for i in range(n)}}
    b.start(r)
    return r


def act(r, pid, kind, **payload):
    b.action(r, r['players'][pid], dict(kind=kind, **payload), r['started']+.1)


def public(r, pid):
    return b.public(r, {'id':pid,'display':pid=='tv'}, copy.deepcopy(r['data']))


def card(cid, color, rank):
    return {'id':cid,'color':color,'rank':rank}


class BoardV13(unittest.TestCase):
    def test_cards_stack_draw_and_no_private_hand_leak(self):
        r=room('cards',{'stackDraw':True,'sortHand':True,'map':'neon'},3);d=r['data']
        pid=d['turn'];op=b.next_id(r,d);third=b.next_id(r,d,start=op)
        d['active_color']='red'
        d['hands'][pid]=[card('public-p1','red','plus2'),card('secret-p1','blue',2)]
        d['hands'][op]=[card('public-p2','green','plus2'),card('secret-p2','wild','wild')]
        d['hands'][third]=[card('secret-p3','yellow',2)]
        act(r,pid,'play',card='public-p1')
        self.assertEqual(d['turn'],op);self.assertEqual(d['card_pending_draw'],2)
        self.assertEqual(public(r,op)['can_play'],['public-p2'])
        self.assertIn(pid,public(r,'tv')['card_one_left'])
        s=public(r,op);self.assertNotIn('time',s['card_event']);self.assertNotIn('secret-p1',json.dumps(s))
        self.assertNotIn('hands',s);self.assertNotIn('deck',s);self.assertEqual(public(r,'tv')['hand'],[])
        act(r,op,'play',card='secret-p2')
        self.assertEqual(d['card_pending_draw'],2)
        act(r,op,'play',card='public-p2')
        self.assertEqual(d['turn'],third);self.assertEqual(d['card_pending_draw'],4)
        act(r,third,'draw')
        self.assertEqual(d['card_pending_draw'],0);self.assertEqual(len(d['hands'][third]),5)
        self.assertEqual(public(r,third)['card_theme'],'neon')
        self.assertNotIn('secret-p3',json.dumps(public(r,'tv')))

    def test_card_default_plus_two_and_sorted_canvas_taps(self):
        r=room('cards',{'sortHand':True},3);d=r['data'];pid=d['turn'];op=b.next_id(r,d)
        d['active_color']='red';d['hands'][pid]=[card('zz','red','plus2'),card('aa','blue',1)]
        b.card_sort(d,pid);self.assertEqual(d['hands'][pid][1]['id'],'zz')
        n=len(d['hands'][op]);x,y,w,h=b.card_box(1,2)
        act(r,pid,'tap',x=x+w/2,y=y+h/2)
        self.assertEqual(d['card_pending_draw'],0);self.assertEqual(len(d['hands'][op]),n+2)
        self.assertNotEqual(d['turn'],op)

    def test_cards_stack_timeout_pays_penalty(self):
        r=room('cards',{'stackDraw':True});d=r['data'];pid=d['turn'];d['card_pending_draw']=6
        n=len(d['hands'][pid]);b.cards_tick(r,d['deadline']+.1)
        self.assertEqual(d['card_pending_draw'],0);self.assertEqual(len(d['hands'][pid]),n+6)

    def test_bingo_speed_near_notice_is_private_and_projected(self):
        r=room('bingo',{'turnTime':8,'pattern':'one-line','map':'carnival'});d=r['data']
        d['boards']['0']=list(range(1,26))
        d['boards']['1']=[1,6,7,8,9,10,2,11,12,13,14,15,3,16,17,18,19,20,4,21,22,23,24,25,5]
        d['boards']['1'][18],d['boards']['1'][19]=d['boards']['1'][19],d['boards']['1'][18]
        # 1-4 only creates a one-call-away row for player 0, not viewer 1.
        for n in (1,2,3,4):act(r,d['turn'],'call',number=n)
        s=public(r,'0');v=public(r,'1');tv=public(r,'tv')
        self.assertAlmostEqual(d['deadline']-d['turn_started'],8,places=6)
        self.assertTrue(s['bingo_near']);self.assertFalse(v['bingo_near']);self.assertFalse(tv['bingo_near'])
        self.assertNotIn('boards',v);self.assertNotIn('bingo_near_private',v);self.assertEqual(tv['bingo_board'],[])
        self.assertEqual(s['bingo_event']['number'],4);self.assertNotIn('time',s['bingo_event'])
        self.assertEqual(s['bingo_theme'],'carnival')

    def test_ludo_capture_bonus_and_public_capture_event(self):
        r=room('ludo',{'captureBonus':True,'turnTime':8,'map':'night','animationSpeed':'fast'});d=r['data'];pid=d['turn'];other=b.next_id(r,d)
        seat=d['ludo_seats'][pid];pos=3;absolute=(seat*13+pos)%52
        rival=(absolute-d['ludo_seats'][other]*13)%52
        self.assertNotIn(absolute,b.SAFE)
        d['ludo_pawns'][pid][0]=0;d['ludo_pawns'][other][0]=rival;d['ludo_phase']='move';d['ludo_roll']=3
        act(r,pid,'pawn',pawn=0)
        self.assertEqual(d['ludo_pawns'][other][0],-1);self.assertEqual(d['turn'],pid)
        self.assertEqual(d['ludo_event']['victims'],[{'player':other,'pawn':0,'old':rival}])
        self.assertAlmostEqual(d['deadline']-d['turn_started'],8,places=6)
        v=public(r,'tv')
        self.assertEqual(v['ludo_theme'],'night');self.assertEqual(v['ludo_animation_speed'],'fast');self.assertNotIn('time',v['ludo_event'])
        self.assertEqual(v['ludo_legal'],[])

    def test_ludo_auto_single_and_default_choice(self):
        for setting in (False,True):
            r=room('ludo',{'autoSingle':setting,'quick':True,'map':'mithai'});d=r['data'];pid=d['turn']
            d['ludo_pawns'][pid]=[5,-1]
            with patch.object(b.random,'randint',return_value=3):act(r,pid,'roll')
            if setting:
                self.assertEqual(d['ludo_pawns'][pid][0],8);self.assertTrue(d['ludo_event']['automatic'])
                self.assertEqual(d['ludo_phase'],'roll');self.assertNotEqual(d['turn'],pid)
            else:
                self.assertEqual(d['ludo_pawns'][pid][0],5);self.assertEqual(b.ludo_legal(d,pid),[0])
                self.assertEqual(d['ludo_phase'],'move');self.assertEqual(d['turn'],pid)

if __name__=='__main__':
    unittest.main()
