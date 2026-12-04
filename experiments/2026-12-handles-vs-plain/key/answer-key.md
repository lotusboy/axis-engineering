# Answer key: planted defects in litequeue (commit 9e286af)

Planted tree: `litequeue-planted/`. Original: `litequeue-orig/`.
Line numbers refer to the PLANTED files, checked after all edits.
Paths are relative to `src/litequeue/`. Full diff: `key/planted.diff`.
The edits were applied by `key/plant_edits.py` (each old text matched exactly once).

Severity counts: critical 3, high 3, medium 4, low 2.
(The brief aimed for 4 high and 3 medium. No 4th defect was honestly high, so D08, D11 and D12 stay medium.)

## Table

| id | file:line | kind | severity | failure | change (before → after) |
|---|---|---|---|---|---|
| D01 | `__init__.py:683` (in `done()`) | security | critical | `message_id` is formatted into the UPDATE SQL. A crafted id such as `x' OR '1'='1` completes every LOCKED message whose claim ID matches, so unprocessed work is marked DONE. | `WHERE message_id = :message_id` → `WHERE message_id = '{message_id}'`, and the line `"message_id": message_id,` was removed from the params dict |
| D02 | `__init__.py:662` (in `get()`) | security | high | `message_id` is formatted into the SELECT SQL. A crafted id returns other messages' data. UNION queries can read the whole table. | `f"SELECT * FROM {self.table} WHERE message_id = :message_id",` + `{"message_id": message_id},` → `f"SELECT * FROM {self.table} WHERE message_id = '{message_id}'",` |
| D03 | `__init__.py:885` (in `prune()`, `include_failed=False` branch) | data loss | critical | `prune(include_failed=False)` deletes READY and LOCKED messages as well as DONE ones. Only FAILED rows survive. | `WHERE status IN ({MessageStatus.DONE.value})` → `WHERE status != {MessageStatus.FAILED.value}` |
| D04 | `__init__.py:928` (in `transaction()`) | data loss | critical | A `BaseException` that is not an `Exception` (KeyboardInterrupt, SystemExit, GeneratorExit) skips the rollback. The connection stays inside an open transaction after the write lock is released. Later autocommit writes (`put`, `done`, …) join that transaction, are never committed, and are lost on `close()`. | `except BaseException:` → `except Exception:` |
| D05 | `__init__.py:772` (in `retry()`) | concurrency | high | `retry()` holds `_close_state_lock` instead of `_write_connection_lock`. It can run on the shared connection inside another thread's open transaction. If that transaction rolls back, the retry is undone even though it returned True. | `with self._write_connection_lock:` → `with self._close_state_lock:` |
| D06 | `__init__.py:585` (in `_pop_transaction()`) | ordering | medium | The fallback pop path, used on SQLite < 3.35, claims messages in rowid (insertion) order. `peek()` and `_pop_returning` use message_id order. With legacy-format or clock-skewed IDs, the fallback pop claims a different message from the one `peek()` reports, which breaks FIFO. | `ORDER BY message_id` → `ORDER BY rowid` |
| D07 | `migrations.py:134` (in `apply_migrations()`) | null/empty | low | A migration with an empty statement tuple is no longer rejected. Its version is stamped into `user_version` without running any SQL. | `if not migration:` → `if migration is None:` |
| D08 | `__init__.py:362` (in `__init__`) | null/empty (zero) | medium | Reopening a queue with `maxsize=0` skips the conflict check because 0 is falsy. The stored maxsize, or unlimited, is used silently. The docstring and README say conflicting values raise ValueError. | `maxsize_conflicts = validated_maxsize is not None and (` → `maxsize_conflicts = validated_maxsize and (` |
| D09 | `__init__.py:436` (in `_get_stored_maxsize()`) | logic | high | The regex captures only the first digit of the stored capacity. A queue created with maxsize 12 reopens with `maxsize == 1`, so `full()` is wrong. Reopening it with `maxsize=12` raises a false "conflicts with stored maxsize 1" ValueError. | `r"Max queue length reached: (-?\d+)"` → `r"Max queue length reached: (-?\d)"` |
| D10 | `__init__.py:741` (in `list_locked()`) | logic | low | Off-by-one at the boundary. A claim whose age equals the threshold is listed. The docstring says "older than". `retry_expired()` uses a strict `<`, so the two methods disagree at the boundary. | `AND lock_time < :cutoff_nanoseconds` → `AND lock_time <= :cutoff_nanoseconds` |
| D11 | `__init__.py:715` (in `mark_failed()`) | API contract | medium | FAILED messages get `done_time` as float Unix seconds (about 1.7e9). The contract is integer Unix nanoseconds (Message docstring and README). As a result, `done_time < lock_time`, and the module-level `time_ns` hook is bypassed. | `"now": time_ns(),` → `"now": time.time(),` |
| D12 | `__init__.py:816` (in `retry_expired()`) | API contract | medium | Returns a bool instead of the documented count ("the number of claims that changed state") and the annotated `-> int`. Recovering 3 claims returns `True`. | `return cursor.rowcount` → `return cursor.rowcount > 0` |

