"""Scope and causal-input checks for the original-method G003 offline harness."""
import ast
import copy
import sys

import pytest

from tools.auv_evidence import core,freshness_chain as f


@pytest.fixture(scope='module')
def cases():return {scenario:f.fixture(scenario) for scenario in f.SCENARIOS}


def test_original_source_bodies_executed_without_ros_import_or_node_initialization(cases):
    assert 'rclpy' not in sys.modules
    rows,c=cases['fresh']
    assert len(rows)==321 and all(r['selected_command_percent']==25 for r in rows)
    assert all(r['declared_pid_stub_calls_this_tick']==1 for r in rows)
    assert c['controller_kernel'].startswith('NOT_EXECUTED') and c['physical_trials']==0
    assert all(r['physical_feedback'] is None for r in rows)
    for executable in c['selected_original_bodies']:
        path=core.ROOT/executable['path'];assert core.digest(path)==executable['source_sha256']
        original=ast.parse(path.read_text(encoding='utf-8'))
        assert any(getattr(n,'name',None)==executable['symbol'] and n.lineno==executable['start_line'] for n in original.body)


@pytest.mark.parametrize('scenario,expected_reason',[
    ('frozen_magnetic','inspection_magnetic_source_stale'),('frozen_navigation','inspection_navigation_source_stale')])
def test_true_old_headers_are_withheld_by_existing_supervisor_while_guard_stays_active(cases,scenario,expected_reason):
    rows,c=cases[scenario];s=f.summarize(rows,c)
    # 0.5 s native timeout, observed on a 10 ms script grid. Existing floating
    # second arithmetic can put the threshold boundary on either adjacent tick.
    assert 500<=s['first_observed_selected_zero_ms']<=510
    assert s['pure_guard_allowed_during_fault']==170
    assert any(r['supervisor_reason']==expected_reason for r in rows)
    held=[r for r in rows if r['fault_active'] and r['selected_command_percent']==0]
    assert held and all(r['controller_mpc_healthy'] is False and r['declared_pid_stub_calls_this_tick']==0 for r in held)
    assert s['independent_physical_stop_ms'] is None


def test_legacy_input_builder_replaces_old_header_time_with_current_ros_coordinate(cases):
    rows,_=cases['frozen_magnetic']
    last=rows[250]
    assert last['magnetic_header_ns']==str(f.ROS_ORIGIN_NS+f.FAULT_NS)
    assert last['legacy_magnetic_input_time_s']==pytest.approx((f.ROS_ORIGIN_NS+250*f.DT_NS)/1e9)
    assert last['legacy_magnetic_input_time_s']==last['legacy_navigation_input_time_s']
    assert last['supervisor_reason']=='inspection_magnetic_source_stale'


@pytest.mark.parametrize('scenario',['frozen_candidate','controller_source_gate'])
def test_candidate_source_age_is_independent_from_a_fresh_receipt(cases,scenario):
    rows,c=cases[scenario];s=f.summarize(rows,c)
    assert 350<=s['first_observed_selected_zero_ms']<=360
    assert rows[200]['controller_problem'] in {'inspection_requested_hold','inspection_setpoint_source_stale'}
    assert rows[200]['controller_mpc_healthy'] is False
    assert rows[200]['arbiter_source']=='SAFETY_FALLBACK'


def test_optional_gates_absent_retains_negative_result_and_full_denominator(cases):
    rows,c=cases['source_gates_absent'];s=f.summarize(rows,c)
    assert s['first_observed_selected_zero_ms'] is None and s['nonzero_selected_during_fault']==170
    assert s['fault_observations']==170 and s['recorded_observations']==s['planned_observations']==321
    assert not any(r['supervisor_executed'] for r in rows)


@pytest.mark.parametrize('scenario',['receipt_restamped_old_measurements','native_sample_time_unknown'])
def test_synthetic_truth_annotations_never_enter_runtime_and_header_gates_cannot_certify_sampling(cases,scenario):
    fresh,_=cases['fresh'];rows,c=cases[scenario]
    assert c['native_sample_annotation_used_by_runtime'] is False
    # All observable runtime input/decisions remain identical, despite the
    # independent annotation changing or being unknown.
    ignored={'independent_synthetic_sample_ns'}
    assert [{k:v for k,v in r.items() if k not in ignored} for r in rows]==[{k:v for k,v in r.items() if k not in ignored} for r in fresh]
    assert all(r['selected_command_percent']==25 for r in rows)
    assert rows[250]['independent_synthetic_sample_ns']!=fresh[250]['independent_synthetic_sample_ns']


def test_bridge_rejects_a_fresh_adversarial_pid_even_if_it_ignores_supervisor_hold(cases):
    rows,c=cases['fresh_pid_ignores_hold'];s=f.summarize(rows,c)
    assert 500<=s['first_observed_selected_zero_ms']<=510
    held=[r for r in rows if r['fault_active'] and r['selected_command_percent']==0]
    assert held and all(r['controller_mpc_percent']==25 and r['controller_mpc_healthy'] for r in held)
    assert all(r['bridge_reason']=='inspection_setpoint_hold' for r in held)
    assert all(r['mpc_command_valid'] is False for r in held)


@pytest.mark.parametrize('scenario,reason',[('supervisor_stops','inspection_setpoint_stale'),('controller_stops','')])
def test_original_keepalive_reevaluates_cached_positive_mpc_when_component_stops(cases,scenario,reason):
    rows,c=cases[scenario];s=f.summarize(rows,c)
    assert 500<=s['first_observed_selected_zero_ms']<=510
    assert rows[200]['controller_mpc_percent']==25
    assert rows[200]['selected_command_percent']==0 and rows[200]['mpc_command_valid'] is False
    assert rows[200]['bridge_reason']==reason
    assert s['recovery_selected_command_percent']==25


@pytest.mark.parametrize('scenario,reason',[
 ('future_magnetic','inspection_magnetic_source_clock_invalid'),('zero_magnetic_stamp','inspection_magnetic_source_clock_invalid'),
 ('covariance_invalid','inspection_covariance_stale'),('budget_latched','inspection_recovery_required')])
def test_invalid_clock_covariance_and_latched_budget_keep_distinct_original_reasons(cases,scenario,reason):
    rows,c=cases[scenario];s=f.summarize(rows,c)
    assert s['first_observed_selected_zero_ms']==0 and s['nonzero_selected_during_fault']==0
    assert rows[100]['supervisor_reason']==reason
    if scenario=='budget_latched':assert s['recovery_selected_command_percent']==0
    else:assert s['recovery_selected_command_percent']==25


@pytest.mark.parametrize('change',['missing','reordered','real_label','physical_feedback'])
def test_no_selected_survivors_or_source_upgrade_in_summary(cases,change):
    original,c=cases['frozen_magnetic'];rows=copy.deepcopy(original)
    if change=='missing':rows.pop(100)
    if change=='reordered':rows[1],rows[2]=rows[2],rows[1]
    if change=='real_label':rows[100]['source_kind']='REAL'
    if change=='physical_feedback':rows[100]['physical_feedback']=0.
    with pytest.raises(ValueError):f.summarize(rows,c)
