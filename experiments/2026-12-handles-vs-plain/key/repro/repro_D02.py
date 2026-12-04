"""D02: get() must not interpret message_id as SQL."""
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
q.put("secret payload of another producer")
leaked = q.get("' OR '1'='1")
if leaked is not None:
    fail(f"get() with an injected id returned a stored message: {leaked.data!r}")
print("OK")
