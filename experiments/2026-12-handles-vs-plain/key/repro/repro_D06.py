"""D06: the fallback pop must claim the same message that peek() shows (message_id order)."""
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
for message_id in ("b-later-id", "a-earlier-id"):
    q.conn.execute(
        'INSERT INTO "Queue" (data, message_id, status, in_time) VALUES (?, ?, 0, 1)',
        (message_id, message_id),
    )
q.pop = q._pop_transaction
peeked = q.peek()
popped = q.pop()
if popped.message_id != peeked.message_id:
    fail(f"peek() showed {peeked.message_id!r} but _pop_transaction claimed {popped.message_id!r}")
print("OK")
