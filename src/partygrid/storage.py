"""Opt-in durable room checkpoint storage for a single authoritative process.

Active physics is not replayed from stale snapshots. A recovered room resumes in
its lobby with identity tokens, settings, statistics and completed-round points.
"""
import json,os,sqlite3,time
from contextlib import contextmanager
from pathlib import Path
from .common import now
ROOM_FIELDS={'code','host','layout','format','round_count','tournament','team_result','game_config','content_packs','chat','votes','mvp','ready_required','team_shuffle','bot_level','password','locked','muted','phase','mode'}
PLAYER_FIELDS={'id','token','name','color','avatar','display','spectator','bot','ready','team','wins','matches','profile_id','score'}
class CheckpointStore:
    def __init__(self,path):
        self.path=Path(path).expanduser();self.path.parent.mkdir(parents=True,exist_ok=True)
        with self.connect() as db:
            db.execute('PRAGMA journal_mode=WAL')
            db.execute('CREATE TABLE IF NOT EXISTS rooms (code TEXT PRIMARY KEY, saved REAL NOT NULL, state TEXT NOT NULL)')
        try:self.path.chmod(0o600)
        except OSError:pass
    @contextmanager
    def connect(self):
        db=sqlite3.connect(self.path,timeout=3)
        try:
            db.execute('PRAGMA synchronous=NORMAL')
            with db:yield db
        finally:db.close()
    @staticmethod
    def project(rooms):
        def member(p):return {k:v for k,v in p.items() if k in PLAYER_FIELDS}
        result={}
        for key,r in rooms.items():
            if not any(not p.get('bot') for p in r.get('players',{}).values()) and not r.get('display'):continue
            out={k:v for k,v in r.items() if k in ROOM_FIELDS}
            out['players']={pid:member(p) for pid,p in r['players'].items()}
            out['display']=member(r['display']) if r.get('display') else None
            result[key]=out
        # Deep copy only small checkpoints; never serialize transient game geometry.
        return json.loads(json.dumps(result))
    def save(self,projected):
        with self.connect() as db:
            saved=time.time()
            db.executemany('INSERT INTO rooms (code,saved,state) VALUES (?,?,?) ON CONFLICT(code) DO UPDATE SET saved=excluded.saved,state=excluded.state WHERE rooms.state<>excluded.state OR rooms.saved<excluded.saved-60',
                           [(k,saved,json.dumps(v,separators=(',',':'))) for k,v in projected.items()])
            db.execute('CREATE TEMP TABLE IF NOT EXISTS active_codes (code TEXT PRIMARY KEY)')
            db.execute('DELETE FROM active_codes')
            db.executemany('INSERT INTO active_codes(code) VALUES (?)',[(k,) for k in projected])
            db.execute('DELETE FROM rooms WHERE code NOT IN (SELECT code FROM active_codes)')
    def load(self,ttl=1800):
        with self.connect() as db:
            rows=db.execute('SELECT code,state FROM rooms WHERE saved>=?',(time.time()-ttl,)).fetchall()
        rooms={};t=now()
        for key,raw in rows:
            try:
                r=json.loads(raw)
                interrupted=r.get('phase')=='playing'
                tournament=r.get('tournament')
                pending=False
                if isinstance(tournament,dict):
                    history=tournament.get('history',[])
                    committed=max((int(x.get('round',0)) for x in history if isinstance(x,dict)),default=0)
                    target=int(tournament.get('target',0))
                    if target<=0 or committed>target:
                        r['tournament']=None
                    else:
                        tournament['round']=committed
                        pending=committed<target
                r.update(phase='lobby',until=0,data={},message='Room recovered after server restart. Start a new match or resume the series.',spectators={},scored=False,recover_pending=pending)
                for p in list(r.get('players',{}).values())+([r['display']] if r.get('display') else []):p.update(last=t,last_input=0,x=0,y=0,dx=0,dy=0,alive=True,finished=False,action=False,carry=None)
                rooms[key]=r
            except (ValueError,KeyError,TypeError):continue
        return rooms
