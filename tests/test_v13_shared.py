from partygrid import engine as g
from partygrid import room_features as rf

def test_v13_strict_modes_and_types():
    r={};rf.settings(r,{'game':'ludo','settings':{'captureBonus':True,'autoSingle':1,'turnTime':15,'animationSpeed':'fast','chessClock':60,'map':'mithai'}})
    cfg=r['game_config']['ludo'];assert cfg['captureBonus'] is True and cfg['animationSpeed']=='fast' and cfg['turnTime']==15 and cfg['map']=='mithai'
    assert 'autoSingle' not in cfg and 'chessClock' not in cfg
    rf.settings(r,{'game':'pool','settings':{'turnTime':0,'hints':False}});assert r['game_config']['pool']=={'turnTime':0,'hints':False}
    rf.settings(r,{'game':'trivia','settings':{'questions':12,'answer_seconds':9,'category':'science','lifeline':True}})
    assert r['game_config']['trivia']=={'questions':12,'answer_seconds':9,'category':'science','lifeline':True}
    rf.settings(r,{'game':'trivia','settings':{'questions':True,'answer_seconds':500,'category':'nonsense','lifeline':5}})
    assert r['game_config']['trivia']['questions']==12 and r['game_config']['trivia']['answer_seconds']==9
    rf.settings(r,{'game':'color','settings':{'map':'not-a-map'}});assert 'map' not in r['game_config']['color']

def test_host_only_v13_options():
    g.rooms.clear();g.ADMISSION.reset()
    try:
        host=g.api({'op':'create','name':'Host'});guest=g.api({'op':'join','code':host['code'],'name':'Guest'})
        g.api({**host,'op':'room_settings','game':'race','settings':{'map':'snow','laps':1,'steeringAssist':True}})
        assert g.rooms[host['code']]['game_config']['race']['steeringAssist'] is True
        try:g.api({**guest,'op':'room_settings','game':'race','settings':{'map':'night'}})
        except ValueError:pass
        else:raise AssertionError('guest changed host options')
    finally:g.rooms.clear();g.ADMISSION.reset()

def test_v13_maps_and_options_max_players():
    """No transport or hardware claim: exercise every offered map in-process."""
    import json
    visited=0
    for mode,meta in g.MODES.items():
        maps=rf.V13_MAPS.get(mode,['classic'])
        for map_name in maps:
            data={'map':map_name}
            if mode in rf.V13_OPTIONS:
                for key,allowed in rf.V13_OPTIONS[mode].items():
                    data[key]=True if allowed=='bool' else allowed[-1]
            r=dict(code='TEST',host='x',phase='lobby',players={},mode=mode,data={},until=0,message='',game_config={mode:data},layout='shared',format='casual',round_count=3)
            for i in range(meta[3]):
                p=g.player('P'+str(i),g.COLORS[i]);r['players'][p['id']]=p
            tv=g.player('TV','#fff',display=True);r['display']=tv
            g.start(r,mode)
            for step in range(4):g.tick(r,.033,g.now()+.033*step)
            for viewer in (tv,next(iter(r['players'].values()))):json.dumps(g.snapshot(r,viewer),allow_nan=False)
            visited+=1
    assert visited>=100,visited
