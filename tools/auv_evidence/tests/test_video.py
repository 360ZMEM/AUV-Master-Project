"""Native PTS tests use analytic expectations; external process tests are bounded."""
from fractions import Fraction
import json
from pathlib import Path
from types import SimpleNamespace
import subprocess

import pytest

from tools.auv_evidence import core, media, video


def metadata(*, time_base='1/3', count=None):
    stream = {'index': 2, 'codec_type': 'video', 'time_base': time_base,
              'width': 64, 'height': 48, 'codec_name': 'test-fixture',
              'avg_frame_rate': '999/1', 'r_frame_rate': '999/1'}
    if count is not None:
        stream['nb_frames'] = str(count)
    return {'streams': [{'index': 0, 'codec_type': 'audio'}, stream], 'format': {}}


def frames(*pts):
    return {'frames': [{'stream_index': 2, 'pts': p, 'pkt_dts': p-1,
                        'best_effort_timestamp': p+100} for p in pts]}


def test_native_pts_huge_origin_rational_conversion_and_variable_intervals():
    origin = 9_007_199_254_740_993
    rows, quality = video.normalize(metadata(), frames(origin, origin+1, origin+3))
    assert quality['status'] == 'PASS'
    assert [r['native_pts'] for r in rows] == [str(origin), str(origin+1), str(origin+3)]
    assert [r['media_ns'] for r in rows] == ['0', '333333333', '1000000000']
    assert rows[1]['rounding_error_ns'] == '-1/3'
    assert Fraction(rows[1]['rounding_bound_ns']) == Fraction(1,2)
    assert quality['container_reported_avg_frame_rate'] == '999/1'
    assert quality['capture_time'] == 'UNKNOWN'
    assert quality['camera_dropped_frame_count'] is None


def test_negative_pts_origin_and_ties_to_even():
    rows, quality = video.normalize(metadata(time_base='1/2000000000'), frames(-9, -6, -3))
    assert quality['origin_pts'] == '-9'
    assert [r['media_ns'] for r in rows] == ['0', '2', '3']
    assert rows[1]['rounding_error_ns'] == '1/2'


@pytest.mark.parametrize('case', ['missing', 'duplicate', 'regressed', 'float', 'rounded_collision', 'count_mismatch', 'empty'])
def test_invalid_pts_retained_with_reasons_instead_of_best_effort_or_fps(case):
    meta, decoded = metadata(), frames(0, 1, 2)
    if case == 'missing': decoded['frames'][1].pop('pts')
    if case == 'duplicate': decoded['frames'][1]['pts'] = 0
    if case == 'regressed': decoded['frames'][1]['pts'] = -1
    if case == 'float': decoded['frames'][1]['pts'] = 1.0
    if case == 'rounded_collision': meta = metadata(time_base='1/10000000000')
    if case == 'count_mismatch': meta = metadata(count=7)
    if case == 'empty': decoded['frames'] = []
    rows, quality = video.normalize(meta, decoded)
    assert quality['status'] == 'PARTIAL' and quality['issues']
    assert len(rows) == len(decoded['frames'])
    if case in {'missing','float'}:
        assert rows[1]['media_ns'] is None and rows[1]['native_pts'] is None
        assert rows[1]['best_effort_timestamp'] == '101'
        assert rows[1]['missing_reason'] == 'NO_NATIVE_PTS'


@pytest.mark.parametrize('time_base', [0.5, '0/1', '1/0', '-1/2', 'unknown'])
def test_invalid_time_base_never_guessed(time_base):
    with pytest.raises(ValueError, match='time_base'):
        video.normalize(metadata(time_base=time_base), frames(0, 1))


def test_no_video_or_cover_art_cannot_be_motion():
    with pytest.raises(ValueError, match='no video'):
        video.normalize({'streams': []}, frames(0))
    meta = metadata();meta['streams'][1]['disposition'] = {'attached_pic': 1}
    with pytest.raises(ValueError, match='cover art'):
        video.normalize(meta, frames(0))


@pytest.fixture
def local_probe(tmp_path, monkeypatch):
    monkeypatch.setenv('AUV_EVIDENCE_ROOT', str(tmp_path/'artifacts'))
    monkeypatch.setattr(core, 'snapshot', lambda: {'source_hashes': {}, 'test_fixture': True})
    source = tmp_path/'synthetic.mp4'
    source.write_bytes(b'\x00\x00\x00\x18ftypisom'+bytes(32))
    binary = tmp_path/'ffprobe';binary.write_bytes(b'SYNTHETIC TEST STUB, not a tool')
    monkeypatch.setattr(video.shutil, 'which', lambda name: str(binary))
    calls = []
    def run(argv, **kwargs):
        calls.append(argv)
        if argv[-1] == '-version': value = 'SYNTHETIC stub version\n'
        else: value = json.dumps(frames(10, 11, 13) if '-show_frames' in argv else metadata())
        kwargs['stdout'].write(value.encode())
        return SimpleNamespace(returncode=0)
    monkeypatch.setattr(video.subprocess, 'run', run)
    return source, binary, calls


