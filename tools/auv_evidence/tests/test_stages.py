import copy
import math

import pytest

from tools.auv_evidence import core, pipeline, stages


@pytest.mark.parametrize("eid", list(stages.CONTRACTS))
def test_stage_contract_and_actual_analyze(eid, tmp_path, monkeypatch):
    monkeypatch.setenv("AUV_EVIDENCE_ROOT",str(tmp_path))
    run = pipeline.create_fixture(eid,"default",42)
    rev = pipeline.analyze(run)
    assert core.read_json(rev/"quality.json")["status"]=="PASS"
    assert core.read_json(rev/"metrics.json")
    assert not core.verify(run)


def numbers(eid, scenario="default"):
    rows,_,config = stages.fixtures(eid,scenario)
    return stages.analyze(eid,rows,config)


def test_protocol_manual_golden_corrupt_and_truncated():
    rows,m = numbers("AE-S0-02")
    assert rows[0]["main_motor_rpm"]==120
    assert [r["parse_valid"] for r in rows]==[True,False,False]
    assert m["M01"]["value"]==1/3 and m["M02"]["value"]==2
    assert m["M03"]["value"] is None


def test_stop_decay_does_not_equal_command_zero():
    _,m = numbers("AE-S1-03")
    assert m["M02"]["value"]==0
    assert m["M03"]["value"]==4000
    _,m = numbers("AE-S1-03","no_feedback")
    assert m["M03"]["value"] is None


def test_mapping_echo_is_not_measurement():
    _,m = numbers("AE-S1-01","no_feedback")
    assert m["M01"]["value"] is None and m["M02"]["value"] is None
    _,m = numbers("AE-S1-01")
    assert m["M01"]["value"]==0 and m["M02"]["value"]==1


def test_allocation_and_power_known_values():
    _,m = numbers("AE-S2-01")
    assert m["M01"]["value"]==0 and m["M02"]["value"]==1/3
    assert m["M03"]["value"] is None
    _,m = numbers("AE-S2-02")
    assert m["M01"]["value"]==pytest.approx((99+97+98)/3600)
    assert m["M02"]["value"]==2


def test_clock_map_latency_and_negative_rejection():
    rows,_,config = stages.fixtures("AE-S3-01")
    _,m = stages.analyze("AE-S3-01",rows,config)
    assert m["M01"]["value"]==.75 and m["M02"]["value"]==2
    rows[0]["map_offset_ns"]="20000000"
    result,_ = stages.analyze("AE-S3-01",rows,config)
    assert result[0]["latency_ms"] is None and result[0]["association_reason"]=="NEGATIVE_LATENCY"


def test_reference_and_frame_guards():
    rows,m = numbers("AE-S4-02")
    assert m["M01"]["value"]==pytest.approx(.2)
    assert m["M02"]["value"] is None
    rows[0]["frame"]="NED"
    with pytest.raises(ValueError):
        stages.analyze("AE-S4-02",rows,{})


def test_task_full_track_and_attempt_denominator():
    _,m = numbers("AE-S5-01")
    assert m["M01"]["value"]==pytest.approx(.2) and m["M01"]["denominator"]==7
    _,m = numbers("AE-S5-04")
    assert m["M01"]["value"]==.4 and m["M01"]["denominator"]==5
    assert m["M01"]["duplicate_records"]==1
    assert m["M01"]["all_outcomes"]=={"success":2,"failure":1,"aborted":1,"invalid":1}


def test_fwhm_reuses_real_algorithm_without_unqualified_burial():
    _,m = numbers("AE-S6-02")
    assert m["M01"]["value"]==pytest.approx(0,abs=.001)
    assert m["M02"]["value"]==pytest.approx(2,abs=.001)
    assert m["M03"]["value"]==pytest.approx(1,abs=.001)
    assert m["M04"]["value"] is None


@pytest.mark.parametrize("scenario",["one_sided","broken_leg","wrong_model"])
def test_fwhm_negative_geometry(scenario):
    _,m = numbers("AE-S6-02",scenario)
    assert m["M03"]["value"] is None


def test_absolute_outputs_withdraw_independently():
    rows,m = numbers("AE-S6-05")
    assert [r["axis_depth"] for r in rows]==[None,2,None,None]
    assert all(r["cover"] is None for r in rows)
    assert m["M01"]["value"]==.25 and m["M02"]["value"]==0
    assert m["M03"]["value"] is None


def test_water_checklist_never_auto_signs():
    _,m = numbers("AE-S4-01")
    assert m["M01"]["value"]==0 and m["M02"]["value"] is None


def test_ot11_known_spectrum_and_changed_rate_rejected():
    rows,m = numbers("AE-S2-03")
    assert m["M01"]["value"]==pytest.approx(2**.5)
    assert m["M03"]["value"]==pytest.approx(2)
    assert m["M04"]["value"]==pytest.approx(2.5)
    peak=max([r for r in rows if r["psd_off"] is not None],key=lambda r:r["psd_off"])
    assert peak["frequency"]==8
    rows,_,config = stages.fixtures("AE-S2-03")
    rows[1]["sample_rate"]=127
    with pytest.raises(ValueError,match="sample rate"):
        stages.analyze("AE-S2-03",rows,config)
    rows,_,config=stages.fixtures("AE-S2-03")
    del rows[1]
    with pytest.raises(ValueError,match="gap"):
        stages.analyze("AE-S2-03",rows,config)


def test_jetson_fixture_units_and_missing_fields():
    rows,m=numbers("AE-S3-04")
    assert m["M01"]["value"]==45
    assert m["M02"]["value"]==pytest.approx(24/3600)
    assert rows[0]["gpu_frequency"]==300
    assert rows[1]["gpu_frequency"] is None and rows[2]["gpu_frequency"] is None
    assert m["M03"]["causal_claim"].startswith("NONE")
