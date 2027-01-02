"""Server-only clock, state lock and optional durable checkpoints."""
import logging,os,socket,ipaddress,threading,time,functools,json
from . import engine as g
from .storage import CheckpointStore
lock=threading.RLock()
@functools.lru_cache(maxsize=1)
def lan_ips():
    try:
        ips=[ip for ip in socket.gethostbyname_ex(socket.gethostname())[2] if ipaddress.IPv4Address(ip).is_private and not ipaddress.IPv4Address(ip).is_loopback and not ip.startswith('169.254.')]
        return sorted(set(ips),key=lambda ip:(not ip.startswith('192.168.'),ip))
    except OSError:return []
# The real remote endpoint is the default. Never trust caller-supplied
# X-Forwarded-For from a direct LAN or Internet client. For a custom reverse
# proxy, set PARTYGRID_TRUSTED_PROXY_CIDRS to the proxy CIDRs you control,
# and configure that proxy to append/overwrite its forwarding chain.
def _address(value):
    try:
        ip=ipaddress.ip_address(value)
        return ip.ipv4_mapped if isinstance(ip,ipaddress.IPv6Address) and ip.ipv4_mapped else ip
    except (ValueError,TypeError):return None

@functools.lru_cache(maxsize=8)
def _trusted_networks(spec):
    networks=[]
    for part in spec.split(',')[:32]:
        try:networks.append(ipaddress.ip_network(part.strip(),strict=False))
        except ValueError:pass
    return tuple(networks)

def client_source(peer,headers=None,proxy=False):
    actual=_address(peer)
    if actual is None:return 'ip:unknown'
    def contains(ip,networks):return any(ip.version==n.version and ip in n for n in networks)
    if proxy and headers is not None:
        trusted=_trusted_networks(os.getenv('PARTYGRID_TRUSTED_PROXY_CIDRS',''))
        if contains(actual,trusted):
            forwarded=headers.get('X-Forwarded-For','')
            # Walk from the authenticated proxy edge to the first untrusted
            # hop; ignore untrusted entries a caller may have prepended.
            if len(forwarded)<=1024:
                chain=[_address(part.strip()) for part in forwarded.split(',')[-16:]]
                if chain and all(ip is not None for ip in chain):
                    for ip in reversed(chain):
                        if not contains(ip,trusted):return 'ip:'+str(ip)
        # Render public ingress uses Cloudflare, which rejects a public
        # caller's forged CF-Connecting-IP. Only trust that single address
        # when explicitly running on Render and the actual peer is internal.
        # See https://render.com/articles/host-pocketbase-on-render.
        # Do not trust arbitrary leftmost X-Forwarded-For entries.
        if os.getenv('RENDER','').lower()=='true' and contains(actual,_trusted_networks('10.0.0.0/8,172.16.0.0/12,192.168.0.0/16,fc00::/7')):
            ip=_address(headers.get('CF-Connecting-IP',''))
            if ip is not None:return 'ip:'+str(ip)
    return 'ip:'+str(actual)

def _warn(stage,exc):
    # Exception text can contain data supplied by clients.
    logging.getLogger('partygrid').warning('%s',json.dumps({'event':'runtime_recovery','stage':stage,'exception':type(exc).__name__}))

def loop(stop_event=None):
    store=None;path=os.environ.get('PARTYGRID_DB_PATH')
    if path:
        try:
            store=CheckpointStore(path)
            with lock:g.rooms.update(store.load())
        except Exception as exc:_warn('checkpoint_load',exc);store=None
    last=g.now();save_at=last+8
    while stop_event is None or not stop_event.is_set():
        t=g.now();checkpoint=None
        with lock:
            try:g.advance(t-last,t)
            except Exception as exc:_warn('advance',exc)
            if store and t>=save_at:
                save_at=t+8
                try:checkpoint=store.project(g.rooms)
                except Exception as exc:_warn('checkpoint_project',exc)
        if checkpoint is not None:
            try:store.save(checkpoint)
            except Exception as exc:_warn('checkpoint_save',exc)
        last=t
        if stop_event is None:time.sleep(.0333)
        else:stop_event.wait(.0333)
    if store:
        try:
            with lock:checkpoint=store.project(g.rooms)
            store.save(checkpoint)
        except Exception as exc:_warn('checkpoint_shutdown',exc)
