"""Actual local child/pipes/signals, immutable receipt analysis; no target process."""
import copy
import hashlib
import os
from pathlib import Path
import signal
import subprocess
import sys
import time

import pytest

from tools.auv_evidence import core, pipeline
from tools.auv_evidence import tegrastats_capture as tc
from tools.auv_evidence.tegrastats_fixture import LINES

pytestmark = pytest.mark.skipif(sys.platform != 'linux', reason='Linux process lifecycle; native platforms NOT_RUN')


def record(tmp_path, scenario='normal', **kwargs):
    bounds = tc.limits(duration_s=2, idle_s=.5, grace_s=.06, **kwargs)
    result = tc.record_process(tmp_path, tc.launch_contract(scenario), bounds)
    assert result['cleanup']['direct_child_reaped']
    assert result['source_sample_count'] is None
    return result


@pytest.mark.parametrize('scenario', ['normal', 'fragmented', 'stderr-flood'])
def test_actual_foreground_bytes_and_both_pipes(tmp_path, scenario):
    r = record(tmp_path, scenario)
    assert r['stop_reason'] == 'EOF' and r['cleanup']['returncode'] == 0
    expected = LINES[0]+LINES[-1] if scenario=='stderr-flood' else b''.join(LINES)
    assert (tmp_path/'stdout.bin').read_bytes() == expected
    assert (tmp_path/'stderr.bin').stat().st_size == (32*4096 if scenario=='stderr-flood' else len(b'fixture diagnostic only\n'))
    reads = core.read_records(tmp_path/'read_events.jsonl')
    for name in ('stdout','stderr'):
        blob = (tmp_path/(name+'.bin')).read_bytes()
        chunks = [e for e in reads if e['stream']==name]
        assert sum(e['length'] for e in chunks)==len(blob)
        assert all(hashlib.sha256(blob[e['offset']:e['offset']+e['length']]).hexdigest()==e['sha256'] for e in chunks)
    assert all(int(a['receive_monotonic_ns'])<=int(b['receive_monotonic_ns']) for a,b in zip(reads,reads[1:]))
    if scenario=='fragmented':
        assert len([e for e in reads if e['stream']=='stdout']) >= 6


@pytest.mark.parametrize('scenario,reason,code', [('empty','EOF',0),('nonzero','NONZERO_EXIT',7),
    ('silent','STDOUT_IDLE_TIMEOUT',-signal.SIGTERM),('closed-pipes','STDOUT_IDLE_TIMEOUT',-signal.SIGTERM),
    ('ignore-term','STDOUT_IDLE_TIMEOUT',-signal.SIGKILL),('descendant','STDOUT_IDLE_TIMEOUT',0)])
def test_actual_exit_timeout_kill_and_inherited_pipes(tmp_path,scenario,reason,code):
    start = time.monotonic()
    r = record(tmp_path,scenario)
    assert r['stop_reason']==reason and r['cleanup']['returncode']==code
    assert time.monotonic()-start < 4
    if scenario in ('ignore-term','descendant'):
        assert any(x['signal']==signal.SIGKILL for x in r['cleanup']['actions'])
    if scenario=='descendant':
        pid = int((tmp_path/'stderr.bin').read_text().split('descendant_pid=')[1].split()[0])
        state = Path(f'/proc/{pid}/stat')
        # Orphan reaping belongs to init; a remaining zombie is not a live producer.
        assert not state.exists() or state.read_text().split(') ')[1][0]=='Z'


def test_duration_and_byte_limits_preserve_prefix(tmp_path):
    b = tc.limits(duration_s=.12,idle_s=1,grace_s=.06,max_bytes=7777)
    r = tc.record_process(tmp_path/'duration',tc.launch_contract('silent'),b)
    assert r['stop_reason']=='DURATION_LIMIT'
    r = tc.record_process(tmp_path/'bytes',tc.launch_contract('flood'),b | {'duration_s':2})
    assert r['stop_reason']=='BYTE_LIMIT'
    assert sum(r['bytes'].values())==7777
    raw = (tmp_path/'bytes/stdout.bin').read_bytes()
    assert raw==(LINES[0]*1000)[:7777]
    assert r['unread_source_bytes'] is None


