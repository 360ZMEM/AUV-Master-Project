"""File-only G003 observations of original callback bodies and pure cores.

No ROS module/node, executor, socket or transport is constructed. Partial AST
classes retain original selected method bodies; ancestors, clocks, messages,
publishers and wiring are explicit in-memory test doubles. Positive PID output
is declared test input, not an executed controller or a physical measurement.
"""
from __future__ import annotations

import ast
from collections import deque
import copy
from dataclasses import replace
import math
from pathlib import Path
from types import SimpleNamespace as NS

import numpy as np

from . import core
from .safety import AutonomyGuard,CommandArbiter,pc
from common import protocol as wire
from common.enums import ArbiterMode,ArbiterSource,WorkInstruction

BASE='brain_linux/src/'
LEGACY=BASE+'auv_control/auv_decision_ros/cable_tracking_node.py'
SUPERVISOR=BASE+'auv_cable_tracking_v2/auv_cable_tracking_v2/inspection_setpoint_supervisor_node.py'
CONTROLLER=BASE+'auv_cable_tracking_v2/auv_cable_tracking_v2/inspection_controller_node.py'
BRIDGE=BASE+'auv_cable_tracking_v2/auv_cable_tracking_v2/inspection_bridge_node.py'
BASE_CONTROLLER=BASE+'auv_controller/auv_controller/auv_controller_node.py'
V2=BASE+'auv_cable_tracking_v2/auv_cable_tracking_v2/cable_tracking_v2_node.py'
BASE_BRIDGE=BASE+'auv_bridge/auv_bridge/bridge_node.py'
SELECTIONS={
 LEGACY:{None:['_yaw_from_odom'],'CableTrackingNode':['_on_odom','_on_magnetic','_build_inputs']},
 SUPERVISOR:{None:['finite_navigation','finite_magnetic','finite_covariance'],'SetpointAuthority':None,'InspectionSetpointSupervisorNode':['_on_tick']},
 BASE_CONTROLLER:{'AUVControllerNode':['_publish_zero_effort_hold']},
 CONTROLLER:{None:['navigation_finite'],'InspectionControllerNode':['_inspection_input_problem','_on_timer']},
 BASE_BRIDGE:{'AUVBridgeNode':['_header_stamp_to_seconds','_on_mpc_cmd']},
 BRIDGE:{'InspectionBridgeNode':['_on_budget_alarm','_budget_problem','_setpoint_problem','_inspection_authority_problem','_guard_autonomous_decision','_publish_arbiter_decision','_on_command_keepalive']},
}
SOURCE_FILES=tuple(SELECTIONS)+(V2,BASE+'auv_bridge/auv_bridge/arbiter.py',BASE+'auv_bridge/auv_bridge/autonomy_guard.py',
 'common/__init__.py','common/protocol_debug.py',BASE+'auv_bridge/auv_bridge/__init__.py',
 'common/protocol.py','common/enums.py','common/physics.py',BASE+'auv_interfaces/msg/Setpoint.msg',BASE+'auv_interfaces/msg/MpcCmd.msg',
 BASE+'auv_cable_tracking_v2/launch/inspection_two_rate_nodes.launch.py',BASE+'auv_cable_tracking_v2/config/inspection_bridge_passive.yaml')
SCENARIOS=('fresh','frozen_magnetic','frozen_navigation','frozen_candidate','source_gates_absent',
           'controller_source_gate','supervisor_stops','controller_stops','fresh_pid_ignores_hold','future_magnetic','zero_magnetic_stamp','covariance_invalid','budget_latched')
SCENARIOS+=('receipt_restamped_old_measurements','native_sample_time_unknown')
DT_NS=10_000_000
FAULT_NS=1_000_000_000
RECOVERY_NS=2_700_000_000
ROS_ORIGIN_NS=1_000_000_000_000


