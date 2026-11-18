import copy
import io
import json
from pathlib import Path
import zipfile

import numpy as np
import pytest

from tools.auv_evidence import core,instrument_npz as n,npz_fixture as fixture,pipeline


def minimal(path,**changes):
    data={'voltage':np.zeros((8,3)),'sample_rate_hz':np.int32(2000),
          'channels':np.array([0,1,2],dtype=np.int16),'start_timestamp':np.float64(1_800_000_000.25)}
    data.update(changes);np.savez_compressed(path,**data)


def test_native_header_bits_and_dtype_shape_inventory(tmp_path):
    path=tmp_path/'looks_REAL_but_unverified.npz';minimal(path)
    arrays,inventory,data=n.scan(path)
    assert inventory['source_kind']=='UNVERIFIED' and inventory['original_adc_sample_rate_hz'] is None
    assert inventory['arrays']['voltage']['shape']==[8,3]
    assert inventory['arrays']['sample_rate_hz']['dtype']=='int32'
    assert inventory['arrays']['start_timestamp']['native_ieee_bytes_hex']==np.float64(1_800_000_000.25).tobytes().hex()
    assert data==path.read_bytes() and 'sample_native_ns' not in arrays


@pytest.mark.parametrize('change',[
    {'channels':np.array([2,1,0])},{'channels':np.array([0,1])},
    {'sample_rate_hz':np.float64(np.nan)},{'sample_rate_hz':np.int32(0)},
    {'voltage':np.zeros((8,4))},{'voltage':np.zeros((0,3))},
    {'voltage':np.ones((8,3),dtype=complex)}])
def test_native_layout_never_silently_reorders_truncates_or_guesses(tmp_path,change):
    path=tmp_path/'bad.npz';minimal(path,**change)
    with pytest.raises(ValueError):n.scan(path)


def test_pickle_payload_never_executes_even_if_in_unused_array(tmp_path):
    marker=tmp_path/'pickle-executed.txt'
    class Trap:
        def __reduce__(self):return (Path.write_text,(marker,'executed'))
    path=tmp_path/'object.npz';minimal(path,unused=np.array([Trap()],dtype=object))
    with pytest.raises(ValueError,match='object arrays'):n.scan(path)
    assert not marker.exists()


def test_false_huge_npy_shape_rejected_before_numpy_allocation(tmp_path,monkeypatch):
    content=io.BytesIO()
    np.lib.format.write_array_header_1_0(content,{'descr':'<f8','fortran_order':False,'shape':(10**12,3)})
    content.write(b'\x00'*24)
    path=tmp_path/'shape.npz'
    with zipfile.ZipFile(path,'w') as archive:archive.writestr('voltage.npy',content.getvalue())
    monkeypatch.setattr(np,'load',lambda *a,**k:pytest.fail('must reject header before np.load'))
    with pytest.raises(ValueError,match='shape/dtype/payload'):n.scan(path)


@pytest.mark.parametrize('name',['../voltage.npy','/voltage.npy','nested/voltage.npy'])
def test_archive_members_cannot_escape_or_be_extracted(tmp_path,name):
    path=tmp_path/'path.npz'
    with zipfile.ZipFile(path,'w') as archive:archive.writestr(name,b'not npy')
    with pytest.raises(ValueError,match='member name'):n.scan(path)


def test_duplicate_zip_and_nonstandard_json_keys_rejected(tmp_path):
    path=tmp_path/'duplicate.npz'
    with pytest.warns(UserWarning):
        with zipfile.ZipFile(path,'w') as archive:
            archive.writestr('voltage.npy',b'a');archive.writestr('voltage.npy',b'b')
    with pytest.raises(ValueError,match='duplicate'):n.scan(path)
    with pytest.raises(ValueError,match='duplicate JSON'):n.strict_json('{"a":1,"a":2}')
    with pytest.raises(ValueError,match='nonfinite'):n.strict_json('{"a":NaN}')


def test_size_limits_and_unfetched_pointer_are_explicit(tmp_path,monkeypatch):
    path=tmp_path/'safe.npz';minimal(path)
    monkeypatch.setattr(n,'MAX_EXPANDED_BYTES',1)
    with pytest.raises(ValueError,match='size limit'):n.scan(path)
    path.write_text('version https://git-lfs.github.com/spec/v1\n')
    with pytest.raises(ValueError,match='LFS pointer'):n.scan(path)


@pytest.mark.parametrize('case',['duplicate_content','canonical_alias','object_array','wrong_sensitivity'])
def test_bundle_negative_conditions_fail_before_any_run(tmp_path,monkeypatch,case):
    b,p,v=fixture.create(tmp_path/case,case)
    monkeypatch.setattr(core,'new_run',lambda *a,**k:pytest.fail('invalid bundle must not allocate a run'))
    with pytest.raises(ValueError):n.ingest('AE-S6-01',b,p,v)


