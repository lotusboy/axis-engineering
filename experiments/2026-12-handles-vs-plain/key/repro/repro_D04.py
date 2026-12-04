"""D04: a transaction interrupted by a BaseException must roll back, not stay open."""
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
q = LiteQueue(filename=DB)
try:
    with q.transaction(mode="IMMEDIATE"):
        q.put("interrupted")
        raise KeyboardInterrupt
except KeyboardInterrupt:
    pass
q.put("after the interrupt")
q.close()
reopened = LiteQueue(filename=DB)
rows = [row["data"] for row in reopened.conn.execute('SELECT data FROM "Queue"')]
if rows != ["after the interrupt"]:
    fail(f"stored rows after reopen: {rows}; the put after the interrupt was lost")
print("OK")
