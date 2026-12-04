"""D05: retry() must not run inside another thread's open transaction."""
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
import threading  # noqa: E402

q = LiteQueue(filename=DB)
q.put("work")
claim = q.pop()
q.mark_failed(message_id=claim.message_id, claim_id=claim.claim_id)

started = threading.Event()
release = threading.Event()
results = {}


def hold_transaction_then_roll_back():
    try:
        with q.transaction(mode="IMMEDIATE"):
            q.put("unrelated")
            started.set()
            release.wait(timeout=5)
            raise RuntimeError("roll back")
    except RuntimeError:
        pass


def do_retry():
    results["retry"] = q.retry(message_id=claim.message_id, claim_id=claim.claim_id)


holder = threading.Thread(target=hold_transaction_then_roll_back)
holder.start()
started.wait(timeout=5)
retrier = threading.Thread(target=do_retry)
retrier.start()
retrier.join(timeout=0.5)
release.set()
holder.join(timeout=5)
retrier.join(timeout=5)
status = q.get(claim.message_id).status
if results.get("retry") is True and status is not MessageStatus.READY:
    fail(f"retry() returned True but the message is {status.name}: the other thread's rollback undid it")
if results.get("retry") is not True:
    fail(f"retry() returned {results.get('retry')!r}")
print("OK")
