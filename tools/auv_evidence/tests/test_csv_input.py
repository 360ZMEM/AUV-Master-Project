import copy
import csv
import io
from pathlib import Path

import pytest

from tools.auv_evidence import core, csv_input, pipeline

EPOCH=1_800_000_000_000_000_001


@pytest.fixture
def sample(tmp_path,monkeypatch):
    monkeypatch.setenv('AUV_EVIDENCE_ROOT',str(tmp_path/'artifacts'))
    monkeypatch.setattr(core,'snapshot',lambda:{'source_hashes':{},'test_fixture':True})
    profile=core.read_json(core.CONFIG/'profiles/csv_health_fixture.yaml')
    source=tmp_path/'instrument.csv'
    text=io.StringIO(newline='')
    writer=csv.writer(text,lineterminator='\r\n')
    writer.writerow(['sample_ns','voltage_mV','current_mA','temperature_mC','load','note'])
    for i,(v,t) in enumerate(zip([50000,49000,48000,50000],[20000,20000,21000,23000])):
        writer.writerow([str(EPOCH+i*1_000_000_000),str(v),'2000',str(t),'off' if i<2 else 'on', '原始\n双行记录' if i==1 else 'unchanged'])
    source.write_bytes(b'\xef\xbb\xbf'+text.getvalue().encode())
    witness=tmp_path/'origin.json';core.write_json(witness,{'source_kind':'SYNTHETIC','description':'Generated instrument-format numeric fixture, not device data'})
    provenance={'source_kind':'SYNTHETIC','original_run_id':'numeric-fixture-001','session_id':'AES__csv_original',
                'source_hashes':{str(source):core.digest(source)},'origin_evidence':[{'path':str(witness),'sha256':core.digest(witness)}]}
    profile_path=tmp_path/'profile.json';core.write_json(profile_path,profile)
    provenance_path=tmp_path/'provenance.json';core.write_json(provenance_path,provenance)
    return source,profile,profile_path,provenance,provenance_path


def rewrite_profile(sample):
    sample[2].write_text(__import__('json').dumps(sample[1]))


def refresh_provenance(sample):
    sample[3]['source_hashes']={str(sample[0]):core.digest(sample[0])}
    sample[4].write_text(__import__('json').dumps(sample[3]))


def test_exact_epoch_units_and_multiline_byte_offsets(sample):
    source,profile,_,_,_=sample
    data=source.read_bytes()
    rows,inventory=csv_input.scan(source,profile)
    assert inventory['rows']==4 and inventory['status']=='PASS'
    assert inventory['unmapped_columns']==['note']
    assert [r['native_time_ns'] for r in rows]==[str(EPOCH+i*1_000_000_000) for i in range(4)]
    assert [r['analysis_time_ns'] for r in rows]==['0','1000000000','2000000000','3000000000']
    assert [r['voltage'] for r in rows]==[50.,49.,48.,50.]
    assert rows[1]['source_cells'][-1]=='原始\n双行记录'
    assert rows[1]['source_line_start']==3 and rows[1]['source_line_end']==4
    block=data[rows[1]['source_offset']:rows[1]['source_byte_end']]
    assert '原始\n双行记录'.encode() in block
    assert __import__('hashlib').sha256(block).hexdigest()==rows[1]['source_record_sha256']


def test_import_analyze_no_fabricated_receive_clock_and_portable_frozen_csv(sample,monkeypatch):
    source,profile,profile_path,_,proof=sample
    before=core.digest(source)
    run=csv_input.ingest('AE-S1-04',source,profile_path,proof)
    raw=core.read_records(run/'raw/records.jsonl')
    assert all(r['receive_monotonic_ns'] is None and r['receive_utc_ns'] is None and r['source_stamp_ns'] is None for r in raw)
    assert raw[0]['native_time_ns']==str(EPOCH)
    assert core.read_json(run/'manifest.initial.yaml')['feedback_kind']=='UNKNOWN'
    rev=pipeline.analyze(run)
    m=core.read_json(rev/'metrics.json')
    assert m['AE-S1-04-M03']['value']==pytest.approx(294/3600)
    assert m['AE-S1-04-M05']['value']==3
    assert m['AE-S1-04-M07']['value'] is None
    assert core.read_json(rev/'quality.json')['status']=='PASS'
    assert set(r['association'] for r in core.read_records(rev/'association.csv'))=={'CSV_NATIVE_COORDINATE_ONLY'}
    assert core.digest(source)==before
    # The archived original is complete, so moving/updating the external export cannot invalidate its old version.
    source.write_text('new export, different version\n')
    assert not core.verify(run)
    assert core.digest(run/'raw/source.original.csv')==before
    (run/'raw/source.original.csv').write_text('changed frozen evidence')
    assert any('CSV frozen original' in e for e in core.verify(run))


