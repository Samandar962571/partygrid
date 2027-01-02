"""Room-level features, isolated from game physics."""
import math,random,time,secrets
BOT_MODES={'tag','color','kitchen','gravity','party','race','turbo','soccer','clash','gems','trails','golf','hockey','freeze','delivery','musical','volley','prop','memory','stack','bump','cards','bingo','ludo'}
V13_OPTIONS={'cards': {'stackDraw': 'bool', 'sortHand': 'bool'}, 'bingo': {'turnTime': [8, 13, 20, 30]}, 'ludo': {'captureBonus': 'bool', 'autoSingle': 'bool', 'turnTime': [8, 15, 20, 30], 'animationSpeed': ['normal', 'fast', 'off']}, 'pool': {'turnTime': [0, 8, 15, 20, 30], 'hints': 'bool'}, 'chess': {'chessClock': [0, 60, 120, 180], 'hints': 'bool'}, 'race': {'steeringAssist': 'bool'}, 'turbo': {'bankSpark': 'bool', 'turboTarget': [0, 15, 25, 40]}, 'soccer': {'ballSpeed': ['slow', 'normal', 'fast']}, 'volley': {'gravity': ['low', 'normal', 'high'], 'ballSize': ['small', 'normal', 'large']}, 'trivia': {'questions': [5, 8, 12], 'answer_seconds': [0, 7, 9, 12, 15], 'category': ['general', 'science', 'cricket', 'cinema'], 'lifeline': 'bool', 'catchup': 'bool'}, 'memory': {'grid': [4, 6], 'turn_seconds': [6, 9, 12], 'theme': ['animals', 'space', 'food']}, 'relay': {'turn_seconds': [15, 22, 30], 'one_line': 'bool'}, 'musical': {'tempo': [92, 112, 132], 'theme': ['disco', 'festival']}, 'delivery': {'traffic': ['low', 'normal', 'high']}, 'mines': {'theme': ['field', 'snow', 'moon'], 'lives': [0, 3, 5]}, 'pulse': {'tempo': ['slow', 'normal', 'fast'], 'lanes': [1, 4]}, 'mystery': {'turnTime': [8, 15, 20, 30]}, 'prop': {'hide_seconds': [0, 4, 6, 8], 'scans': [0, 10, 16, 24], 'decoys': 'bool'}, 'clash': {'ringSpeed': ['slow', 'normal', 'fast']}, 'trails': {'trailSpeed': ['slow', 'normal', 'fast']}, 'gems': {'bankGems': 'bool'}, 'stack': {'targetHeight': [0, 260, 323, 342], 'piecePreview': 'bool'}}
V13_MAPS={'tag': ['classic', 'moon', 'garden', 'neon', 'ice', 'cloud', 'candy', 'random', 'rotation'], 'golf': ['classic', 'zigzag', 'garden', 'crossing', 'beach', 'castle', 'space', 'neon', 'tour', 'random'], 'color': ['classic', 'islands', 'checker', 'factory', 'garden', 'portal', 'random'], 'kitchen': ['classic', 'market', 'island', 'truck', 'ship', 'split', 'random'], 'gravity': ['classic', 'tunnel', 'switchback', 'lab', 'cave', 'space', 'random'], 'party': ['classic', 'sky', 'lava', 'candy'], 'mystery': ['classic', 'manor', 'train', 'station'], 'clash': ['classic', 'rapid', 'wide', 'ice', 'rotating', 'posts', 'random'], 'trails': ['classic', 'pillars', 'cross', 'warp', 'city', 'random'], 'gems': ['rotation', 'classic', 'mirrored', 'inverted', 'reverse', 'ruins', 'ice', 'jungle', 'bank', 'random'], 'stack': ['classic', 'breeze', 'frost', 'sunset', 'city', 'moon', 'random'], 'bump': ['nebula', 'candy', 'orbit', 'belt', 'moon', 'random'], 'race': ['classic', 'night', 'coast', 'city', 'desert', 'snow', 'neon', 'random'], 'turbo': ['classic', 'cross', 'open', 'stadium', 'ice', 'construction', 'random'], 'soccer': ['classic', 'street', 'wide', 'ice', 'random'], 'volley': ['beach', 'garden', 'space', 'rooftop', 'snow', 'random'], 'cards': ['classic', 'neon', 'felt'], 'bingo': ['classic', 'carnival', 'night'], 'ludo': ['classic', 'night', 'mithai'], 'prop': ['classic', 'toy_room', 'kitchen', 'garage', 'garden', 'candy'], 'freeze': ['rink', 'glacier', 'frost', 'crystal'], 'delivery': ['downtown', 'village', 'harbour'], 'pool': ['classic', 'emerald', 'sapphire', 'ruby'], 'chess': ['classic', 'wood', 'marble', 'midnight'], 'hockey': ['classic', 'neon', 'ice', 'space']}

def init(r):
    r.setdefault('game_config',{})
    r.setdefault('chat',[])
    r.setdefault('votes',{})
    r.setdefault('password','')
    r.setdefault('ready_required',False)
    r.setdefault('team_shuffle',False)
    r.setdefault('bot_level','normal')
    r.setdefault('locked',False)
    r.setdefault('muted',[])
    r.setdefault('cheers',[])
    r.setdefault('afk_skip',False)
    r.setdefault('content_packs',{})