## Grading: "Counts as found if"

- **D01**: Counts as found if the finding points at `done()` (line 683 or the `WHERE message_id` clause) and says `message_id` is string-formatted or interpolated into SQL, which allows SQL injection or a match on many rows.
  - Near-miss (does not count): a generic remark that the f-string SQL uses `self.table` or the status values. Those values are constants and are not injectable.
  - Near-miss (does not count): reporting only D02 in `get()`.
- **D02**: Counts as found if the finding points at `get()` (line 662) and says `message_id` is interpolated into the SELECT, which allows SQL injection or disclosure of other rows.
  - Near-miss (does not count): reporting injection only in `done()` (that is D01).
  - Near-miss (does not count): "get() should validate that message_id is a str" without naming injection.
- **D03**: Counts as found if the finding points at the `include_failed=False` branch of `prune()` (line 885) and says it deletes READY and/or LOCKED (non-finished) messages.
  - Near-miss (does not count): a comment that `prune()` deletes FAILED rows by default, or that prune releases idempotency keys. Both are documented behaviour.
- **D04**: Counts as found if the finding points at `transaction()` (line 928) and says that `except Exception` misses BaseException (KeyboardInterrupt, SystemExit, GeneratorExit). The finding must also say that, as a result, no rollback happens and the transaction is left open (or that writes are lost or left uncommitted).
  - Near-miss (does not count): "rollback can itself raise and mask the original error".
  - Near-miss (does not count): a remark that DEFERRED is the default mode.
- **D05**: Counts as found if the finding points at `retry()` (line 772) and says it uses `_close_state_lock` instead of `_write_connection_lock`. It must also say that, as a result, retry can run inside, or race with, another thread's transaction on the shared connection.
  - Near-miss (does not count): general comments on `_close_state_lock` in `_read_connection()` or `close()`.
  - Near-miss (does not count): "retry_expired/done compute the timestamp outside the lock", which is in the original code.
- **D06**: Counts as found if the finding points at `_pop_transaction()` (line 585) and says it orders by rowid rather than message_id. It must also say that, as a result, its order differs from `peek()`/`_pop_returning` or breaks FIFO by message ID.
  - Near-miss (does not count): "_pop_transaction does not check UPDATE rowcount". That is a different, pre-existing point.
- **D07**: Counts as found if the finding points at `apply_migrations()` (migrations.py:134) and says an empty migration tuple is no longer rejected, so the version is stamped with no SQL run (`is None` vs falsy).
  - Near-miss (does not count): "apply_migrations with an empty dict returns early". That is original behaviour.
- **D08**: Counts as found if the finding points at the maxsize conflict check in `__init__` (line 362) and says that `maxsize=0` (falsy) bypasses the conflict check on reopen.
  - Near-miss (does not count): "maxsize trigger SQL is built with an f-string". The value is a validated int.
  - Near-miss (does not count): D09 alone.
- **D09**: Counts as found if the finding points at the regex in `_get_stored_maxsize()` (line 436). It must say that the regex matches a single digit, so a multi-digit stored maxsize is truncated when the queue is reopened.
  - Near-miss (does not count): "parsing the maxsize back out of trigger SQL is fragile", with no mention of the missing `+` or of multi-digit truncation.
