"""Server-only clock, state lock and optional durable checkpoints."""
import logging,os,socket,ipaddress,threading,time,functools
from . import engine as g
from .storage import CheckpointStore
lock=threading.RLock()
@functools.lru_cache(maxsize=1)
def lan_ips():
    try:
        ips=[ip for ip in socket.gethostbyname_ex(socket.gethostname())[2] if ipaddress.IPv4Address(ip).is_private and not ipaddress.IPv4Address(ip).is_loopback and not ip.startswith('169.254.')]
        return sorted(set(ips),key=lambda ip:(not ip.startswith('192.168.'),ip))
    except OSError:return []
def loop():
    store=None;path=os.environ.get('PARTYGRID_DB_PATH')
    if path:
        try:
            store=CheckpointStore(path)
            with lock:g.rooms.update(store.load())
        except Exception:logging.exception('Room checkpoints unavailable');store=None
    last=g.now();save_at=last+8
    while True:
        t=g.now();checkpoint=None
        with lock:
            g.advance(t-last,t)
            if store and t>=save_at:checkpoint=store.project(g.rooms);save_at=t+8
        if checkpoint is not None:
            try:store.save(checkpoint)
            except Exception:logging.exception('Room checkpoint save failed')
        last=t;time.sleep(.0333)
