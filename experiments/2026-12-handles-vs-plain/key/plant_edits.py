"""Apply the 12 planted edits to litequeue-planted. Each old text must occur exactly once."""
import sys
from pathlib import Path

root = Path(sys.argv[1])
init = root / "src/litequeue/__init__.py"
mig = root / "src/litequeue/migrations.py"

EDITS = [
    # D01 done(): message_id interpolated into SQL
    (init,
     '''                  status = {MessageStatus.DONE.value}
                  , done_time = :now
                WHERE message_id = :message_id
                  AND status = {MessageStatus.LOCKED.value}
                  AND claim_id = :claim_id
                """.strip(),
                {
                    "now": now,
                    "message_id": message_id,
                    "claim_id": validated_claim_id,''',
     '''                  status = {MessageStatus.DONE.value}
                  , done_time = :now
                WHERE message_id = '{message_id}'
                  AND status = {MessageStatus.LOCKED.value}
                  AND claim_id = :claim_id
                """.strip(),
                {
                    "now": now,
                    "claim_id": validated_claim_id,'''),
    # D02 get(): message_id interpolated into SQL
    (init,
     '''                f"SELECT * FROM {self.table} WHERE message_id = :message_id",
                {"message_id": message_id},
            ).fetchone()''',
     '''                f"SELECT * FROM {self.table} WHERE message_id = '{message_id}'",
            ).fetchone()'''),
    # D03 prune(include_failed=False) deletes everything except FAILED
    (init,
     '''f"DELETE FROM {self.table} WHERE status IN ({MessageStatus.DONE.value})"''',
     '''f"DELETE FROM {self.table} WHERE status != {MessageStatus.FAILED.value}"'''),
    # D04 transaction(): rollback only on Exception
    (init,
     '''            except BaseException:
                self.conn.rollback()  # Roll back all changes if an exception occurs.''',
     '''            except Exception:
                self.conn.rollback()  # Roll back all changes if an exception occurs.'''),
    # D05 retry(): wrong lock
    (init,
     '''        validated_claim_id = _validate_claim_id(claim_id)

        with self._write_connection_lock:
            cursor = self.conn.execute(
                f"""
                UPDATE {self.table} SET
                  status = {MessageStatus.READY.value}''',
     '''        validated_claim_id = _validate_claim_id(claim_id)

        with self._close_state_lock:
            cursor = self.conn.execute(
                f"""
                UPDATE {self.table} SET
                  status = {MessageStatus.READY.value}'''),
    # D06 _pop_transaction(): FIFO by rowid
    (init,
     '''                WHERE status = {MessageStatus.READY.value}
                ORDER BY message_id
                LIMIT 1
                """.strip()''',
     '''                WHERE status = {MessageStatus.READY.value}
                ORDER BY rowid
                LIMIT 1
                """.strip()'''),
    # D07 apply_migrations(): empty migration accepted
    (mig,
     '''        if not migration:''',
     '''        if migration is None:'''),
    # D08 __init__: maxsize=0 conflict ignored
    (init,
     '''maxsize_conflicts = validated_maxsize is not None and (''',
     '''maxsize_conflicts = validated_maxsize and ('''),
    # D09 _get_stored_maxsize(): only first digit parsed
    (init,
     '''r"Max queue length reached: (-?\\d+)"''',
     '''r"Max queue length reached: (-?\\d)"'''),
    # D10 list_locked(): inclusive boundary
    (init,
     '''                  AND lock_time < :cutoff_nanoseconds
                """.strip(),
                {"cutoff_nanoseconds": cutoff_nanoseconds},
            ).fetchall()''',
     '''                  AND lock_time <= :cutoff_nanoseconds
                """.strip(),
                {"cutoff_nanoseconds": cutoff_nanoseconds},
            ).fetchall()'''),
    # D11 mark_failed(): done_time in float seconds
    (init,
     '''                {
                    "now": time_ns(),
                    "message_id": message_id,''',
     '''                {
                    "now": time.time(),
                    "message_id": message_id,'''),
    # D12 retry_expired(): returns bool
    (init,
     '''                {"cutoff_nanoseconds": cutoff_nanoseconds},
            )

        return cursor.rowcount
''',
     '''                {"cutoff_nanoseconds": cutoff_nanoseconds},
            )

        return cursor.rowcount > 0
'''),
]

texts = {init: init.read_text(), mig: mig.read_text()}
for i, (path, old, new) in enumerate(EDITS, 1):
    n = texts[path].count(old)
    if n != 1:
        sys.exit(f"D{i:02d}: expected 1 match, found {n}")
    texts[path] = texts[path].replace(old, new)
for path, text in texts.items():
    path.write_text(text)
print("applied", len(EDITS))