def header(ns=0):return NS(stamp=NS(sec=ns//10**9,nanosec=ns%10**9),frame_id='world')
def vector():return NS(x=0.,y=0.,z=0.)
def setpoint():
    return NS(header=header(),mode='',bridge_backend='',control_mode_byte=0,target_depth_m=0.,target_heading_rad=0.,
              target_speed_mps=0.,track_cable=False,sine_amplitude=0.,sine_period_s=0.,high_priority=False,note='',target_x_m=0.,target_y_m=0.)
def mpc():
    return NS(header=header(),source='',valid=False,healthy=False,right_fin_deg=0.,top_fin_deg=0.,left_fin_deg=0.,bottom_fin_deg=0.,
              thrust_percent=0.,target_depth_m=0.,work_instruction=0,note='')
def navigation(ns):
    return NS(header=header(ns),pose=NS(pose=NS(position=NS(x=0.,y=0.,z=-10.),orientation=NS(x=0.,y=0.,z=0.,w=1.))),
              twist=NS(twist=NS(linear=vector(),angular=vector())))
def magnetic(ns):return NS(header=header(ns),magnetic_field=NS(x=1e-7,y=2e-7,z=3e-7))


class Clock:
    def __init__(self):self.elapsed_ns=0
    def monotonic(self):return 50.+self.elapsed_ns/1e9
    def time(self):return (ROS_ORIGIN_NS+self.elapsed_ns)/1e9
    def now(self):return NS(nanoseconds=ROS_ORIGIN_NS+self.elapsed_ns,to_msg=lambda:header(ROS_ORIGIN_NS+self.elapsed_ns).stamp)


class MemoryPublisher:
    def __init__(self):self.last=None;self.count=0
    def publish(self,message):self.last=copy.deepcopy(message);self.count+=1


def positive_pid_input(node):
    """Declared adversarial/healthy command input; no PID/MPC control law."""
    node.test_pid_calls+=1;message=mpc();message.header.stamp=node.get_clock().now().to_msg()
    message.source='DECLARED_SYNTHETIC_PID_INPUT';message.valid=True;message.healthy=True;message.thrust_percent=25.
    message.target_depth_m=10.;node._mpc_cmd_pub.publish(message)


def load_original_bodies(clock):
    """Compile exact selected nodes, never the ROS module import/constructor."""
    scope={'math':math,'time':clock,'np':np,'Any':object,'replace':replace,
           'Setpoint':setpoint,'MpcCmd':mpc,'Twist':lambda:NS(linear=vector(),angular=vector()),
           'String':lambda **kw:NS(**kw),'Bool':lambda **kw:NS(**kw),'Node':type('NoRosNode',(),{}),
           'ArbiterMode':ArbiterMode,'ArbiterSource':ArbiterSource,'WorkInstruction':WorkInstruction}
    scope.update({name:getattr(wire,name) for name in dir(wire) if name.startswith('KEY_')})
    executed=[]
    for relative,selection in SELECTIONS.items():
        source=(core.ROOT/relative).read_text(encoding='utf-8');tree=ast.parse(source);selected=[]
        for owner,names in selection.items():
            if owner is None:
                for name in names:
                    matches=[n for n in tree.body if isinstance(n,ast.FunctionDef) and n.name==name]
                    if len(matches)!=1:raise ValueError('original function no longer unique: '+name)
                    selected.append(matches[0])
            else:
                matches=[n for n in tree.body if isinstance(n,ast.ClassDef) and n.name==owner]
                if len(matches)!=1:raise ValueError('original class no longer unique: '+owner)
                original=matches[0];node=copy.deepcopy(original)
                if names is not None:
                    node.body=[n for n in original.body if isinstance(n,ast.FunctionDef) and n.name in names]
                    if {n.name for n in node.body}!=set(names):raise ValueError('original methods missing: '+owner)
                    # Selected ancestor implementations are compiled as standalone
                    # partial classes, not imports of their ROS inheritance tree.
                    if owner in {'AUVControllerNode','AUVBridgeNode'}:node.bases=[]
                selected.append(node)
            for n in selected[-(len(names) if owner is None else 1):]:
                executed.append({'path':relative,'symbol':n.name,'source_sha256':core.digest(core.ROOT/relative),
                                 'start_line':n.lineno,'end_line':n.end_lineno,'selected_ast':ast.dump(n,include_attributes=False)})
        module=ast.Module(body=[ast.ImportFrom(module='__future__',names=[ast.alias(name='annotations')],level=0),*selected],type_ignores=[])
        exec(compile(ast.fix_missing_locations(module),str(core.ROOT/relative),'exec'),scope)
        if relative==BASE_CONTROLLER:scope['AUVControllerNode']._on_timer=positive_pid_input
        if relative==BASE_BRIDGE:
            base=scope['AUVBridgeNode']
            base._publish_arbiter_decision=lambda self,decision,**kw:setattr(self,'captured_decision',copy.deepcopy(decision))
            base._publish_arbiter_status=lambda self,**kw:None
            base._on_command_keepalive=lambda self:self._publish_arbiter_decision(self.last_arbiter_decision)
            base._refresh_guard_and_fallback=lambda self,**kw:self.declared_guard_decision
    return scope,executed


def fixture(scenario='frozen_magnetic'):
    if scenario not in SCENARIOS:raise ValueError('unknown freshness-chain scenario')
    clock=Clock();scope,executed=load_original_bodies(clock)
    authority=scope['SetpointAuthority']()
    supervisor=scope['InspectionSetpointSupervisorNode']();supervisor.authority=authority
    import threading
    supervisor._authority_lock=threading.Lock();supervisor.get_clock=lambda:clock
    supervisor.pub_setpoint=MemoryPublisher();supervisor.pub_reason=MemoryPublisher()
    controller=scope['InspectionControllerNode']();controller.get_clock=lambda:clock;controller.test_pid_calls=0
    controller._inspection_timeout=1.5;controller._inspection_source_timeout=.35 if scenario=='controller_source_gate' else 0.
    controller.latest_raw_state=None;controller._inspection_last_valid_depth=10.
    controller._active_controller=NS(reset=lambda:None);controller.cmd_pub=MemoryPublisher();controller._mpc_cmd_pub=MemoryPublisher()
    arbiter=CommandArbiter();guard=AutonomyGuard()
    bridge=scope['InspectionBridgeNode']();bridge.get_clock=lambda:clock
    bridge.command_arbiter=arbiter;bridge.autonomy_guard=guard;bridge.arbiter_enabled=True
    bridge._budget_timeout_s=1.5;bridge._budget_seen_wall_time_s=float('-inf');bridge._budget_latched=False
    bridge._setpoint_timeout_s=.5;bridge._setpoint_seen_wall_time_s=float('-inf');bridge.latest_setpoint=None
    bridge._operational_command_sequence=0;bridge.pub_inspection_stop_reason=MemoryPublisher();bridge.last_arbiter_decision=None
    legacy=scope['CableTrackingNode']();legacy.get_clock=lambda:clock;legacy.mag_block=deque(maxlen=8);legacy.mag_cfg={'sample_rate_hz':50.}
    legacy._navigation_input_cls=lambda **kwargs:NS(**kwargs);legacy._magnetic_input_cls=lambda **kwargs:NS(**kwargs)
    rows=[]
    for tick in range(321):
        clock.elapsed_ns=tick*DT_NS;now=clock.monotonic();ros_ns=ROS_ORIGIN_NS+clock.elapsed_ns
        fault=FAULT_NS<=clock.elapsed_ns<RECOVERY_NS
        nav_ns=mag_ns=candidate_ns=ros_ns
        # Independent SYNTHETIC annotation only. Never passed to a gate or
        # callback; a fresh header cannot certify the underlying sample age.
        sample_ns=None if scenario=='native_sample_time_unknown' else ros_ns
        if fault:
            frozen=ROS_ORIGIN_NS+FAULT_NS
            if scenario in {'frozen_magnetic','frozen_navigation','source_gates_absent','fresh_pid_ignores_hold','receipt_restamped_old_measurements'}:sample_ns=frozen
            if scenario=='frozen_navigation':nav_ns=frozen
            if scenario in {'frozen_magnetic','source_gates_absent','fresh_pid_ignores_hold'}:mag_ns=frozen
            if scenario in {'frozen_candidate','controller_source_gate'}:candidate_ns=frozen
            if scenario=='future_magnetic':mag_ns=ros_ns+200_000_000
            if scenario=='zero_magnetic_stamp':mag_ns=0
        nav= navigation(nav_ns);mag=magnetic(mag_ns);candidate=setpoint()
        candidate.header=header(candidate_ns);candidate.mode='CABLE_TRACKING';candidate.track_cable=True
        candidate.target_speed_mps=.3;candidate.target_depth_m=10.
        covariance=[0.]*225
        for i in (0,16,48,64,128):covariance[i]=.01
        if fault and scenario=='covariance_invalid':covariance[48]=float('nan')
        budget=bool(fault and scenario=='budget_latched')
        scope['CableTrackingNode']._on_odom(legacy,nav);scope['CableTrackingNode']._on_magnetic(legacy,mag)
        built_nav,built_mag=scope['CableTrackingNode']._build_inputs(legacy)
        authority.update_candidate(candidate,now);authority.update_navigation(nav,now);authority.update_magnetic(mag,now)
        authority.update_covariance(NS(data=covariance),now);authority.update_budget(NS(data=budget),now)
        bridge._on_budget_alarm(NS(data=budget))
        before=supervisor.pub_setpoint.count
        use_supervisor=scenario not in {'source_gates_absent','controller_source_gate'}
        if use_supervisor and not(fault and scenario=='supervisor_stops'):supervisor._on_tick()
        output=(supervisor.pub_setpoint.last if use_supervisor else candidate)
        delivered=supervisor.pub_setpoint.count>before if use_supervisor else True
        if delivered:
            controller.latest_setpoint=copy.deepcopy(output);controller._inspection_setpoint_received=now
            bridge.latest_setpoint=copy.deepcopy(output);bridge._setpoint_seen_wall_time_s=now
        controller._select_state=lambda value=nav:(value,None,None,None)
        controller._inspection_state_received={'filtered':now,'raw':now}
        telemetry={wire.KEY_TOTAL_VOLTAGE_V:50.,wire.KEY_TELEMETRY_FRESHNESS_MS:0.}
        sensor={wire.KEY_CONFIDENCE:1.,wire.KEY_LEAK_LEVEL:0}
        if tick==0:guard.request_activation(sensor_status=sensor,telemetry_status=telemetry)
        gd=guard.refresh(sensor_status=sensor,telemetry_status=telemetry);bridge.declared_guard_decision=gd
        controller.latest_arbiter_status=NS(active_arbiter='AUTONOMOUS',autonomy_allowed=gd.autonomy_allowed)
        arbiter.update_pc_raw_command(pc(),now=clock.time())
        count=controller._mpc_cmd_pub.count;pid_before=controller.test_pid_calls;problem=controller._inspection_input_problem()
        if not(fault and scenario=='controller_stops'):
            if fault and scenario=='fresh_pid_ignores_hold':positive_pid_input(controller)
            else:controller._on_timer()
        mpc_delivered=controller._mpc_cmd_pub.count>count
        if mpc_delivered:bridge._on_mpc_cmd(controller._mpc_cmd_pub.last)
        bridge._on_command_keepalive();decision=bridge.captured_decision
        mpc_out=controller._mpc_cmd_pub.last
        rows.append({'elapsed_ns':str(clock.elapsed_ns),'source_kind':'SYNTHETIC','fault_active':fault,
          'navigation_header_ns':str(nav_ns),'magnetic_header_ns':str(mag_ns),'candidate_header_ns':str(candidate_ns),
          'independent_synthetic_sample_ns':str(sample_ns) if sample_ns is not None else None,
          'covariance_diagonal_f64_le_hex':{str(i):np.float64(covariance[i]).astype('<f8').tobytes().hex() for i in (0,16,48,64,128)},
          'budget_alarm_input':budget,
          'receive_monotonic_ns':str(50_000_000_000+clock.elapsed_ns),'ros_clock_ns':str(ros_ns),
          'legacy_magnetic_input_time_s':built_mag.time_s,'legacy_navigation_input_time_s':built_nav.time_s,
          'supervisor_executed':use_supervisor and not(fault and scenario=='supervisor_stops'),
          'supervisor_reason':supervisor.pub_reason.last.data if use_supervisor and supervisor.pub_reason.last else None,
          'supervisor_output_delivered':delivered,'controller_problem':problem,'controller_mpc_delivered':mpc_delivered,
          'controller_mpc_healthy':mpc_out.healthy if mpc_out else None,'controller_mpc_percent':mpc_out.thrust_percent if mpc_out else None,
          'declared_pid_stub_calls_this_tick':controller.test_pid_calls-pid_before,
          'pure_guard_autonomy_allowed':gd.autonomy_allowed,'bridge_reason':bridge.pub_inspection_stop_reason.last.data,
          'arbiter_source':decision.arbiter_source.value,'mpc_command_valid':decision.mpc_command_valid,
          'selected_command_percent':decision.command_payload[wire.KEY_THRUST],
          'physical_feedback':None,'production_runtime_profile':'UNVERIFIED'})
    return rows,{'scenario':scenario,'source_kind':'SYNTHETIC','sampling_period_ns':str(DT_NS),'fault_window_ns':[str(FAULT_NS),str(RECOVERY_NS)],
      'source_clock_scope':'scripted ROS/time.time same epoch; monotonic has separate declared origin. Not synchronization evidence.',
      'controller_kernel':'NOT_EXECUTED; positive 25 percent is a declared test input; original negative timer/zero-hold body is executed',
      'ros_messages':'IDL-shaped namespace doubles, not native serialized ROS messages','selected_original_bodies':executed,
      'native_sample_annotation_used_by_runtime':False,
      'fault_active_meaning':'scheduled challenge/evaluation window, including the unchanged fresh baseline; not an observed physical fault',
      'algorithm_sample_rate_field':'50 Hz nominal legacy input field only; script message arrivals are 10 ms and no signal-processing/control kernel runs',
      'executed_selected_source_files':list(SELECTIONS),
      'native_pure_or_import_dependency_files':[BASE+'auv_bridge/auv_bridge/'+name for name in ('arbiter.py','autonomy_guard.py','__init__.py')]+[
        'common/'+name for name in ('__init__.py','protocol_debug.py','protocol.py','enums.py','physics.py')],
      'reference_only_files':[name for name in SOURCE_FILES if name not in SELECTIONS and name not in {
        BASE+'auv_bridge/auv_bridge/arbiter.py',BASE+'auv_bridge/auv_bridge/autonomy_guard.py',BASE+'auv_bridge/auv_bridge/__init__.py',
        'common/__init__.py','common/protocol_debug.py','common/protocol.py','common/enums.py','common/physics.py'}],
      'source_hashes':{name:core.digest(core.ROOT/name) for name in SOURCE_FILES},'ros_executor':'NOT_RUN','physical_trials':0,'field_release_authorized':False}


def summarize(rows,contract):
    if len(rows)!=321 or [int(r['elapsed_ns']) for r in rows]!=[i*DT_NS for i in range(321)]:raise ValueError('all scheduled observations required')
    if any(r['source_kind']!='SYNTHETIC' or r['physical_feedback'] is not None for r in rows):raise ValueError('AST fixture is not physical evidence')
    fault=[r for r in rows if FAULT_NS<=int(r['elapsed_ns'])<RECOVERY_NS]
    def first(predicate):
        found=next((r for r in fault if predicate(r)),None)
        return (int(found['elapsed_ns'])-FAULT_NS)/1e6 if found else None
    return {'scenario':contract['scenario'],'planned_observations':321,'recorded_observations':len(rows),'fault_observations':len(fault),
      'first_observed_supervisor_reason_ms':first(lambda r:bool(r['supervisor_reason'])),
      'first_observed_controller_problem_ms':first(lambda r:r['controller_problem'] is not None),
      'first_observed_selected_zero_ms':first(lambda r:r['selected_command_percent']==0),
      'nonzero_selected_during_fault':sum(r['selected_command_percent']!=0 for r in fault),
      'pure_guard_allowed_during_fault':sum(r['pure_guard_autonomy_allowed'] for r in fault),
      'recovery_selected_command_percent':next(r['selected_command_percent'] for r in rows if int(r['elapsed_ns'])==RECOVERY_NS),
      'independent_physical_stop_ms':None,'field_release_authorized':False,
      'scope':'Selected original AST bodies + real pure arbiter/guard only; scripted step observation, not native ROS integration, real scheduling or physical latency'}