@pytest.mark.parametrize('change',['no_sensitivity','counts_from_resampled','unreviewed_units','constant_reference','float_sample_clock','no_source_proof','source_upgrade'])
def test_explicit_profile_and_source_contract_not_replaced_by_defaults(tmp_path,monkeypatch,change):
    b,p,v=fixture.create(tmp_path/'fixture','extended')
    profile=core.read_json(p);provenance=core.read_json(v)
    if change=='no_sensitivity':profile['parameters']['instrument_profile'].pop('sensitivity_mv_per_ut')
    if change=='counts_from_resampled':profile['acquisitions']['train_a']['sample_processing']='RECORDER_POSSIBLY_RESAMPLED'
    if change=='unreviewed_units':profile['acquisitions']['train_a']['array_fields']['counts_x']['unit']='volts'
    if change=='constant_reference':profile['acquisitions']['train_a']['constants']['reference_x_ut']=0.
    if change=='float_sample_clock':
        array=np.array([1800000000000000001],dtype=np.float64)
        with pytest.raises(ValueError,match='never float'):n.native_value(array,0,'sample_native_ns')
        return
    if change=='no_source_proof':provenance['origin_evidence']=[]
    if change=='source_upgrade':provenance['source_kind']='REAL'
    p.write_text(json.dumps(profile));v.write_text(json.dumps(provenance))
    monkeypatch.setattr(core,'new_run',lambda *a,**k:pytest.fail('invalid provenance/profile must not allocate run'))
    with pytest.raises(ValueError):n.ingest('AE-S6-01',b,p,v)


@pytest.mark.parametrize('field,dtype,value',[
    ('sample_native_ns',np.int64,1800000000000000001),
    ('sample_native_ns','U32','1800000000000000001'),
    ('reference_sample_native_ns',np.int64,1800000000000000001)])
def test_native_nanoseconds_stay_exact(field,dtype,value):
    assert n.native_value(np.array([value],dtype=dtype),0,field)=='1800000000000000001'


def test_actual_recorder_resampling_is_preserved_without_recovering_original_clock(tmp_path):
    producer=fixture.reviewed_recorder();recorder=producer.Recorder(str(tmp_path))
    recorder.start([0,1,2],4000);recorder._start_time=1800000000.25
    input_voltage=np.column_stack([np.arange(256),np.arange(256)*2,np.arange(256)*3])/1000
    recorder.feed(input_voltage)
    path=recorder.stop_and_save([20.,20.,20.])
    arrays,inventory,_=n.scan(path)
    assert arrays['voltage'].shape==(128,3) and inventory['stored_sample_rate_hz']==2000
    assert inventory['original_adc_sample_rate_hz'] is None
    assert 'sample_native_ns' not in arrays and 'raw24' not in arrays


@pytest.mark.parametrize('case',['extended','recorder','storage','clock_mismatch','clock_identity_mismatch','nonfinite_voltage'])
def test_native_replay_pipeline_keeps_origin_raw_and_missing_semantics(tmp_path,monkeypatch,case):
    monkeypatch.setenv('AUV_EVIDENCE_ROOT',str(tmp_path/'evidence'))
    b,p,v=fixture.create(tmp_path/'input','extended' if case=='clock_identity_mismatch' else case)
    if case=='clock_identity_mismatch':
        bundle=core.read_json(b);provenance=core.read_json(v)
        for entry in bundle['entries']:
            if entry['acquisition_id'].startswith('holdout'):
                path=Path(entry['reference_evidence']['path']);witness=core.read_json(path)
                witness['clock_id']='OTHER_HOST_CLOCK_WITH_IDENTICAL_NUMBERS'
                path.write_text(json.dumps(witness));entry['reference_evidence']['sha256']=core.digest(path)
                provenance['source_hashes'][str(path)]=core.digest(path)
        b.write_text(json.dumps(bundle));provenance['source_hashes'][str(b)]=core.digest(b)
        v.write_text(json.dumps(provenance))
    expected=core.read_json(v)['source_hashes'];before={name:core.digest(name) for name in expected}
    run=n.ingest('AE-S6-01',b,p,v);manifest=core.read_json(run/'manifest.initial.yaml')
    assert manifest['source_kind']=='SYNTHETIC' and manifest['processing_mode']=='REPLAY'
    assert manifest['session_id']=='AES__SYNTHETIC_NATIVE_5_ACQUISITIONS_SEED42'
    raw=core.read_records(run/'raw/records.jsonl');inventory=core.read_json(run/'raw/instrument_inventory.json')
    assert len(raw)==912 and all(r['receive_monotonic_ns'] is None and r['receive_utc_ns'] is None for r in raw)
    for source,frozen in inventory['frozen_paths'].items():assert core.digest(run/frozen)==expected[source]
    assert raw[0]['source_offset'] is None and raw[0]['source_record_index']==0
    d=pipeline.analyze(run);quality=core.read_json(d/'quality.json');metrics=core.read_json(d/'metrics.json')
    if case=='nonfinite_voltage':
        assert quality['status']=='FAIL' and metrics=={}
        assert not (d/'calibration_profile.json').exists()
        assert raw[0]['field_missing_reasons']['voltage_x']=='NONFINITE_NATIVE_VOLTAGE_CELL'
        with pytest.raises(ValueError):pipeline.plot(run,'AE-S6-01-F01')
    else:
        assert quality['status']=='PASS'
        summary=core.read_json(d/'magnetic_summary.json')
        assert metrics['AE-S6-01-M03']['value']<.0001  # Header calibration metadata was never applied.
        assert metrics['AE-S6-01-M08']['value'] is None and summary['selected_for_device']=='NOT_SELECTED'
        if case in {'recorder','storage'}:
            assert metrics['AE-S6-01-M02']['value'] is None and metrics['AE-S6-01-M05']['value'] is None
            assert all(r['counts_x'] is None and r['sample_native_ns'] is None and r['source_stamp_ns'] is None for r in raw)
            assert summary['adc_rounding_component_bound_ut'] is None
        elif case in {'clock_mismatch','clock_identity_mismatch'}:
            assert metrics['AE-S6-01-M05']['value'] is None and metrics['AE-S6-01-M06']['value']==0
        else:
            assert raw[0]['sample_native_ns']=='1800000000000000001'
            assert metrics['AE-S6-01-M05']['value']<.0001 and metrics['AE-S6-01-M09']['value']==1
            assert all(r['association']=='NPZ_ARRAY_COORDINATE_ONLY' for r in core.read_records(d/'association.csv'))
    assert all(core.digest(name)==sha for name,sha in before.items())
    assert not core.verify(run)
    # The frozen replay remains verifiable after source files move away.
    for name in expected:Path(name).unlink()
    assert not core.verify(run)


