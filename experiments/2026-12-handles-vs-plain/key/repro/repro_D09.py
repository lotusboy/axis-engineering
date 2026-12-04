"""D09: a stored maxsize of 10 or more must be read back in full."""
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
LiteQueue(filename=DB, maxsize=12).close()
q = LiteQueue(filename=DB)
if q.maxsize != 12:
    fail(f"stored maxsize 12 reopened as {q.maxsize}")
q.close()
try:
    LiteQueue(filename=DB, maxsize=12).close()
except ValueError as error:
    fail(f"reopening with the same maxsize raised: {error}")
print("OK")