def test_long_line_retains_prior_complete_line_and_bounded_prefix(tmp_path):
    r = record(tmp_path,'long-line',max_line_bytes=100)
    assert r['stop_reason']=='LINE_LIMIT'
    raw = (tmp_path/'stdout.bin').read_bytes()
    assert raw.startswith(LINES[0]) and len(raw)<=4096


@pytest.mark.parametrize('before',[True,False])
def test_low_disk_stops_without_relabeling_unread_data(tmp_path,before):
    calls = 0
    def free():
        nonlocal calls
        calls += 1
        return 0 if before or calls>2 else 10_000_000
    r = tc.record_process(tmp_path,tc.launch_contract('fragmented'),tc.limits(grace_s=.06),free_bytes=free)
    assert r['stop_reason']=='CAPTURE_ERROR' and 'LOW_DISK' in r['error']
    assert (r['pid'] is None) == before
    assert before or r['cleanup']['direct_child_reaped']
    assert (tmp_path/'stdout.bin').stat().st_size == r['bytes']['stdout']


@pytest.mark.parametrize('signum',[signal.SIGINT,signal.SIGTERM])
def test_real_signal_retains_receipt_and_reaps_child(tmp_path,signum):
    script = ('from pathlib import Path\nfrom tools.auv_evidence import tegrastats_capture as t\n'
        't.record_process(Path('+repr(str(tmp_path))+'), t.launch_contract("ignore-term"), '
        't.limits(duration_s=10,idle_s=5,grace_s=.06))\n')
    env = dict(os.environ,PYTHONPATH=str(core.ROOT),PYTHONUTF8='1')
    p = subprocess.Popen([sys.executable,'-X','utf8','-c',script],cwd=core.ROOT,env=env,stdout=subprocess.PIPE,stderr=subprocess.PIPE)
    try:
        deadline = time.monotonic()+8
        while not (tmp_path/'launch.json').exists():
            assert p.poll() is None
            assert time.monotonic()<deadline
            time.sleep(.01)
        # Launch receipt is written inside installed handlers.
        os.kill(p.pid,signum)
        out,err = p.communicate(timeout=8)
        assert p.returncode==0,(out,err)
        r = core.read_json(tmp_path/'capture_result.json')
        assert r['stop_reason']=='INTERRUPTED' and str(int(signum)) in r['error']
        assert r['cleanup']['direct_child_reaped']
    finally:
        if p.poll() is None:
            p.kill()
            p.wait()


@pytest.mark.parametrize('overrides',[{'duration_s':float('nan')},{'idle_s':False},{'grace_s':0},
    {'max_bytes':True},{'max_line_bytes':2_000_000},{'interval_ms':1},{'unknown':1}])
def test_bad_limits_refused_before_launch(overrides):
    with pytest.raises(ValueError):
        tc.limits(**overrides)


@pytest.mark.parametrize('signum',[signal.SIGINT,signal.SIGTERM])
def test_signal_exception_propagates_from_actual_selector_wait(signum):
    # The old InterruptedError handler was swallowed by EpollSelector.select.
    # Isolate actual self-signals from pytest and keep a pipe open without data.
    script = '''
import os, selectors, signal, threading
from tools.auv_evidence.recorder import interruption_handlers
from tools.auv_evidence.tegrastats_capture import CaptureInterrupted
read, write = os.pipe()
selector = selectors.DefaultSelector()
selector.register(read, selectors.EVENT_READ)
timer = threading.Timer(.05, os.kill, args=(os.getpid(), SIGNUM))
try:
    try:
        with interruption_handlers(exception_type=CaptureInterrupted):
            timer.start()
            selector.select(timeout=1)
    except CaptureInterrupted as exc:
        assert str(SIGNUM) in str(exc)
    else:
        raise AssertionError('selector swallowed termination signal')
finally:
    timer.join(timeout=2)
    selector.close()
    os.close(read)
    os.close(write)
'''.replace('SIGNUM',str(int(signum)))
    p=subprocess.run([sys.executable,'-X','utf8','-c',script],cwd=core.ROOT,
                     capture_output=True,text=True,timeout=8)
    assert p.returncode==0,p.stderr


def test_unknown_producer_forged_contract_and_target_host_refuse_before_popen(tmp_path,monkeypatch):
    def no_launch(*args,**kwargs):
        pytest.fail('Popen must not run')
    monkeypatch.setattr(tc.subprocess,'Popen',no_launch)
    with pytest.raises(ValueError):tc.launch_contract('arbitrary command')
    with pytest.raises(PermissionError):tc.launch_contract(profile=tmp_path/'unverified.json')
    c = tc.launch_contract('normal')
    c['argv'] = ['/bin/sh','-c','true']
    with pytest.raises(PermissionError):tc.record_process(tmp_path,c,tc.limits())
    assert not list(tmp_path.glob('*.bin'))


