"""D12: retry_expired() must return the number of claims it changed."""
import os
import sys
import tempfile

TREE = sys.argv[1]
sys.path.insert(0, os.path.join(TREE, "src"))

import litequeue  # noqa: E402
from litequeue import LiteQueue  # noqa: E402
from litequeue import MessageStatus  # noqa: E402


def fail(message):
    print("FAIL:", message)
    sys.exit(1)


tmp = tempfile.TemporaryDirectory()
DB = os.path.join(tmp.name, "queue.sqlite3")
clock = [1_000_000_000]
litequeue.time_ns = lambda: clock[0]
q = LiteQueue(filename=DB)
for index in range(3):
    q.put(f"work-{index}")
    q.pop()
clock[0] += 31_000_000_000
count = q.retry_expired(threshold_seconds=30)
if type(count) is not int or count != 3:
    fail(f"retry_expired returned {count!r} ({type(count).__name__}), expected 3")
print("OK")
