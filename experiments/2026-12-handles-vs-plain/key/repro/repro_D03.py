"""D03: prune(include_failed=False) must delete only DONE rows."""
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
q.put("in flight")
q.pop()
q.put("waiting")
q.prune(include_failed=False)
ready, locked = q.ready_count(), q.locked_count()
if (ready, locked) != (1, 1):
    fail(f"after prune(include_failed=False): ready={ready} locked={locked}, expected 1 and 1")
print("OK")