def test_probe_sealed_and_media_attachment_includes_every_native_frame(local_probe, tmp_path):
    source, binary, calls = local_probe
    before = core.digest(source)
    dest = video.probe(source)
    assert len(calls) == 3 and all(video.allowed_subprocess(binary, c) for c in calls)
    assert core.digest(source) == before
    spec = {'path': str(dest/'probe_manifest.json'), 'sha256': core.digest(dest/'probe_manifest.json')}
    original = {'path': str(source), 'sha256': before}
    proof = video.read_probe(tmp_path, spec, original)
    assert proof['summary']['decoded_frame_count'] == 3
    assert proof['frame_spec']['timing_basis'] == 'DECODED_VIDEO_PTS_NS'
    run = core.new_run('AE-S1-01');core.finish_run(run)
    manifest = core.read_json(run/'manifest.initial.yaml')
    input_file = tmp_path/'media.json'
    core.write_json(input_file, {'schema_version': 1, 'run_id': run.name, 'session_id': manifest['session_id'],
        'entries': [{'media_id': 'synthetic-stub-fixture', 'asset_id': 'AE-S1-01-V01', 'media_kind': 'layout_fixture_video',
            'source_kind': 'SYNTHETIC', 'original': original, 'video_probe': spec, 'captured_utc': None,
            'capture_time_confidence': 'UNVERIFIED', 'description': 'Mocked decoder contract fixture, not footage',
            'can_support': 'Software contract only'}]})
    rev = media.index(run, input_file)
    entry = core.read_json(rev/'media_manifest.json')['entries'][0]
    assert entry['observed_metadata']['decode_validation'] == 'DECODER_EXIT_ZERO_NO_ERRORS'
    assert entry['observed_metadata']['container_validation'] == 'FFPROBE_METADATA_AND_DECODE'
    assert entry['frame_timestamp_count'] == 3
    assert entry['synchronization']['mapping'] is None
    assert entry['planned_physical_asset_status'] == 'BLOCKED_DATA'
    assert not core.verify(run)
    (dest/'frames.stdout.json').write_text('{}')
    assert any('missing/changed' in e for e in core.verify(run))
    with pytest.raises(ValueError): video.read_probe(tmp_path, spec, original)


def test_verified_probe_is_stronger_than_small_signature_whitelist(local_probe,tmp_path):
    source,_,_=local_probe
    source.write_bytes(b'OggS SYNTHETIC STUB FOR CONTRACT TEST ONLY')
    with pytest.raises(ValueError,match='unknown video signature'):
        media.probe(source,'layout_fixture_video')
    dest=video.probe(source)
    run=core.new_run('AE-S1-01');core.finish_run(run)
    initial=core.read_json(run/'manifest.initial.yaml')
    path=tmp_path/'input.json'
    core.write_json(path,{'schema_version':1,'run_id':run.name,'session_id':initial['session_id'],
      'entries':[{'media_id':'synthetic-format-contract','asset_id':'AE-S1-01-V01','media_kind':'layout_fixture_video',
        'source_kind':'SYNTHETIC','original':{'path':str(source),'sha256':core.digest(source)},
        'video_probe':{'path':str(dest/'probe_manifest.json'),'sha256':core.digest(dest/'probe_manifest.json')},
        'captured_utc':None,'capture_time_confidence':'UNVERIFIED','description':'Mocked decoder contract only',
        'can_support':'Software branch coverage, no actual Ogg decoder/footage claim'}]})
    _,entries=media.validate(run,path)
    assert entries[0]['observed_metadata']['container_validation']=='FFPROBE_METADATA_AND_DECODE'