def test_audit_guard_allows_only_exact_capture_context(tmp_path):
    script = '''
from pathlib import Path
import subprocess, sys
from tools.auv_evidence import core, tegrastats_capture as t
core.offline_guard()
for argv in ([sys.executable, '-c', 'pass'], ['/bin/sh', '-c', 'true'], ['tegrastats', '--stop']):
    try: subprocess.run(argv, check=True)
    except PermissionError: pass
    else: raise AssertionError('unguarded subprocess')
r=t.record_process(Path(DEST),t.launch_contract('normal'),t.limits())
assert r['stop_reason']=='EOF'
assert not t.allowed_subprocess(sys.executable,[sys.executable,'-c','pass'])
'''.replace('DEST',repr(str(tmp_path)))
    p = subprocess.run([sys.executable,'-X','utf8','-c',script],cwd=core.ROOT,capture_output=True,text=True,timeout=15)
    assert p.returncode==0,p.stderr


@pytest.mark.parametrize('change', ['none','model_hash','bsp_hash','tool_hash','writable','setuid','setgid','read_only','label','unit','model'])
def test_target_binding_contract_only_never_executes(tmp_path,monkeypatch,change):
    model,bsp,tool = [tmp_path/n for n in ('model','bsp','tegrastats')]
    model.write_bytes(b'NVIDIA Jetson Orin NX\x00')
    bsp.write_bytes(b'FAKE BSP FOR CONTRACT TEST ONLY')
    tool.write_bytes(b'not executable content; never run')
    tool.chmod(0o755)
    p = {'schema':tc.ADAPTER,'read_only':True,'model_sha256':core.digest(model),
         'bsp_sha256':core.digest(bsp),'executable':str(tool),'executable_sha256':core.digest(tool),
         'cpu_label':'MCPU','cpu_label_unit':'degC','input_power_label':'VDD_IN','input_power_label_unit':'W'}
    if change in ('model_hash','bsp_hash','tool_hash'):
        p[{'model_hash':'model_sha256','bsp_hash':'bsp_sha256','tool_hash':'executable_sha256'}[change]]='bad'
    if change=='writable':tool.chmod(0o777)
    if change=='setuid':tool.chmod(0o4755)
    if change=='setgid':tool.chmod(0o2755)
    if change=='read_only':p['read_only']=False
    if change=='label':p['cpu_label']=''
    if change=='unit':p['cpu_label_unit']='K'
    if change=='model':model.write_bytes(b'other board')
    profile = tmp_path/'profile.json';core.write_json(profile,p)
    monkeypatch.setattr(tc.platform,'machine',lambda:'aarch64')
    monkeypatch.setattr(tc,'_target_identity',lambda:(model,bsp))
    monkeypatch.setattr(tc.subprocess,'Popen',lambda *a,**kw:pytest.fail('contract checks must not launch target'))
    if change=='none':
        c = tc.launch_contract(profile=profile,interval_ms=100)
        assert c['argv']==[str(tool),'--interval','100']
        assert c['source_kind']=='REAL' and c['mode']=='target_read_only'
    else:
        with pytest.raises(PermissionError):tc.launch_contract(profile=profile)


@pytest.fixture
def canonical(tmp_path,monkeypatch):
    monkeypatch.setenv('AUV_EVIDENCE_ROOT',str(tmp_path/'runs'))
    monkeypatch.setattr(pipeline,'sync_ledgers',lambda:None)
    return tc.capture(scenario='invalid',duration_s=2,idle_s=.5,grace_s=.06)