def test_failed_inspection_retains_original_bytes_without_unpickling(tmp_path,monkeypatch):
    monkeypatch.setenv('AUV_EVIDENCE_ROOT',str(tmp_path/'evidence'))
    path=tmp_path/'bad.npz';path.write_bytes(b'not a zip')
    out=n.inspect(path)
    assert core.read_json(out/'inventory.json')['status']=='FAIL'
    assert (out/'source.original.npz').read_bytes()==path.read_bytes()


def test_unsupported_compression_returns_preserved_failed_inspection(tmp_path,monkeypatch):
    monkeypatch.setenv('AUV_EVIDENCE_ROOT',str(tmp_path/'evidence'))
    path=tmp_path/'unsupported.npz';minimal(path)
    data=bytearray(path.read_bytes())
    local=data.index(b'PK\x03\x04');central=data.index(b'PK\x01\x02')
    data[local+8:local+10]=(99).to_bytes(2,'little')
    data[central+10:central+12]=(99).to_bytes(2,'little')
    path.write_bytes(data)
    out=n.inspect(path)
    assert core.read_json(out/'inventory.json')['status']=='FAIL'
    assert (out/'source.original.npz').read_bytes()==data


@pytest.mark.parametrize('change',['borrow_reference_clock','array_reference_identity','alias_magnetic_identity'])
def test_profile_cannot_forge_independent_reference_by_clock_or_identity_alias(tmp_path,change):
    _,p,_=fixture.create(tmp_path/'input','clock_mismatch')
    profile=core.read_json(p)
    for spec in profile['acquisitions'].values():
        if change=='borrow_reference_clock':
            spec['array_fields']['reference_sample_native_ns'].update(input='instrument',key='sample_native_ns')
        elif change=='array_reference_identity':
            spec['constants'].pop('reference_source_id')
            spec['array_fields']['reference_source_id']={'input':'reference','key':'identity','unit':'text'}
        else:spec['constants']['magnetic_source_id']='ALIAS_THAT_LOOKS_INDEPENDENT'
    with pytest.raises(ValueError):n.validate_profile(profile)


def test_native_missing_count_plot_axis_labels_fit_their_panels():
    import matplotlib.pyplot as plt
    from tools.auv_evidence import magnetic_calibration as magnetic
    rows,config=magnetic.fixture()
    for row in rows:
        for a in 'xyz':row['counts_'+a]=None
        row['source_current_a']=None
    rows,_,summary=magnetic.analyze(rows,config)
    fig,_=magnetic.render(rows,config,'AE-S6-01-F01',summary,'SYNTHETIC / REPLAY; device NOT_RUN')
    fig.canvas.draw();renderer=fig.canvas.get_renderer()
    assert all(ax.yaxis.label.get_window_extent(renderer).height<=ax.bbox.height for ax in fig.axes)
    plt.close(fig)
