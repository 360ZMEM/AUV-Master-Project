"""Synchronous bounded file recorder with explicit partial-data recovery.

It never retries a control action. Disk failure stops recording and preserves
all complete lines. Only this context's signal handlers are installed/restored.
"""
from contextlib import contextmanager
import json
import os
from pathlib import Path
import shutil
import signal


@contextmanager
def interruption_handlers(*, exception_type=InterruptedError):
    """Restore handlers; callers using selectors need a non-InterruptedError type.

    selectors catches InterruptedError from its wait, including errors raised by
    Python signal handlers. Preserve the original recorder default for callers
    that do not wait through selectors.
    """
    previous = {}
    def stop(signum, frame):
        raise exception_type(f"recording interrupted by signal {signum}")
    try:
        for name in (signal.SIGINT, signal.SIGTERM):
            previous[name] = signal.signal(name, stop)
        yield
    finally:
        for signum, handler in previous.items():
            signal.signal(signum, handler)


def record_jsonl(path, rows, *, minimum_free_bytes=1_048_576, free_bytes=None,
                 shard_records=None):
    path = Path(path)
    path.parent.mkdir(parents=True, exist_ok=True)
    if shard_records is not None and shard_records<=0:
        raise ValueError("shard_records must be positive")
    free_bytes = free_bytes or (lambda: shutil.disk_usage(path.parent).free)
    paths, stream, count = [], None, 0
    try:
        for row in rows:
            if free_bytes() < minimum_free_bytes:
                raise OSError("LOW_DISK: recording stopped; partial evidence retained")
            if stream is None or shard_records and count % shard_records==0:
                if stream is not None:
                    stream.close()
                current = path if shard_records is None else path.with_name(f"{path.stem}.{len(paths):04d}{path.suffix}")
                stream = current.open("x", encoding="utf-8")
                paths.append(current)
            stream.write(json.dumps(row,ensure_ascii=False,allow_nan=False)+"\n")
            stream.flush()
            os.fsync(stream.fileno())
            count += 1
        if stream is None:
            path.open("x").close()
            paths.append(path)
    finally:
        if stream is not None:
            stream.close()
    return {"records":count,"shards":[str(p) for p in paths],"dropped":0}
