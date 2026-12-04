"""D08: reopening with maxsize=0 must conflict with a different stored maxsize."""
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
LiteQueue(filename=DB, maxsize=5).close()
try:
    q = LiteQueue(filename=DB, maxsize=0)
except ValueError:
    print("OK")
    sys.exit(0)
fail(f"maxsize=0 accepted on reopen; queue opened with maxsize={q.maxsize}")
