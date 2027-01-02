"""Bounded room admission guard with transport-supplied, not client-supplied identity.

All clocks are monotonic. Instances are mutated under the authoritative engine
lock (or serially inside its browser worker). No identifier is emitted to logs.
"""
from collections import OrderedDict, deque

MAX_KEYS = 4096
CREATE_WINDOW = 60
CREATE_BURST = 6
ACTIVE_ROOMS_PER_SOURCE = 8
FAIL_WINDOW = 45
FAIL_PER_SOURCE = 6
FAIL_PER_ROOM = 15
LOBBY_IDLE_SECONDS = 90


class Limited(ValueError):
    """Distinguish intentional throttling from an ordinary invalid request."""


class _Window:
    def __init__(self, seconds, limit, max_keys=MAX_KEYS):
        self.seconds, self.limit, self.max_keys = seconds, limit, max_keys
        self.entries = OrderedDict()

    def _key(self, key, t):
        q = self.entries.pop(key, deque(maxlen=self.limit))
        while q and t - q[0] >= self.seconds:
            q.popleft()
        return q

    def blocked(self, key, t):
        q = self._key(key, t)
        if q:
            self.entries[key] = q
        return len(q) >= self.limit

    def record(self, key, t):
        q = self._key(key, t)
        q.append(t)
        self.entries[key] = q
        while len(self.entries) > self.max_keys:
            self.entries.popitem(last=False)


class AdmissionGuard:
    def __init__(self):
        self.reset()

    def reset(self):
        self.creates = _Window(CREATE_WINDOW, CREATE_BURST)
        self.source_failures = _Window(FAIL_WINDOW, FAIL_PER_SOURCE)
        # One bucket per real room only; unknown guessed codes never allocate
        # arbitrary room buckets.
        self.room_failures = _Window(FAIL_WINDOW, FAIL_PER_ROOM, 400)
        self.rejected = 0

    def _reject(self, reason):
        self.rejected += 1
        raise Limited(reason)

    def create(self, source, rooms, t):
        if not source:
            return
        if sum(r.get('_admission_source') == source for r in rooms.values()) >= ACTIVE_ROOMS_PER_SOURCE:
            self._reject('Too many active rooms from this connection. Leave an unused room first.')
        if self.creates.blocked(source, t):
            self._reject('Too many room creations. Please wait about a minute.')
        self.creates.record(source, t)

    def join(self, source, room_exists, code, t):
        if not source:
            return
        if self.source_failures.blocked(source, t):
            self._reject('Too many unsuccessful joins. Please wait 45 seconds.')
        if room_exists and self.room_failures.blocked(code, t):
            self._reject('Too many unsuccessful guesses for this room. Please wait 45 seconds.')

    def failed_join(self, source, room_exists, code, t):
        if not source:
            return
        self.source_failures.record(source, t)
        if room_exists:
            self.room_failures.record(code, t)

class TrafficBudget:
    """Bounded, thread-safe token buckets for HTTP fallback traffic."""
    def __init__(self, max_keys=8192):
        import threading
        self.lock=threading.Lock()
        self.buckets=OrderedDict()
        self.max_keys=max_keys

    def allow(self, source, token='', kind='action', now=None):
        import hashlib,time
        t=time.monotonic() if now is None else now
        # Do not retain bearer tokens in the limiter.
        digest=hashlib.sha256(token.encode()).digest()[:16] if isinstance(token,str) and len(token)<=128 and token else None
        limits=[(('source',source),1000.,3000.)]
        if digest:
            rate,burst=(60.,600.) if kind=='state' else (90.,120.)
            limits.append(((kind,digest),rate,burst))
        with self.lock:
            updates=[]
            for key,rate,burst in limits:
                balance,last=self.buckets.get(key,(burst,t))
                balance=min(burst,balance+max(0,t-last)*rate)
                if balance<1:return False
                updates.append((key,balance-1,t))
            for key,balance,stamp in updates:
                self.buckets.pop(key,None);self.buckets[key]=(balance,stamp)
            while len(self.buckets)>self.max_keys:self.buckets.popitem(last=False)
        return True
