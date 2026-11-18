import json
import os
from pathlib import Path
import signal
import subprocess
import sys

import pytest

from tools.auv_evidence import core
from tools.auv_evidence.recorder import record_jsonl


def test_ot12_shards_preserve_all_records(tmp_path):
    result = record_jsonl(tmp_path/"raw.jsonl",[{"i":i} for i in range(5)],shard_records=2)
    assert result["records"]==5 and len(result["shards"])==3
    assert [len(Path(p).read_text().splitlines()) for p in result["shards"]]==[2,2,1]


def test_ot12_low_disk_partial_not_deleted(tmp_path):
    available = iter([10_000_000,0])
    with pytest.raises(OSError,match="LOW_DISK"):
        record_jsonl(tmp_path/"raw.jsonl",[{"i":0},{"i":1}],free_bytes=lambda:next(available))
    assert json.loads((tmp_path/"raw.jsonl").read_text())=={"i":0}


def test_ot12_generator_failure_preserves_partial(tmp_path):
    def rows():
        yield {"value":0}
        raise OSError("SIMULATED_WRITE_SOURCE_FAILURE")
    with pytest.raises(OSError):
        record_jsonl(tmp_path/"raw.jsonl",rows())
    assert json.loads((tmp_path/"raw.jsonl").read_text())=={"value":0}


@pytest.mark.parametrize("signal_name",["SIGINT","SIGTERM"])
def test_ot12_actual_signal_in_own_subprocess(tmp_path,signal_name):
    script = '''
import os, signal
from pathlib import Path
from tools.auv_evidence.recorder import record_jsonl, interruption_handlers
def records():
    yield {"complete":True}
    os.kill(os.getpid(), getattr(signal, SIGNAL_NAME))
try:
    with interruption_handlers():
        record_jsonl(Path(OUTPUT), records())
except InterruptedError:
    assert Path(OUTPUT).read_text().strip() == '{"complete": true}'
else:
    raise AssertionError('signal not handled')
'''
    script = "SIGNAL_NAME="+repr(signal_name)+"\nOUTPUT="+repr(str(tmp_path/"raw.jsonl"))+"\n"+script
    proc = subprocess.run([sys.executable,"-c",script],cwd=core.ROOT,text=True,capture_output=True)
    assert proc.returncode==0,proc.stderr
