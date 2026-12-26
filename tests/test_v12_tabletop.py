"""V12 tabletop features. Run: python tests/test_v12_tabletop.py"""
import copy,json,time
from pathlib import Path
import sys
import unittest
from unittest.mock import patch
sys.path.insert(0,str(Path(__file__).resolve().parents[1]/'src'))
from partygrid.games import board_cards as b,quiz_drawing as q,table_sports as t

def room(mode,module,settings=None,n=2,teams=False):
    start=time.monotonic()
    r={'mode':mode,'phase':'playing','started':start,'until':start+module.MODES[mode][1],
       'data':{},'game_config':{mode:settings or {}},'format':'teams' if teams else 'casual',
       'players':{str(i):{'id':str(i),'name':'P'+str(i),'score':0,'team':i%2,'x':0.,'y':0.,'dx':0.,'dy':0.,'vx':0.,'vy':0.,'color':'#6caffa'} for i in range(n)}}
    module.start(r);return r
def public(module,r,pid):
    return module.public(r,{'id':pid,'display':pid=='tv'},copy.deepcopy(r['data']))
def act(module,r,pid,a,tm=None):
    module.action(r,r['players'][pid],a,r['started']+.1 if tm is None else tm)

class TabletopTests(unittest.TestCase):
    def test_cards_rounds_and_private_assist(self):
        r=room('cards',b,{'rounds':2},4,True);d=r['data'];pid=d['turn']
        mate=next(id for id in r['players'] if id!=pid and r['players'][id]['team']==r['players'][pid]['team'])
        rival=next(id for id in r['players'] if r['players'][id]['team']!=r['players'][pid]['team'])
        card=copy.deepcopy(d['hands'][pid][0])
        act(b,r,pid,{'kind':'assist','target':rival,'card':card['id']})
        self.assertIn(card,d['hands'][pid])
        act(b,r,pid,{'kind':'assist','target':mate,'card':card['id']})
        self.assertIn(card,d['hands'][mate]);self.assertNotIn(card,d['hands'][pid])
        self.assertEqual(public(b,r,'tv')['hand'],[])
        self.assertNotIn('hands',public(b,r,rival));self.assertNotIn('deck',public(b,r,rival))
        self.assertTrue(public(b,r,pid)['card_assist_used'])
        # One empty hand wins the round, not the whole configurable match.
        d['turn']=pid;d['hands'][pid]=[{'id':'last','color':'wild','rank':'wild'}]
        act(b,r,pid,{'kind':'play','card':'last'})
        self.assertEqual(d['card_stage'],'between');self.assertEqual(r['phase'],'playing')
        self.assertEqual(d['card_match_points'][pid],1);self.assertEqual(d['card_match_points'][mate],1)
        self.assertEqual(public(b,r,pid)['can_play'],[])
        tm=d['deadline']+.1;b.tick(r,.1,tm)
        self.assertEqual(d['card_round'],2);self.assertEqual(len(d['hands'][pid]),7)
        self.assertTrue(all(c['id'].startswith('2-') for c in d['hands'][pid]))
    def test_bingo_pattern_and_last_call(self):
        r=room('bingo',b,{'pattern':'corners'});d=r['data']
        self.assertEqual(d['bingo_target'],4);d['boards']={id:list(range(1,26)) for id in r['players']}
        for n in (1,5,21,25):
            pid=d['turn'];act(b,r,pid,{'kind':'call','number':n})
        self.assertEqual(r['phase'],'results');self.assertEqual(d['bingo_last'],25)
        self.assertEqual(d['bingo_recent'],[1,5,21,25]);self.assertEqual(d['bingo_progress']['0'],4)
        self.assertEqual(public(b,r,'tv')['bingo_board'],[])
    def test_quick_ludo_team_and_motion_event(self):
        r=room('ludo',b,{'quick':True},4,True);d=r['data'];pid=d['turn']
        self.assertEqual(d['ludo_target'],2);self.assertTrue(d['ludo_team_mode'])
        mate=next(id for id in r['players'] if id!=pid and r['players'][id]['team']==r['players'][pid]['team'])
        seat=d['ludo_seats'][pid];d['ludo_pawns'][pid][0]=0
        absolute=(seat*13+3)%52;mate_progress=(absolute-d['ludo_seats'][mate]*13)%52;d['ludo_pawns'][mate][0]=mate_progress
        d['ludo_phase']='move';d['ludo_roll']=3
        act(b,r,pid,{'kind':'pawn','pawn':0})
        self.assertEqual(d['ludo_pawns'][mate][0],mate_progress)
        self.assertEqual(d['ludo_event']['old'],0);self.assertEqual(d['ludo_event']['new'],3)
        self.assertEqual(public(b,r,'tv')['ludo_target'],2)
    def test_trivia_streak_and_final_double(self):
        r=room('trivia',q,{'difficulty':'easy'});d=r['data']
        self.assertEqual(d['trivia_answer_time'],12)
        d['trivia_streaks']['0']=2;d['trivia_round']=d['trivia_total'];q.trivia_question(d,r['started'])
        self.assertEqual(d['trivia_multiplier'],2)
        act(q,r,'0',{'choice':d['correct']});self.assertEqual(r['players']['0']['score'],0)
        self.assertNotIn('correct',public(q,r,'1'))
        act(q,r,'1',{'choice':(d['correct']+1)%4})
        self.assertGreater(r['players']['0']['score'],248);self.assertEqual(d['trivia_streaks']['0'],3)
        self.assertEqual(public(q,r,'tv')['trivia_multiplier'],2)
    def test_mines_difficulty_cascade_and_flag(self):
        r=room('mines',q,{'difficulty':'hard'});d=r['data']
        self.assertEqual(d['total_mines'],20)
        act(q,r,'0',{'cell':44});self.assertGreater(len(d['event']['cascade']),0)
        self.assertEqual(len(d['mines']),20);self.assertNotIn('mines',public(q,r,'1'))
        i=next(i for i in range(96) if str(i) not in d['revealed'])
        act(q,r,'1',{'kind':'flag','cell':i});self.assertEqual(d['flags'][str(i)],'1')
    def test_relay_team_undo_hints_gallery_privacy(self):
        r=room('relay',q,{'hints':True},4,True);d=r['data'];artist=d['drawer'];eligible=d['relay_eligible'][0]
        rival=next(id for id in r['players'] if id!=artist and id not in d['relay_eligible'])
        self.assertEqual(len(d['relay_eligible']),1)
        act(q,r,artist,{'line':[20,30,40,50]});act(q,r,artist,{'line':[40,50,60,70]})
        act(q,r,artist,{'undo':True});self.assertEqual(d['lines'],[])
        act(q,r,artist,{'line':[20,30,40,50]})
        act(q,r,rival,{'guess':d['word']});self.assertNotIn(rival,d['guessed'])
        self.assertNotIn('relay_gallery',public(q,r,'tv'));self.assertFalse(public(q,r,rival)['word'])
        self.assertTrue(q.relay_hint(d['word'],10));self.assertNotEqual(q.relay_hint(d['word'],2),d['word'])
        act(q,r,eligible,{'guess':d['word']});self.assertEqual(d['stage'],'reveal')
        q.timeout(r);self.assertEqual(public(q,r,'tv')['relay_gallery'][0]['word'],d['word'])
    def test_pulse_combo_accuracy_and_missed_beat(self):
        r=room('pulse',q,{'difficulty':'hard'});d=r['data']
        self.assertEqual(d['pulse_window'],[.10,.22])
        for beat in d['schedule'][:3]:act(q,r,'0',{'kind':'tap'},beat)
        self.assertGreater(r['players']['0']['score'],30);self.assertEqual(d['pulse_combos']['0'],3)
        q.tick(r,.1,d['schedule'][3]+.3);self.assertEqual(d['pulse_combos']['0'],0)
        s=public(q,r,'0');self.assertNotIn('schedule',s);self.assertEqual(s['pulse_stats']['0']['best'],3)
        self.assertEqual(s['pulse_stats']['0']['accuracy'],75)
    def test_pool_foul_and_ball_in_hand(self):
        r=room('pool',t);d=r['data'];pid=d['turn']
        d.update(first_contact=9,shot=1,moving=True,sunk=[],scratch=False,can_eight=False)
        t.pool_resolve(r);self.assertTrue(d['ball_in_hand']);self.assertNotEqual(d['turn'],pid)
        n=d['turn'];ball=d['balls'][1]
        act(t,r,n,{'x':ball['x'],'y':ball['y']});self.assertTrue(d['ball_in_hand'])
        act(t,r,n,{'x':200,'y':200});self.assertFalse(d['ball_in_hand']);self.assertEqual(d['balls'][0]['x'],200)
    def test_chess_underpromotion_and_draw_resign(self):
        r=room('chess',t);d=r['data'];d['board']=[' ']*64;d['board'][60]='K';d['board'][4]='k';d['board'][8]='P';d['board'][7]='r';d['castle']=''
        white=d['white'];black=d['black'];t.chess_tap(r,r['players'][white],264+27,54+54+27);t.chess_tap(r,r['players'][white],264+27,54+27)
        self.assertEqual(d['promotion_pending']['player'],white)
        act(t,r,black,{'kind':'promote','piece':'q'});self.assertEqual(d['board'][8],'P')
        act(t,r,white,{'kind':'promote','piece':'n'});self.assertEqual(d['board'][0],'N')
        self.assertTrue(d['chess_history']);self.assertIn('Knight',d['last_text'])
        act(t,r,white,{'kind':'offer_draw'});act(t,r,white,{'kind':'accept_draw'});self.assertEqual(r['phase'],'playing')
        act(t,r,black,{'kind':'accept_draw'});self.assertEqual(r['phase'],'results')
        r=room('chess',t);act(t,r,r['data']['white'],{'kind':'resign'});self.assertIn('resignation',r['message'])
    def test_hockey_smooth_input(self):
        r=room('hockey',t);p=r['players']['0'];p['dx']=1
        t.tick(r,.02,r['started']+.02);self.assertGreater(p['vx'],0);self.assertLess(p['vx'],345)
        for i in range(20):t.tick(r,.02,r['started']+.04+i*.02)
        self.assertGreater(p['vx'],250)

if __name__=='__main__':unittest.main()
