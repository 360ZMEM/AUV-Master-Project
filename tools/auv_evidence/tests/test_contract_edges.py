import copy
import math

import pytest

from tools.auv_evidence import core,pipeline,stages
from tools.auv_evidence.metrics import deadline_metrics,independent_rmse
from tools.auv_evidence.units import convert,rotate_free_vector


def test_ot01_duplicate_run_never_overwrites(tmp_path,monkeypatch):
    monkeypatch.setenv('AUV_EVIDENCE_ROOT',str(tmp_path))
    monkeypatch.setattr(core,'uid',lambda prefix:prefix+'__fixed')
    run=core.new_run('AE-S3-02')
    sha=core.digest(run/'manifest.initial.yaml')
    with pytest.raises(FileExistsError):
        core.new_run('AE-S3-02')
    assert core.digest(run/'manifest.initial.yaml')==sha


def test_ot01_file_in_place_of_writable_directory(tmp_path,monkeypatch):
    path=tmp_path/'not_directory'
    path.write_text('preserve')
    monkeypatch.setenv('AUV_EVIDENCE_ROOT',str(path))
    with pytest.raises(OSError):
        core.new_run('AE-S3-02')
    assert path.read_text()=='preserve'


def test_ot04_explicit_units_and_frames():
    assert convert(10000,'mW','W')==10
    assert convert(41500,'mC','degC')==41.5
    assert convert(180,'deg','rad')==math.pi
    assert rotate_free_vector((1,2,3),'ENU','NED',transform_version='fixture_identity_origins_v1')==(2,1,-3)
    assert rotate_free_vector((1,2,3),'FLU','FRD',transform_version='fixture_body_v1')==(1,-2,-3)
    with pytest.raises(ValueError):
        convert(1,'PWM','N')
    with pytest.raises(ValueError):
        rotate_free_vector((1,2,3),'ENU','NED',transform_version=None)


def test_ot07_negative_latency_is_not_good_compute():
    with pytest.raises(ValueError):
        deadline_metrics([{'cycle_id':0,'status':'ok','elapsed_ms':-1,'deadline_ms':50}])


def test_ot08_invalid_external_reference():
    assert independent_rmse([1],[0],reference_kind='EXTERNAL_REFERENCE',reference_valid=[False],frame_verified=True)['value'] is None
    assert independent_rmse([1],[0],reference_kind='EXTERNAL_REFERENCE',reference_valid=[True],frame_verified=False)['value'] is None


def test_ot11_saturation_refuses_spectral_claim():
    rows,_,config=stages.fixtures('AE-S2-03')
    rows[5]['saturated']=True
    with pytest.raises(ValueError,match='saturation'):
        stages.analyze('AE-S2-03',rows,config)


def test_ot14_conflicting_duplicate_attempt_is_not_silently_dropped():
    rows,_,config=stages.fixtures('AE-S5-04')
    rows[-1]['outcome']='failure'
    with pytest.raises(ValueError,match='conflicting'):
        stages.analyze('AE-S5-04',rows,config)


@pytest.mark.parametrize('eid',list(stages.CONTRACTS))
def test_ot17_stage_determinism_with_frozen_inputs(eid):
    rows,_,config=stages.fixtures(eid)
    _,a=stages.analyze(eid,copy.deepcopy(rows),copy.deepcopy(config))
    _,b=stages.analyze(eid,copy.deepcopy(rows),copy.deepcopy(config))
    assert a==b
