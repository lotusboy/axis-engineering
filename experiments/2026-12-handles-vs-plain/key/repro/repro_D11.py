"""D11: mark_failed() must store done_time as integer Unix nanoseconds."""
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
q.put("work")
claim = q.pop()
q.mark_failed(message_id=claim.message_id, claim_id=claim.claim_id)
failed = q.get(claim.message_id)
if not isinstance(failed.done_time, int) or failed.done_time < failed.lock_time:
    fail(f"done_time={failed.done_time!r} ({type(failed.done_time).__name__}), lock_time={failed.lock_time!r}")
print("OK")