def test_probe_timeout_retains_partial_output_and_never_retries_or_stops_others(local_probe, monkeypatch):
    source, binary, calls = local_probe
    def timeout(argv, **kwargs):
        calls.append(argv)
        kwargs['stdout'].write(b'PARTIAL OUTPUT')
        raise subprocess.TimeoutExpired(argv, kwargs['timeout'])
    monkeypatch.setattr(video.subprocess, 'run', timeout)
    with pytest.raises(ValueError, match='preserved'):
        video.probe(source, timeout_s=.1)
    manifests = list((core.data_root()/'video_probe').glob('*/probe_manifest.json'))
    assert len(manifests) == 1 and core.read_json(manifests[0])['status'] == 'ABORTED'
    assert len(calls) == 1
    assert (manifests[0].parent/'version.stdout.json').read_bytes() == b'PARTIAL OUTPUT'


def test_ffprobe_whitelist_rejects_network_devices_extra_arguments_and_shell(local_probe):
    source, binary, calls = local_probe
    valid = [str(binary), *video.FRAMES_ARGS, '-i', str(source)]
    assert video.allowed_subprocess(binary, valid)
    assert not video.allowed_subprocess(binary, [*valid, '-show_packets'])
    assert not video.allowed_subprocess(binary, [*valid[:-1], 'http://example.invalid/video.mp4'])
    assert not video.allowed_subprocess(binary, [*valid[:-1], '/dev/null'])
    assert not video.allowed_subprocess(binary, 'ffprobe shell arguments')
    assert not video.allowed_subprocess('ffprobe', ['ffprobe', '-version'])
    changed = list(valid);changed[changed.index('file')] = 'file,http,tcp'
    assert not video.allowed_subprocess(binary, changed)


def test_partial_decode_not_upgraded_and_manual_pts_cannot_claim_decoded(local_probe, tmp_path, monkeypatch):
    source, binary, calls = local_probe
    real_run = video.subprocess.run
    def warnings(argv, **kwargs):
        result = real_run(argv, **kwargs)
        if '-show_frames' in argv: kwargs['stderr'].write(b'Decoder error retained\n')
        return result
    monkeypatch.setattr(video.subprocess, 'run', warnings)
    dest = video.probe(source)
    assert core.read_json(dest/'probe_manifest.json')['status'] == 'PARTIAL'
    with pytest.raises(ValueError, match='PASS decode'):
        video.read_probe(tmp_path, {'path':str(dest/'probe_manifest.json'), 'sha256':core.digest(dest/'probe_manifest.json')},
                         {'path':str(source),'sha256':core.digest(source)})
    with pytest.raises(ValueError, match='declared PTS basis'):
        media.frame_index(tmp_path, {'timing_basis':'DECODED_VIDEO_PTS_NS','coverage':'ALL_DECODED_FRAMES',
                                    'extraction_description':'unverified', 'path':str(dest/'frame_pts.jsonl'),
                                    'sha256':core.digest(dest/'frame_pts.jsonl')})


def test_decoded_pts_rounding_is_propagated_into_reference_error_bound(local_probe, tmp_path):
    source,_,_=local_probe
    dest=video.probe(source)
    original={'path':str(source),'sha256':core.digest(source)}
    proof=video.read_probe(tmp_path,{'path':str(dest/'probe_manifest.json'),'sha256':core.digest(dest/'probe_manifest.json')},original)
    decoded,ref=media.frame_index(tmp_path,proof['frame_spec'],decoded_probe=True)
    epoch=1_800_000_000_000_000_001
    events=tmp_path/'events.jsonl'
    records=[{'record_id':str(i),'session_id':'AES__rounding','source_kind':'SYNTHETIC','host_id':'host',
              'boot_id':'boot','clock_id':'clock','source_stamp_ns':str(epoch+i*2_000_000_000),
              'receive_monotonic_ns':str(100+i*2_000_000_000),'value_valid':True} for i in range(2)]
    events.write_text(''.join(json.dumps(r)+'\n' for r in records))
    sync={'media_clock_id':'pts','media_boot_id':'clip','reference_host_id':'host','reference_boot_id':'boot','reference_clock_id':'clock',
          'marks':[{'media_ns':str(i*1_000_000_000),'reference':{'path':str(events),'sha256':core.digest(events)},
                    'reference_record_id':str(i),'reference_time_field':'source_stamp_ns','pair_error_bound_ns':'3',
                    'visible_mark_description':'synthetic marker fixture'} for i in range(2)]}
    result=media.synchronization(tmp_path,{'synchronization':sync},{'session_id':'AES__rounding','source_kind':'SYNTHETIC'},decoded)
    assert result['mapping']['slope']==2
    # 3ns marker bound + 2*.5ns fit-input rounding + .5ns map rounding + 2*.5ns frame-input rounding.
    assert result['mapped_frames'][1]['error_bound_ns']==5.5
    assert result['mapped_frames'][0]['reference_ns']==str(epoch)