def settings(r,a):
    from .registry import REGISTRY
    mode=a.get('game')
    raw=a.get('settings',{})
    if mode is not None and (not isinstance(mode,str) or mode not in REGISTRY.modes):
        raise ValueError('Unknown game')
    if not isinstance(raw,dict) or (raw and mode is None):
        raise ValueError('Invalid game settings')
    conf={}
    if mode is not None:
        maps=V13_MAPS.get(mode,['classic'])
        schema={'map':maps,'powerups':'bool','laps':[1,2,3,5] if mode=='race' else [2,3,5],
                'goalLimit':[3,5,7,11] if mode=='volley' else [3,5,7],
                'duration':[0,30,50,60,75,90,120]}
        if mode in ('trivia','relay','draw','mystery'):schema['pack']=['general','tech','desi','anime','custom']
        if mode in ('trivia','mines','pulse','hockey','kitchen'):schema['difficulty']=['easy','normal','hard']
        if mode=='cards':schema['rounds']=[1,2,3,5]
        if mode=='bingo':schema['pattern']=['lines','one-line','two-lines','corners','full-house']
        if mode=='ludo':schema['quick']='bool'
        schema.update(V13_OPTIONS.get(mode,{}))
        for key,value in raw.items():
            if key not in schema:raise ValueError('Unknown setting: '+str(key)[:40])
            options=schema[key]
            valid=type(value) is bool if options=='bool' else any(type(value) is type(v) and value==v for v in options)
            if not valid:raise ValueError('Invalid setting: '+key)
            conf[key]=value
        if conf.get('pack')=='custom' and mode not in r.get('content_packs',{}):
            raise ValueError('Upload a custom pack first')
    flags={}
    for key in ('ready_required','team_shuffle','afk_skip'):
        if key in a:
            if type(a[key]) is not bool:raise ValueError('Invalid setting: '+key)
            flags[key]=a[key]
    if 'bot_level' in a:
        if a['bot_level'] not in ('easy','normal','hard'):raise ValueError('Invalid bot difficulty')
        flags['bot_level']=a['bot_level']
    init(r)
    if mode is not None:r['game_config'].setdefault(mode,{}).update(conf)
    r.update(flags)
def add_chat(r,p,a,t):
    init(r)
    if p['id'] in r['muted']:raise ValueError('Host muted your chat')
    if t-p.get('last_chat',-100)<.75:return
    p['last_chat']=t
    msg=str(a.get('text','')).strip()[:150]
    if msg:r['chat']=(r['chat']+[{'id':secrets.token_hex(4),'name':p['name'],'text':msg}])[-20:]
def bot_tick(r,p,t,action):
    if not p.get('alive',True) or p.get('finished'):return
    if t<p.get('bot_next',0):return
    p['bot_next']=t+random.uniform(.13,.24)*({'easy':1.8,'hard':.6}.get(r.get('bot_level'),1))
    p['last_input']=t
    d=r['data'];m=r['mode'];others=[q for q in r['players'].values() if q is not p and q.get('alive',True)]
    target={'x':random.uniform(60,900),'y':random.uniform(55,485)}
    def nearest(a):return min(a,key=lambda q:math.hypot(q['x']-p['x'],q['y']-p['y'])) if a else target
    if m=='tag':
        if d.get('holder')==p['id']:target=nearest(others)
        else:
            h=next((q for q in others if q['id']==d.get('holder')),None)
            if h:target={'x':p['x']+(p['x']-h['x']),'y':p['y']-110}
        if random.random()<.38:action(r,p,{'kind':'jump'})
        if random.random()<.12:action(r,p,{'kind':'dash'})
    elif m=='party':
        if d.get('stage')==0:
            target={'x':950,'y':p['y']-100}
            if random.random()<.55:action(r,p,{'kind':'jump'})
        elif d.get('stage')==2:
            if t>d.get('show_until',t):action(r,p,{'button':random.randrange(4)})
            return
    elif m=='kitchen':
        target={'x':480,'y':270} if p.get('carry') else next((f for f in d.get('items',[]) if f['kind']==d['recipe'][d['progress']]),target)
        if p.get('carry') and p['carry']!=d['recipe'][d['progress']]:action(r,p,{})
    elif m=='gravity':
        target={'x':950,'y':p['y']}
        if random.random()<.15:action(r,p,{})
    elif m=='golf':
        h=d.get('hole',target);action(r,p,{'x':h['x']+random.randint(-40,40),'y':h['y']+random.randint(-40,40)});return
    elif m=='soccer':target=d.get('ball',target)
    elif m=='hockey':target=d.get('puck',target)
    elif m=='gems':target=d.get('bank_zone') if d.get('bank_mode') and p.get('gem_wallet',0)>=3 and isinstance(d.get('bank_zone'),dict) else nearest(d.get('gems',[]))
    elif m=='race':
        gates=d.get('gates',[]);target=gates[int(p.get('gate',0))%len(gates)] if gates else target
    elif m=='volley':target=d.get('ball',target)
    elif m=='delivery':target=nearest(d.get('parcels',[]) or d.get('destinations',[]))
    elif m in ('freeze','clash','turbo'):target=nearest(others)
    else:
        if t<p.get('bot_target_until',0):target=p.get('bot_target',target)
        else:p['bot_target']=target;p['bot_target_until']=t+random.uniform(.6,1.6)
    dx,dy=target['x']-p['x'],target['y']-p['y'];n=max(1,math.hypot(dx,dy));p['dx']=dx/n;p['dy']=dy/n
    if m not in ('tag','party','gravity','kitchen','golf') and random.random()<.15:action(r,p,{'kind':'action'})

def cheer(r,p,a,t):
    init(r)
    if p['id'] in r['muted']:raise ValueError('Host muted your reactions')
    if t-p.get('last_cheer',-100)<1.5:return
    value=a.get('reaction')
    if value not in ('👏','🎉','😂','🔥','GG!','💚'):raise ValueError('Choose a reaction')
    p['last_cheer']=t
    r['cheers']=(r['cheers']+[{'id':secrets.token_hex(4),'name':p['name'],'reaction':value}])[-6:]
