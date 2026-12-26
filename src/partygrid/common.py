import math,time
W,H=960,540
def now():return time.monotonic()
def clamp(x,a,b):return min(b,max(a,x))
def dist(a,b):return math.hypot(a['x']-b['x'],a['y']-b['y'])
def point(x,y,**kw):return dict(x=x,y=y,**kw)
def gameplayers(r):return list(r['players'].values())
def end(r,msg='Round finished!'):r.update(phase='results',message=msg,until=0)