@pytest.mark.parametrize('role,column', [('SOURCE_STAMP','source_stamp_ns'),('RECEIVE_MONOTONIC','receive_monotonic_ns')])
def test_only_explicit_clock_role_populates_recorded_clock(sample,role,column):
    sample[1]['clock']['role']=role;rewrite_profile(sample)
    run=csv_input.ingest('AE-S1-04',sample[0],sample[2],sample[4])
    row=core.read_records(run/'raw/records.jsonl')[0]
    assert row[column]==str(EPOCH)
    assert row['receive_utc_ns'] is None
    other='receive_monotonic_ns' if column=='source_stamp_ns' else 'source_stamp_ns'
    assert row[other] is None


def test_missing_optional_value_has_reason_and_boolean_tokens_are_not_truthy(sample):
    source=sample[0]
    data=source.read_bytes().replace(b',20000,off,',b',,off,',1)
    source.write_bytes(data)
    rows,inventory=csv_input.scan(source,sample[1])
    assert rows[0]['temperature'] is None
    assert rows[0]['field_missing_reasons']['temperature']=='NOT_MEASURED_IN_CSV'
    assert rows[0]['load_active'] is False and inventory['status']=='PASS'
    source.write_bytes(data.replace(b',off,',b',False,',1))
    rows,inventory=csv_input.scan(source,sample[1])
    assert inventory['status']=='PARTIAL' and rows[0]['value_valid'] is False
    assert rows[0]['load_active'] is None


@pytest.mark.parametrize('token', ['NaN','inf','bad',''])
def test_bad_required_numbers_are_retained_and_block_analysis(sample,token):
    source=sample[0]
    source.write_bytes(source.read_bytes().replace(b',50000,',(','+token+',').encode(),1))
    refresh_provenance(sample)
    run=csv_input.ingest('AE-S1-04',source,sample[2],sample[4])
    raw=core.read_records(run/'raw/records.jsonl')
    assert len(raw)==4 and raw[0]['source_cells'][1]==token and raw[0]['value_valid'] is False
    rev=pipeline.analyze(run)
    assert core.read_json(rev/'quality.json')['status']=='FAIL'
    assert core.read_json(rev/'metrics.json')=={}
    assert not core.verify(run)


def test_typed_boolean_constant_and_unknown_native_conversion(sample):
    p=sample[1]
    p['fields']['load_active']={'constant':False,'type':'boolean','unit':'bool'}
    csv_input.validate_profile(p)
    rows,inventory=csv_input.scan(sample[0],p)
    assert inventory['status']=='PASS' and all(r['load_active'] is False for r in rows)
    p['fields']['voltage']['native_unit']='unverified_ADC_counts'
    with pytest.raises(ValueError,match='unknown conversion'):csv_input.validate_profile(p)


def test_invalid_csv_report_cannot_hide_failed_quality(sample,monkeypatch):
    source=sample[0];source.write_bytes(source.read_bytes().replace(b',50000,',b',bad,',1));refresh_provenance(sample)
    run=csv_input.ingest('AE-S1-04',source,sample[2],sample[4]);pipeline.analyze(run)
    monkeypatch.setattr(pipeline,'sync_ledgers',lambda:None)
    report=pipeline.report(run)
    assert 'Analysis status: **FAIL**' in (report/'paper.md').read_text()
    assert core.read_json(report/'claim_links.json')['status']=='NOT_EVALUABLE'


