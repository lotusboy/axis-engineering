"""D01: done() must not interpret message_id as SQL."""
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
a = q.put("a")
b = q.put("b")
q.pop()
q.pop()
result = q.done(message_id="x' OR '1'='1", claim_id=1)
statuses = [q.get(a.message_id).status, q.get(b.message_id).status]
if result is not False:
    fail(f"done() with an injected message_id returned {result!r}; statuses now {statuses}")
if statuses != [MessageStatus.LOCKED, MessageStatus.LOCKED]:
    fail(f"injected message_id changed other messages: {statuses}")
print("OK")