def test_canonical_invalid_lines_all_retained_no_energy_or_compute_claim(canonical):
    run = canonical
    assert not core.verify(run)
    d = pipeline.analyze(run)
    rows = core.read_records(d/'normalized.jsonl')
    assert [r['raw_parse_status'] for r in rows]==['PASS','INVALID_UTF8','MALFORMED_NUMERIC','UNRECOGNIZED','PASS','UNTERMINATED_LINE']
    assert len(rows)==6 and rows[-1]['cpu_temperature'] is None
    assert all(r['source_stamp_ns'] is None and r['source_seq'] is None for r in rows)
    metrics = core.read_json(d/'metrics.json')
    assert metrics['AE-S3-04-M01']['value']==42
    assert metrics['AE-S3-04-M01']['denominator']==2
    assert metrics['AE-S3-04-M01']['observed_lines']==6
    assert metrics['AE-S3-04-M02']['value'] is None and metrics['AE-S3-04-M03']['value'] is None
    assert core.read_json(d/'quality.json')['status']=='PASS'
    assert core.read_json(d/'tegrastats_summary.json')['observation_status']=='PARTIAL'
    assert core.read_json(d/'analysis_manifest.json')['analysis_status']=='PARTIAL'
    assert 'HOST_READ_COMPLETION_ONLY_NOT_SOURCE_TIME' in (d/'association.csv').read_text()
    report = pipeline.report(run)
    assert (report/'report_manifest.json').is_file()


def test_genuine_reuse_never_restarts_producer_and_raw_unchanged(canonical,monkeypatch):
    a = pipeline.analyze(canonical)
    old = {str(p.relative_to(canonical)):core.digest(p) for p in (canonical/'raw').rglob('*') if p.is_file()}
    def no_launch(*args,**kwargs):pytest.fail('reuse may not launch producer')
    monkeypatch.setattr(tc,'record_process',no_launch)
    b = pipeline.analyze(canonical)
    assert a!=b and (a/'metrics.json').read_bytes()==(b/'metrics.json').read_bytes()
    assert old=={str(p.relative_to(canonical)):core.digest(p) for p in (canonical/'raw').rglob('*') if p.is_file()}
    assert not core.verify(canonical)


@pytest.mark.parametrize('name',['stdout.bin','read_events.jsonl','records.jsonl','capture_result.json'])
def test_original_tamper_refuses_analysis(canonical,name):
    with (canonical/'raw'/name).open('ab') as f:f.write(b'corruption')
    with pytest.raises(ValueError,match='hash mismatch|sealed hash'):
        pipeline.analyze(canonical)


def test_read_binding_rejects_changed_bytes_even_without_manifest_check(canonical):
    m = core.read_json(canonical/'manifest.initial.yaml')
    c = core.read_json(canonical/'config_snapshot/config.json')
    raw = canonical/'raw/stdout.bin'
    raw.write_bytes(raw.read_bytes().replace(b'cpu@40C',b'cpu@90C'))
    with pytest.raises(ValueError,match='binding changed'):
        tc.decode_records(canonical,m,c)


def test_unknown_long_token_parser_finishes_in_isolated_process():
    # The original label regex exceeded two seconds on a 64KB unknown token.
    script = ('from tools.auv_evidence.adapters import parse_tegrastats\n'
              'r=parse_tegrastats("x"*64000+" cpu@40C VDD_IN 1000mW/900mW")\n'
              'assert r["temperatures_c"]=={"cpu":40.0}\n'
              'assert r["power_w"]["VDD_IN"]["instant_w"]==1\n')
    p=subprocess.run([sys.executable,'-X','utf8','-c',script],cwd=core.ROOT,
                     capture_output=True,text=True,timeout=3)
    assert p.returncode==0,p.stderr


def test_canonical_oversized_tail_skips_parser_keeps_complete_prefix(tmp_path,monkeypatch):
    monkeypatch.setenv('AUV_EVIDENCE_ROOT',str(tmp_path/'runs'))
    native=tc.parse_tegrastats
    def bounded(line):
        assert len(line)<=100,'oversized tail must not reach parser'
        return native(line)
    monkeypatch.setattr(tc,'parse_tegrastats',bounded)
    run=tc.capture(scenario='long-line',duration_s=2,idle_s=.5,grace_s=.06,max_line_bytes=100)
    assert core.read_json(run/'manifest.final.yaml')['status']=='PARTIAL'
    d=pipeline.analyze(run)
    rows=core.read_records(d/'normalized.jsonl')
    assert len(rows)==2 and [r['raw_parse_status'] for r in rows]==['PASS','LINE_TOO_LONG']
    assert rows[0]['cpu_temperature']==40 and rows[1]['parsed_observation'] is None
    assert core.read_json(d/'metrics.json')['AE-S3-04-M01']['denominator']==1
    assert not core.verify(run)