@pytest.mark.parametrize('case',['duplicate_header','missing_column','wrong_unit','protected_field','source_kind','unknown_type','nullable_boolean'])
def test_bad_profile_header_or_origin_rejected(sample,case):
    source,profile,path,proof,proof_path=sample
    if case=='duplicate_header':source.write_bytes(source.read_bytes().replace(b'current_mA',b'voltage_mV',1));refresh_provenance(sample)
    if case=='missing_column':profile['fields']['voltage']['column']='nonexistent'
    if case=='wrong_unit':profile['fields']['voltage']['unit']='mV'
    if case=='protected_field':profile['fields']['receive_monotonic_ns']={'constant':'0','type':'integer_string','unit':'ns_string'}
    if case=='source_kind':proof['source_kind']='REAL';proof_path.write_text(__import__('json').dumps(proof))
    if case=='unknown_type':profile['fields']['voltage']['type']='guess'
    if case=='nullable_boolean':profile['fields']['load_active'].update(nullable=True,missing_reason='UNKNOWN')
    rewrite_profile(sample)
    with pytest.raises(ValueError):csv_input.ingest('AE-S1-04',source,path,proof_path)
    assert not list(core.data_root().glob('*/*/manifest.initial.yaml'))


def test_negative_pretrigger_coordinate_is_preserved_without_becoming_source_or_receive_time(sample):
    source=sample[0]
    data=source.read_bytes()
    for i,t in enumerate([-1_000_000_000,0,1_000_000_000,2_000_000_000]):
        data=data.replace(str(EPOCH+i*1_000_000_000).encode(),str(t).encode())
    source.write_bytes(data);refresh_provenance(sample)
    run=csv_input.ingest('AE-S1-04',source,sample[2],sample[4])
    rows=core.read_records(run/'raw/records.jsonl')
    assert rows[0]['native_time_ns']=='-1000000000' and rows[0]['analysis_time_ns']=='0'
    assert rows[0]['source_stamp_ns'] is None
    assert core.read_json(pipeline.analyze(run)/'quality.json')['status']=='PASS'


def test_out_of_order_time_not_sorted_or_rebased(sample):
    source=sample[0]
    source.write_bytes(source.read_bytes().replace(str(EPOCH+2_000_000_000).encode(),str(EPOCH).encode()))
    refresh_provenance(sample)
    run=csv_input.ingest('AE-S1-04',source,sample[2],sample[4])
    rows=core.read_records(run/'raw/records.jsonl')
    assert rows[2]['native_time_ns']==str(EPOCH) and not rows[2]['value_valid']
    assert core.read_json(pipeline.analyze(run)/'quality.json')['status']=='FAIL'


def test_syntax_error_keeps_aborted_original_and_partial_records(sample):
    source=sample[0];source.write_bytes(source.read_bytes()+b'"unterminated,quoted,tail')
    refresh_provenance(sample)
    with pytest.raises(ValueError,match='preserved'):
        csv_input.ingest('AE-S1-04',source,sample[2],sample[4])
    run=next(core.data_root().glob('synthetic/*'))
    assert core.read_json(run/'manifest.final.yaml')['status']=='ABORTED'
    assert core.digest(run/'raw/source.original.csv')==core.digest(source)
    rows=core.read_records(run/'raw/records.jsonl')
    assert len(rows)==5 and rows[-1]['csv_issues'][0]['reason']=='CSV_SYNTAX_ERROR'
    assert not core.verify(run)


def test_time_conversion_exact_and_no_fractional_ns_guessing():
    assert csv_input.native_ns('1800000000.000000001','s')==EPOCH
    assert csv_input.native_ns('-0.25','s')==-250000000
    with pytest.raises(ValueError,match='FRACTIONAL_NANOSECOND'):csv_input.native_ns('0.0000000001','s')
    with pytest.raises(ValueError,match='NONFINITE'):csv_input.native_ns('NaN','s')


def test_device_lfs_and_inspect_provenance_not_upgraded(sample):
    with pytest.raises(ValueError,match='regular local file'):csv_input.scan('/dev/null')
    source=sample[0]
    dest=csv_input.inspect(source)
    assert core.read_json(dest/'inventory.json')['source_kind']=='UNVERIFIED'
    source.write_text('version https://git-lfs.github.com/spec/v1\n')
    with pytest.raises(ValueError,match='LFS'):csv_input.scan(source)
