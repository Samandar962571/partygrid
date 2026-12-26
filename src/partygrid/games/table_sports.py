"""Tabletop and arcade games for PartyGrid; dependency-free game rules."""
import math
import time

MODES = {
    'pool': ('8 Ball Pool', 240, 2, 2, 'Sink your group, then the black 8. Optional side spin, tap to aim; distance sets power.', 'tap', False),
    'chess': ('Chess Club', 480, 2, 2, 'Classic chess with legal moves, optional clocks, promotion, draw and resign.', 'tap', False),
    'hockey': ('Air Hockey', 90, 2, 2, 'Drag your mallet, defend your half and bump the puck into the opposing goal.', 'move', False),
}

CONTROLLER_KEYS={"promotion_pending","draw_offer","chess_history","last_text","move_count","ball_in_hand","pool_foul","serve_remaining","event","afk_remaining","pool_spin","pool_shot_remaining","pool_shot_limit","pool_hints","chess_clock","chess_clock_limit","goal_limit","match_point","power_puck"}
def clamp(x, lo, hi): return max(lo, min(hi, x))
def players(r): return list(r['players'].values())
def config(r):
    conf=r.get('game_config',{}).get(r['mode'],{})
    return conf if isinstance(conf,dict) else {}
def choice(v,allowed,default):return v if v in allowed else default
def bounded_int(v,lo,hi,default):return v if type(v) is int and lo<=v<=hi else default
def finish(r,msg,winner=None):
    r.update(phase='results', message=msg, until=0)
    if winner is not None and winner in r['players']:
        r['players'][winner]['score'] += 10
def tap(a):
    try:
        x,y=float(a['x']),float(a['y'])
        return (x,y) if math.isfinite(x) and math.isfinite(y) else (None,None)
    except (KeyError, ValueError, TypeError): return None,None

# Pool: fixed groups; table dimensions are also used by the client.
PL,PR,PT,PB,R = 118,842,94,446,12
POCKETS=[(PL,PT),(480,PT),(PR,PT),(PL,PB),(480,PB),(PR,PB)]
BALL_ORDER=[1,10,2,11,8,3,4,12,5,13,14,6,15,7,9]

