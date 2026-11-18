import pytest
from tools.auv_evidence.clocks import apply_map,fit_map,segment_pairs


def pairs():
    return [{"device_ns":str(10**18+i*1000+1),"reference_ns":str(2*10**18+i*1001+1),
             "reference_monotonic_ns":str(100+i*1001),"clock_id":"device_A","boot_id":"boot_1"} for i in range(10)]


def test_ot03_drift_offset_without_epoch_precision_loss():
    p=pairs()
    mapping=fit_map(p,pair_error_bound_ns=2)
    assert mapping['drift_ppm']==pytest.approx(1000)
    out=apply_map(str(10**18+5001),mapping,clock_id='device_A',boot_id='boot_1')
    assert out['reference_ns']==str(2*10**18+5006)
    assert out['error_bound_ns']>=2
    with pytest.raises(ValueError):
        apply_map(str(10**18),mapping,clock_id='device_A',boot_id='boot_1')


def test_ot03_boot_reset_utc_jump_segmented():
    p=pairs()
    p[5]['boot_id']='boot_2'
    assert len(segment_pairs(p))==3
    with pytest.raises(ValueError,match='segmented'):
        fit_map(p,pair_error_bound_ns=1)
    p=pairs()
    p[5]['reference_ns']=str(int(p[5]['reference_ns'])+10**9)
    assert len(segment_pairs(p))==3


def test_ot03_uncertainty_and_boot_are_mandatory():
    p=pairs()
    with pytest.raises(ValueError):
        fit_map(p,pair_error_bound_ns=None)
    m=fit_map(p,pair_error_bound_ns=1)
    with pytest.raises(ValueError):
        apply_map(p[0]['device_ns'],m,clock_id='device_A',boot_id='unknown')


@pytest.mark.parametrize('identity',[None,'','unknown','UNKNOWN','UNVERIFIED','None'])
def test_equal_unknown_native_identities_do_not_establish_a_clock_map(identity):
    p=pairs();m=fit_map(p,pair_error_bound_ns=1)
    m.update(clock_id=identity,boot_id=identity)
    with pytest.raises(ValueError,match='known native clock'):
        apply_map(p[0]['device_ns'],m,clock_id=identity,boot_id=identity)