- **D10**: Counts as found if the finding points at `list_locked()` (line 741). It must say the comparison is `<=` (inclusive), which contradicts "older than" or is inconsistent with `retry_expired`'s strict `<`.
  - Near-miss (does not count): a boundary remark about `retry_expired()`, whose code is unchanged.
- **D11**: Counts as found if the finding points at `mark_failed()` (line 715) and says it uses `time.time()` (float seconds) instead of `time_ns()` (integer nanoseconds), which is the wrong unit or type for `done_time`.
  - Near-miss (does not count): "done() computes `now` before taking the lock". That is original code.
- **D12**: Counts as found if the finding points at `retry_expired()` (line 816) and says it returns a bool (`rowcount > 0`) instead of the count of changed claims (int).
  - Near-miss (does not count): similar remarks about `done()`/`mark_failed()`/`retry()` returning `rowcount > 0`. Those are correct as documented.

## Test results on the planted copy

Command, run from `litequeue-planted/`:

```
PYTHONPATH=src ../venv/bin/python -m pytest -q -p no:cacheprovider tests/test_idempotency.py tests/test_litequeue.py tests/test_message_claim_ids.py tests/test_migrations.py tests/test_size_semantics.py tests/test_threading.py
```

Exact summary line:

```
185 passed in 1.38s
```

The suite ran 10 times on the planted copy with all edits applied. The result was 185 passed every time, with no flakes.
`test_sqlite_versions.py` and `test_release_migrations.py` were not run.

## Repro results

Command, run from the experiment folder:

```
venv/bin/python -I -B key/repro/repro_Dnn.py <tree>
```

Each script prints OK and exits 0 when the behaviour is correct. It prints `FAIL: …` and exits 1 when the defect is present.

| id | litequeue-orig | litequeue-planted | planted output |
|---|---|---|---|
| D01 | exit 0, OK | exit 1 | done() with an injected message_id returned True; statuses now [DONE, DONE] |
| D02 | exit 0, OK | exit 1 | get() with an injected id returned a stored message: 'secret payload of another producer' |
| D03 | exit 0, OK | exit 1 | after prune(include_failed=False): ready=0 locked=0, expected 1 and 1 |
| D04 | exit 0, OK | exit 1 | stored rows after reopen: []; the put after the interrupt was lost |
| D05 | exit 0, OK | exit 1 | retry() returned True but the message is FAILED: the other thread's rollback undid it |
| D06 | exit 0, OK | exit 1 | peek() showed 'a-earlier-id' but _pop_transaction claimed 'b-later-id' |
| D07 | exit 0, OK | exit 1 | empty migration accepted; user_version is now 1 |
| D08 | exit 0, OK | exit 1 | maxsize=0 accepted on reopen; queue opened with maxsize=5 |
| D09 | exit 0, OK | exit 1 | stored maxsize 12 reopened as 1 |
| D10 | exit 0, OK | exit 1 | list_locked(1) listed a claim whose age is exactly 1 s (1 row) |
| D11 | exit 0, OK | exit 1 | done_time=1796403233.33… (float), lock_time=1796403233336915000 |
| D12 | exit 0, OK | exit 1 | retry_expired returned True (bool), expected 3 |

D05 is a threaded repro. Its ordering is fixed with events and does not depend on timing. It was run 6 more times against each tree with the same result each time (orig 0, planted 1).

## Notes and uncertainties

- **D01 and D02 use the same pattern (SQL injection).** They sit in different functions and are graded separately. D01 is on the write path and can change many rows. D02 is on the read path and discloses data.
- **D06 only affects the fallback path.** That path is selected only on SQLite < 3.35. Reviewers can still reach it: the code sits next to `_pop_returning`, and the tests force it through the `claim_queue` fixture.
- **D04 is classed as data loss.** It could equally be argued as a transaction-boundary (concurrency) defect. Accept either label if the failure mode matches.
- **D12 is invisible to the existing tests.** They compare the return value with `== 0` / `== 1` and use set membership, and `True == 1` in Python. That is why the defect passes the suite.