def pool_init(r):
    ps=players(r);conf=config(r); balls=[dict(n=0,x=270.,y=270.,vx=0.,vy=0.,pocketed=False,spin=0.)]
    for row in range(5):
        for j in range(row+1):
            n=BALL_ORDER[row*(row+1)//2+j]
            balls.append(dict(n=n,x=620.+row*(R*1.76),y=270.+(j-row/2)*(R*2+1),vx=0.,vy=0.,pocketed=False))
    r['data'].update(balls=balls,turn=ps[0]['id'],order=[p['id'] for p in ps],groups={ps[0]['id']:'solid',ps[1]['id']:'stripe'},moving=False,sunk=[],scratch=False,notice='Solids break! Tap toward your target. Farther tap = harder shot.',shot=0, event_seq=0, event=None,first_contact=None,ball_in_hand=False,pool_foul='',map=choice(conf.get('map'),('classic','emerald','sapphire','ruby'),'classic'),pool_spin=0,pool_hints=conf.get('hints') is not False,pool_shot_limit=bounded_int(conf.get('turnTime'),8,30,0),pool_shot_remaining=float(bounded_int(conf.get('turnTime'),8,30,0)))
def group(n):
    return 'solid' if 1<=n<=7 else 'stripe' if 9<=n<=15 else 'other'
def pool_remaining(d,g):
    return sum(not b['pocketed'] and group(b['n'])==g for b in d['balls'])
def pool_respot(d):
    cue=d['balls'][0]
    for y in (270,235,305,195,345,145,395):
        for x in (270,230,180,310,350,390):
            if all(b['pocketed'] or b['n']==0 or math.hypot(b['x']-x,b['y']-y)>2*R+2 for b in d['balls']):
                cue.update(x=x,y=y,vx=0.,vy=0.,pocketed=False);return
    cue.update(x=190,y=270,vx=0.,vy=0.,pocketed=False)
def pool_place(r,p,x,y):
    d=r['data'];cue=d['balls'][0]
    if d['moving'] or d['turn']!=p['id'] or not d['ball_in_hand']:return False
    if not PL+R<=x<=PR-R or not PT+R<=y<=PB-R or any(math.hypot(x-px,y-py)<30 for px,py in POCKETS) or any(not b['pocketed'] and b['n'] and math.hypot(b['x']-x,b['y']-y)<2*R+1 for b in d['balls']):
        d['notice']='Place the cue ball on an open part of the table.';return False
    cue.update(x=x,y=y,vx=0.,vy=0.,pocketed=False);d['ball_in_hand']=False;d['notice']='Cue placed. Aim your shot.'
    return True
def pool_shot(r,p,x,y):
    d=r['data'];cue=d['balls'][0]
    if d['moving'] or d['turn']!=p['id'] or cue['pocketed']:return
    if d.get('ball_in_hand'):
        pool_place(r,p,x,y);return
    vx,vy=x-cue['x'],y-cue['y'];dist=math.hypot(vx,vy)
    if dist<10:return
    speed=clamp(dist*2.25,130,830)
    cue.update(vx=vx/dist*speed,vy=vy/dist*speed,spin=float(d.get('pool_spin',0)))
    d['pool_spin']=0
    d.update(moving=True,sunk=[],scratch=False,first_contact=None,pool_foul='',shot=d['shot']+1,notice='Rolling…',can_eight=pool_remaining(d,d['groups'][p['id']])==0)
def effect(d,kind,t,**kw):
    d['event_seq']=d.get('event_seq',0)+1
    d['event']=dict(seq=d['event_seq'],kind=kind,time=t,**kw)
def pool_resolve(r,t=None):
    t=time.monotonic() if t is None else t
    d=r['data'];cur=d['turn'];other=next(i for i in d['order'] if i!=cur);own=d['groups'][cur]
    for n in d['sunk']:
        owner=next((i for i,g in d['groups'].items() if g==group(n)),None)
        if owner in r['players']:r['players'][owner]['score']+=1
    first=d.get('first_contact')
    # A synthetic pre-shot state (used by replay fixtures) may only contain sunk numbers.
    if first is None and d.get('shot',0)==0 and d['sunk']:first=d['sunk'][0]
    foul=('Scratch: cue ball pocketed' if d['scratch'] else 'No object ball touched' if first is None else 'Wrong first contact' if (first!=8 if d.get('can_eight') else group(first)!=own) else '')
    d['pool_foul']=foul
    if 8 in d['sunk']:
        win=d.get('can_eight',False) and not foul
        winner=cur if win else other
        finish(r, r['players'][winner]['name']+(' cleared the table!' if win else ' wins: 8-ball pocketed early or with a foul.'),winner)
        effect(d,'win',t,name=r['players'][winner]['name']);d['moving']=False;return
    if foul:
        if d['scratch']:pool_respot(d)
        d['turn']=other;d['ball_in_hand']=True;d['notice']=foul+'. Opponent may place the cue ball.';effect(d,'scratch' if d['scratch'] else 'foul',t)
    elif any(group(n)==own for n in d['sunk']):d['notice']='Nice pocket! Shoot again.';effect(d,'keep',t,count=len(d['sunk']))
    else:d['turn']=other;d['notice']='Next player shoots.';effect(d,'turn',t,name=r['players'][other]['name'])
    if not d.get('ball_in_hand') and pool_remaining(d,d['groups'][d['turn']])==0:d['notice']='Your group is clear. Pocket the 8!'
    d['moving']=False;d['pool_spin']=0;d['pool_shot_remaining']=float(d.get('pool_shot_limit',0))
    d['balls'][0]['spin']=0.
def pool_tick(r,dt,t=None):
    t=time.monotonic() if t is None else t
    d=r['data']
    if not d['moving']:
        limit=d.get('pool_shot_limit',0)
        if limit and r.get('phase')=='playing':
            d['pool_shot_remaining']=max(0.,d.get('pool_shot_remaining',limit)-max(0.,dt))
            if d['pool_shot_remaining']<=0:
                d['turn']=next(i for i in d['order'] if i!=d['turn']);d['ball_in_hand']=True
                d.update(pool_foul='Shot clock expired',notice='Time! Opponent may place the cue ball.',pool_spin=0,pool_shot_remaining=float(limit))
                d['balls'][0]['spin']=0.;effect(d,'foul',t)
        return
    # Substeps avoid tunneling through balls and pockets.
    steps=max(1,math.ceil(dt*180));h=dt/steps
    for _ in range(steps):
        active=[b for b in d['balls'] if not b['pocketed']]
        for b in active:
            b['x']+=b['vx']*h;b['y']+=b['vy']*h
            if any(math.hypot(b['x']-px,b['y']-py)<25 for px,py in POCKETS):
                effect(d,'pocket',t,x=b['x'],y=b['y'],ball=b['n']);b.update(pocketed=True,vx=0.,vy=0.)
                if b['n']==0:d['scratch']=True
                else:d['sunk'].append(b['n'])
                continue
            # Arcade side-spin: only a selected cue spin alters cushion tangential velocity.
            # It dissipates and never boosts ball energy beyond the pre-bounce speed.
            spin=b.get('spin',0.) if b['n']==0 else 0.
            oldspeed=math.hypot(b['vx'],b['vy']);bounced=False
            if b['x']<PL+R or b['x']>PR-R:
                b['x']=clamp(b['x'],PL+R,PR-R);b['vx']*=-.86;b['vy']+=spin*b['vx']*.24;bounced=True
            if b['y']<PT+R or b['y']>PB-R:
                b['y']=clamp(b['y'],PT+R,PB-R);b['vy']*=-.86;b['vx']-=spin*b['vy']*.24;bounced=True
            if bounced:
                speed=math.hypot(b['vx'],b['vy'])
                if speed>oldspeed and speed>0:b['vx']*=oldspeed/speed;b['vy']*=oldspeed/speed
                if b['n']==0:b['spin']=spin*.58
            elif b['n']==0:b['spin']=spin*math.exp(-.45*h)
        active=[b for b in active if not b['pocketed']]
        for i,b in enumerate(active):
            for c in active[i+1:]:
                x,y=c['x']-b['x'],c['y']-b['y'];dist=math.hypot(x,y)
                if dist>=2*R:continue
                if dist<1e-7:x,y,dist=1.,0.,1.
                nx,ny=x/dist,y/dist;sep=(2*R-dist)/2+.01
                b['x']-=sep*nx;b['y']-=sep*ny;c['x']+=sep*nx;c['y']+=sep*ny
                vel=(b['vx']-c['vx'])*nx+(b['vy']-c['vy'])*ny
                if vel>0:
                    if d.get('first_contact') is None and (b['n']==0 or c['n']==0):d['first_contact']=c['n'] if b['n']==0 else b['n']
                    if b['n']==0:b['spin']=b.get('spin',0)*.55
                    if c['n']==0:c['spin']=c.get('spin',0)*.55
                    impulse=.975*vel
                    b['vx']-=impulse*nx;b['vy']-=impulse*ny;c['vx']+=impulse*nx;c['vy']+=impulse*ny
        for b in active:
            speed=math.hypot(b['vx'],b['vy']);speed2=max(0,speed-125*h)
            if speed2<6:b['vx']=b['vy']=0.
            elif speed:b['vx']*=speed2/speed;b['vy']*=speed2/speed
    if not any(math.hypot(b['vx'],b['vy'])>0 for b in d['balls'] if not b['pocketed']):pool_resolve(r,t)

# Chess. White = uppercase; rows run 8 through 1. Standard moves incl.
# castling, en passant, check/checkmate, stalemate and auto queen promotion.
INITIAL='rnbqkbnrpppppppp'+' '*32+'PPPPPPPPRNBQKBNR'
BXS,BYS,BS=264,54,54
ORTH=[(1,0),(-1,0),(0,1),(0,-1)]
DIAG=[(1,1),(-1,1),(1,-1),(-1,-1)]
KNIGHT=[(2,1),(1,2),(2,-1),(1,-2),(-2,1),(-1,2),(-2,-1),(-1,-2)]
def side(piece):return 'w' if piece!=' ' and piece.isupper() else 'b' if piece!=' ' else None
def other(s):return 'b' if s=='w' else 'w'
def xy(i):return i%8,i//8
def square(x,y):return y*8+x
def inside(x,y):return 0<=x<8 and 0<=y<8
def attacked(b,i,by):
    x,y=xy(i); pawn='P' if by=='w' else 'p';dy=1 if by=='w' else -1
    for dx in (-1,1):
        if inside(x+dx,y+dy) and b[square(x+dx,y+dy)]==pawn:return True
    for dx,dy in KNIGHT:
        if inside(x+dx,y+dy) and b[square(x+dx,y+dy)]==('N' if by=='w' else 'n'):return True
    for dx,dy in ORTH+DIAG:
        a,c=x+dx,y+dy;steps=1
        while inside(a,c):
            p=b[square(a,c)]
            if p!=' ':
                if side(p)==by:
                    k=p.lower()
                    if (k=='k' and steps==1) or k=='q' or (k=='b' and (dx,dy) in DIAG) or (k=='r' and (dx,dy) in ORTH):return True
                break
            a+=dx;c+=dy;steps+=1
    return False
def checked(b,s):
    k='K' if s=='w' else 'k'
    return k not in b or attacked(b,b.index(k),other(s))
def pseudo(d,i):
    b=d['board'];p=b[i];s=side(p);x,y=xy(i);k=p.lower()
    if p==' ':return []
    moves=[]
    if k=='p':
        dy=-1 if s=='w' else 1
        if inside(x,y+dy) and b[square(x,y+dy)]==' ':
            moves.append(square(x,y+dy))
            if y==(6 if s=='w' else 1) and b[square(x,y+2*dy)]==' ':moves.append(square(x,y+2*dy))
        for dx in (-1,1):
            if inside(x+dx,y+dy):
                j=square(x+dx,y+dy)
                if side(b[j])==other(s) and b[j].lower()!='k':moves.append(j)
                elif j==d['ep'] and b[j]==' ' and b[square(x+dx,y)]==('p' if s=='w' else 'P'):moves.append(j)
    elif k=='n':
        moves=[square(x+dx,y+dy) for dx,dy in KNIGHT if inside(x+dx,y+dy) and side(b[square(x+dx,y+dy)])!=s and b[square(x+dx,y+dy)].lower()!='k']
    else:
        directions=ORTH if k=='r' else DIAG if k=='b' else ORTH+DIAG
        for dx,dy in directions:
            a,c=x+dx,y+dy
            while inside(a,c):
                j=square(a,c)
                if side(b[j])==s:break
                if b[j].lower()!='k':moves.append(j)
                if b[j]!=' ' or k=='k':break
                a+=dx;c+=dy
        if k=='k' and i==(60 if s=='w' else 4) and not checked(b,s):
            rook='R' if s=='w' else 'r'
            ks='K' if s=='w' else 'k';qs='Q' if s=='w' else 'q'
            if ks in d['castle'] and b[i+3]==rook and b[i+1]==b[i+2]==' ' and not attacked(b,i+1,other(s)) and not attacked(b,i+2,other(s)):moves.append(i+2)
            if qs in d['castle'] and b[i-4]==rook and b[i-1]==b[i-2]==b[i-3]==' ' and not attacked(b,i-1,other(s)) and not attacked(b,i-2,other(s)):moves.append(i-2)
    return moves
def make_board(d,i,j,promotion='q'):
    b=d['board'][:];p=b[i];x,y=xy(i);nx,ny=xy(j)
    if p.lower()=='p' and x!=nx and b[j]==' ' and j==d['ep']:b[square(nx,y)]=' '
    b[i]=' ';b[j]=p
    if p.lower()=='k' and abs(j-i)==2:
        if j>i:b[i+1],b[i+3]=b[i+3],' '
        else:b[i-1],b[i-4]=b[i-4],' '
    if p.lower()=='p' and ny in (0,7):b[j]=promotion.upper() if p.isupper() else promotion.lower()
    return b
def legal(d,i):
    p=d['board'][i]
    if p==' ':return []
    return [j for j in pseudo(d,i) if not checked(make_board(d,i,j),side(p))]
def position_key(d):
    return ''.join(d['board'])+'|'+d['side']+'|'+d['castle']+'|'+str(d['ep'])
def chess_init(r):
    ps=players(r);d=r['data'];conf=config(r);clock=choice(conf.get('chessClock'),(60,120,180),0) if type(conf.get('chessClock')) is int else 0
    d.update(board=list(INITIAL),white=ps[0]['id'],black=ps[1]['id'],side='w',castle='KQkq',ep=None,selected=None,legal=[],last=None,check=False,notice='White to move. Select a piece, then a highlighted square.',halfmove=0,positions={},captured=[],move_count=0,last_text='',promotion_pending=None,draw_offer=None,chess_history=[],map=choice(conf.get('map'),('classic','wood','marble','midnight'),'classic'),chess_clock_limit=clock,chess_clock={'w':float(clock),'b':float(clock)},chess_hints=conf.get('hints') is not False)
    d['positions'][position_key(d)]=1
def insufficient(b):
    pieces=[p for p in b if p not in ' Kk']
    if not pieces:return True
    if len(pieces)==1 and pieces[0].lower() in 'bn':return True
    if all(p.lower()=='b' for p in pieces):
        colors={(sum(xy(i)))%2 for i,p in enumerate(b) if p.lower()=='b'}
        return len(colors)==1
    return False
def chess_move(r,i,j,promotion='q'):
    d=r['data'];b=d['board'];p=b[i];taken=b[j];old_ep=d['ep'];x,y=xy(i);nx,ny=xy(j)
    if promotion not in ('q','r','b','n'):promotion='q'
    turn=d['white'] if d['side']=='w' else d['black']
    if d.get('draw_offer') and d['draw_offer']!=turn:d['draw_offer']=None
    d['promotion_pending']=None
    if p.lower()=='p' and j==old_ep and taken==' ' and nx!=x:taken='p' if p.isupper() else 'P'
    if taken!=' ':d['captured'].append(taken)
    d['board']=make_board(d,i,j,promotion)
    castle=d['castle']
    if p=='K':castle=castle.replace('K','').replace('Q','')
    if p=='k':castle=castle.replace('k','').replace('q','')
    for sq,flag in ((63,'K'),(56,'Q'),(7,'k'),(0,'q')):
        if i==sq or j==sq:castle=castle.replace(flag,'')
    d['castle']=castle
    d['ep']=(i+j)//2 if p.lower()=='p' and abs(j-i)==16 else None
    d['halfmove']=0 if p.lower()=='p' or taken!=' ' else d['halfmove']+1
    d['move_count']+=1
    sq=lambda a:'abcdefgh'[a%8]+str(8-a//8)
    piece_names={'p':'Pawn','n':'Knight','b':'Bishop','r':'Rook','q':'Queen','k':'King'}
    d['last_text']=piece_names[p.lower()]+' '+sq(i)+(' × ' if taken!=' ' else ' → ')+sq(j)
    if p.lower()=='p' and ny in (0,7):d['last_text']+=' = '+piece_names[promotion]
    if p.lower()=='k' and abs(j-i)==2:d['last_text']='Castled '+('king side' if j>i else 'queen side')
    d['chess_history']=(d.get('chess_history',[])+[{'ply':d['move_count'],'side':d['side'],'move':d['last_text']}])[-80:]
    side2=other(d['side'])
    d.update(side=side2,selected=None,legal=[],last=[i,j],check=checked(d['board'],side2),notice=('White' if side2=='w' else 'Black')+' to move.')
    current=d['white'] if side2=='w' else d['black'];prev=d['black'] if side2=='w' else d['white']
    # Do not award capture points: chess result alone determines scores.
    has=any(legal(d,k) for k,a in enumerate(d['board']) if side(a)==side2)
    if not has:
        if d['check']:finish(r,r['players'][prev]['name']+' wins by checkmate!',prev)
        else:finish(r,'Draw by stalemate.')
    elif insufficient(d['board']):finish(r,'Draw: insufficient mating material.')
    elif d['halfmove']>=100:finish(r,'Draw: fifty-move rule.')
    else:
        key=position_key(d);d['positions'][key]=d['positions'].get(key,0)+1
        if d['positions'][key]>=3:finish(r,'Draw by threefold repetition.')
        elif d['check']:d['notice']+=' Check!'
def chess_tap(r,p,x,y):
    d=r['data']
    if p['id']!=(d['white'] if d['side']=='w' else d['black']):return
    pending=d.get('promotion_pending')
    if pending:
        if 724<=x<=936 and 420<=y<=470:
            k=min(3,int((x-724)//53));chess_move(r,pending['from'],pending['to'],('q','r','b','n')[k])
        return
    col,row=int((x-BXS)//BS),int((y-BYS)//BS)
    if not inside(col,row):return
    j=square(col,row);i=d['selected']
    if i is not None and j in d['legal']:
        if d['board'][i].lower()=='p' and j//8 in (0,7):
            d['promotion_pending']={'player':p['id'],'from':i,'to':j,'choices':['q','r','b','n']};d['notice']='Choose queen, rook, bishop or knight to promote.';return
        chess_move(r,i,j)
    elif j==i:
        d['selected']=None;d['legal']=[];d['notice']=('White' if d['side']=='w' else 'Black')+' to move.'+(' Check!' if d['check'] else '')
    elif side(d['board'][j])==d['side']:
        d['selected']=j;d['legal']=legal(d,j)
        d['notice']='Choose a marked square.' if d['legal'] else 'No legal moves for this piece.'
    elif i is not None:
        d['notice']='Not a legal move. Choose a marked square.'
    else:
        d['notice']='Select one of your own pieces.'

# Air hockey. Single puck, collision impulses from controlled mallets.
HL,HR,HT,HB,GOAL=68,892,76,464,104
MR,PU=26,13
def hockey_serve(d,t,serve=1):
    d['puck'].update(x=480.,y=270.,vx=serve*(205. if d.get('power_puck') else 165.),vy=0.)
    d['serve_until']=t+1.1;d['serve_active']=True
def hockey_init(r):
    ps=players(r);d=r['data'];conf=config(r)
    limit=choice(conf.get('goalLimit'),(3,5,7),7) if type(conf.get('goalLimit')) is int else 7
    theme=choice(conf.get('map'),('classic','neon','ice','space'),'classic');difficulty=choice(conf.get('difficulty'),('easy','normal','hard'),'normal')
    radius={'easy':30,'normal':26,'hard':23}[difficulty];max_speed={'easy':650,'normal':780,'hard':900}[difficulty]
    d.update(order=[p['id'] for p in ps],puck=dict(x=480.,y=270.,vx=165.,vy=0.),serve_until=0,notice='First to '+str(limit)+' goals wins.',event_seq=0,event=None,map=theme,goal_limit=limit,mallet_radius=radius,puck_speed=max_speed,puck_drag={'classic':.18,'neon':.20,'ice':.12,'space':.06}[theme],powerups=conf.get('powerups') is True,match_point=False,power_puck=False)
    for i,p in enumerate(ps):p.update(x=220. if i==0 else 740.,y=270.,vx=0.,vy=0.)
def hockey_tick(r,dt,t):
    d=r['data'];ps=players(r);b=d['puck'];mr=d.get('mallet_radius',MR);limit=d.get('goal_limit',7)
    if d.get('serve_active') and t>=d['serve_until']:
        d['notice']='MATCH POINT! Power puck!' if d.get('power_puck') else 'MATCH POINT!' if d.get('match_point') else 'First to '+str(limit)+' goals wins.';d['serve_active']=False
    # Mallets stay on their half. Their velocity feeds puck impulse.
    if dt<=0:return
    steps=max(1,math.ceil(dt*180));h=dt/steps
    for _ in range(steps):
        for i,p in enumerate(ps):
            oldx,oldy=p['x'],p['y']
            blend=1-math.exp(-h*20)
            vx=p.get('vx',0)+(p.get('dx',0)*345-p.get('vx',0))*blend
            vy=p.get('vy',0)+(p.get('dy',0)*345-p.get('vy',0))*blend
            p['x']=clamp(oldx+vx*h,HL+mr if i==0 else 480+mr,480-mr if i==0 else HR-mr)
            p['y']=clamp(oldy+vy*h,HT+mr,HB-mr)
            p['vx']=(p['x']-oldx)/h if h else 0;p['vy']=(p['y']-oldy)/h if h else 0
        if t<d['serve_until']:continue
        b['x']+=b['vx']*h;b['y']+=b['vy']*h
        if b['y']<HT+PU or b['y']>HB-PU:
            b['y']=clamp(b['y'],HT+PU,HB-PU);b['vy']*=-.98
            if math.hypot(b['vx'],b['vy'])>260 and (not d.get('event') or t-d['event']['time']>.35):effect(d,'wall',t,x=b['x'],y=b['y'])
        if b['x']<HL+PU or b['x']>HR-PU:
            if abs(b['y']-270)<GOAL-PU:
                i=1 if b['x']<HL+PU else 0;ps[i]['score']+=1
                d['notice']=ps[i]['name']+' scored!'
                effect(d,'goal',t,x=b['x'],y=b['y'],name=ps[i]['name'],color=ps[i].get('color','#c0f5ff'))
                if ps[i]['score']>=limit:finish(r,ps[i]['name']+' wins Air Hockey!');return
                d['match_point']=any(p['score']>=limit-1 for p in ps);d['power_puck']=d.get('powerups',False) and d['match_point']
                hockey_serve(d,t,1 if i==1 else -1);return
            b['x']=clamp(b['x'],HL+PU,HR-PU);b['vx']*=-.98
            if math.hypot(b['vx'],b['vy'])>260 and (not d.get('event') or t-d['event']['time']>.35):effect(d,'wall',t,x=b['x'],y=b['y'])
        for p in ps:
            dx,dy=b['x']-p['x'],b['y']-p['y'];dist=math.hypot(dx,dy)
            if dist>=mr+PU:continue
            if dist<1e-7:dx,dy,dist=1.,0.,1.
            nx,ny=dx/dist,dy/dist
            b['x']=p['x']+nx*(mr+PU+.1);b['y']=p['y']+ny*(mr+PU+.1)
            dot=(b['vx']-p['vx'])*nx+(b['vy']-p['vy'])*ny
            if dot<0:b['vx']-=1.94*dot*nx;b['vy']-=1.94*dot*ny
        speed=math.hypot(b['vx'],b['vy'])
        cap=d.get('puck_speed',780)*(1.12 if d.get('power_puck') else 1.)
        if speed>cap:b['vx']*=cap/speed;b['vy']*=cap/speed
        elif speed>1:drag=math.exp(-d.get('puck_drag',.18)*h);b['vx']*=drag;b['vy']*=drag
        else:b['vx']=90 if b['x']<480 else -90

def start(r):
    if r['mode']=='pool':pool_init(r)
    elif r['mode']=='chess':chess_init(r)
    elif r['mode']=='hockey':hockey_init(r)

def tick(r,dt,t):
    if r['mode']=='pool':pool_tick(r,dt,t)
    elif r['mode']=='hockey':hockey_tick(r,dt,t)
    elif r['mode']=='chess' and r.get('phase')=='playing':
        d=r['data'];seconds=d.get('chess_clock_limit',0)
        if seconds:
            side_now=d['side'];d['chess_clock'][side_now]=max(0.,d['chess_clock'][side_now]-max(0.,dt))
            if d['chess_clock'][side_now]<=0:
                winner=d['black'] if side_now=='w' else d['white'];d['notice']=r['players'][winner]['name']+' wins on time!';finish(r,d['notice'],winner);return
    if not r.get('afk_skip') or r['phase']!='playing' or r['mode'] not in ('pool','chess'):return
    d=r['data'];chess=r['mode']=='chess'
    turn=d.get('white' if d.get('side')=='w' else 'black') if chess else d.get('turn')
    if d.get('afk_turn')!=turn or (not chess and d.get('moving')):
        d.update(afk_turn=turn,afk_elapsed=0.);return
    d['afk_elapsed']=d.get('afk_elapsed',0)+dt
    if d['afk_elapsed']<20:return
    d['afk_elapsed']=0.
    if chess:
        pending=d.get('promotion_pending')
        if pending:chess_move(r,pending['from'],pending['to'],'q');d['notice']='AFK auto-promotion. '+d['notice'];return
        for i,piece in enumerate(d['board']):
            if side(piece)==d['side']:
                choices=legal(d,i)
                if choices:chess_move(r,i,choices[0]);d['notice']='AFK auto-move. '+d['notice'];return
    else:
        others=[x for x in d['order'] if x!=turn and x in r['players']]
        if others:d['turn']=others[0];d['ball_in_hand']=False;d['pool_spin']=0;d['pool_shot_remaining']=float(d.get('pool_shot_limit',0));d['notice']='AFK: turn passed to opponent.'

def action(r,p,a,t):
    if r.get('phase')!='playing' or p['id'] not in r['players']:return
    d=r['data'];chess=r['mode']=='chess';turn=d.get('white' if d.get('side')=='w' else 'black') if chess else d.get('turn')
    if chess:
        kind=a.get('kind')
        if kind=='resign':
            other_id=d['black'] if p['id']==d['white'] else d['white']
            if other_id in r['players']:finish(r,r['players'][other_id]['name']+' wins by resignation!',other_id)
            return
        if kind=='offer_draw':
            if not d.get('draw_offer'):d['draw_offer']=p['id'];d['notice']=p['name']+' offers a draw.'
            return
        if kind in ('accept_draw','decline_draw'):
            if d.get('draw_offer') and d['draw_offer']!=p['id']:
                d['draw_offer']=None
                if kind=='accept_draw':finish(r,'Draw by agreement.')
                else:d['notice']='Draw declined. '+('White' if d['side']=='w' else 'Black')+' to move.'
            return
        if kind=='promote':
            pending=d.get('promotion_pending');piece=a.get('piece')
            if pending and pending['player']==p['id']==turn and piece in ('q','r','b','n'):
                chess_move(r,pending['from'],pending['to'],piece);d['afk_elapsed']=0.
            return
    if r['mode']=='pool' and a.get('kind')=='spin':
        spin=a.get('spin')
        if p['id']==turn and not d['moving'] and not d.get('ball_in_hand') and type(spin) is int and spin in (-1,0,1):
            d['pool_spin']=spin;d['notice']='Side spin: '+('left' if spin<0 else 'right' if spin>0 else 'center')+'. Aim your shot.'
        return
    x,y=tap(a)
    if x is None:return
    if p['id']==turn:d['afk_elapsed']=0.
    if r['mode']=='pool':
        # Visible on-board spin selectors are outside the table. Shared TV cursor uses same coordinates.
        if 105<=x<330 and 469<=y<=500:
            if d['turn']==p['id'] and not d['moving'] and not d.get('ball_in_hand'):
                d['pool_spin']=(-1,0,1)[min(2,int((x-105)//75))]
                d['notice']='Side spin: '+('left' if d['pool_spin']<0 else 'right' if d['pool_spin']>0 else 'center')+'. Aim your shot.'
            return
        pool_shot(r,p,x,y)
    elif chess:chess_tap(r,p,x,y)

def public(r,p,d):
    """Return compact time-relative state; never trust client-side animation for scoring."""
    now=time.monotonic()
    # The move/repetition ledger is server-only; renderers need just current board.
    d.pop('positions',None)
    if 'pool_shot_remaining' in d:d['pool_shot_remaining']=round(d['pool_shot_remaining'],1)
    if 'chess_clock' in d:d['chess_clock']={k:round(v,1) for k,v in d['chess_clock'].items()}
    if isinstance(d.get('event'),dict):
        d['event']['age']=max(0.,round(now-d['event'].pop('time',now),2))
        if d['event']['age']>2:d['event']=None
    if 'serve_until' in d:d['serve_remaining']=max(0.,round(d.pop('serve_until')-now,2))
    if r.get('afk_skip') and r['mode'] in ('pool','chess'):d['afk_remaining']=max(0,round(20-d.pop('afk_elapsed',0),1));d.pop('afk_turn',None)
    return d
