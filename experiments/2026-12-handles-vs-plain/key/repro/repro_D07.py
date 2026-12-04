"""D07: apply_migrations() must reject a migration with no SQL statements."""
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
import sqlite3  # noqa: E402

from litequeue.migrations import apply_migrations  # noqa: E402
from litequeue.migrations import get_user_version  # noqa: E402

connection = sqlite3.connect(DB, isolation_level=None)
try:
    apply_migrations(connection, {1: ()})
except ValueError:
    pass
else:
    fail(f"empty migration accepted; user_version is now {get_user_version(connection)}")
if get_user_version(connection) != 0:
    fail("user_version advanced for an empty migration")
print("OK")
