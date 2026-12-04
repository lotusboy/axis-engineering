"""D10: list_locked() must list only claims strictly older than the threshold."""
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
q.put("work")
q.pop()
clock[0] += 1_000_000_000
listed = list(q.list_locked(threshold_seconds=1))
if listed:
    fail(f"list_locked(1) listed a claim whose age is exactly 1 s ({len(listed)} row)")
print("OK")
