import re, hashlib, time
from collections import defaultdict, deque
from threading import Lock
from fastapi import Header, HTTPException


def owner(authorization: str = Header(default="")):
    if not re.fullmatch("Bearer [0-9a-f]{64}", authorization):
        raise HTTPException(401, "Workspace token required.")
    return hashlib.sha256(authorization.encode()).hexdigest()


buckets = defaultdict(deque)
mutex = Lock()


def allowed(ip, route):
    now = time.monotonic()
    heavy = route in ("/compare", "/documents/upload", "/query")
    with mutex:
        if len(buckets) > 2000:
            for k in list(buckets):
                if not buckets[k] or buckets[k][-1] < now - 60:
                    del buckets[k]
        queue = buckets[ip, heavy]
        while queue and queue[0] < now - 60:
            queue.popleft()
        if len(queue) >= (12 if heavy else 120):
            return False
        queue.append(now)
        return True
