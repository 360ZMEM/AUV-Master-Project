"""Raw -> validation -> metrics -> figures -> reports -> ledger, append-only runs."""
from __future__ import annotations

import json
import re
import shutil
import sys
import time
import uuid
import textwrap
from pathlib import Path

from . import core
from .metrics import safety_metrics, validate
from .safety import CONFIG, fixture as safety_fixture
from . import stages
from .recorder import record_jsonl, interruption_handlers

SUPPORTED = {"AE-S3-02": "safety", **{eid: "stage" for eid in stages.CONTRACTS}}


def raw_path(run):
    if core.read_json(run/'config_snapshot/config.json').get('adapter')=='pcap_frozen_capture':
        return run/'raw/packets.jsonl'
    if core.read_json(run/'config_snapshot/config.json').get('adapter')=='rosbag_observation':
        return run/'raw/bag_messages.jsonl'
    return run / ("raw/safety.jsonl" if core.read_json(run / "manifest.initial.yaml")["experiment_id"] == "AE-S3-02" else "raw/records.jsonl")


def jsonl(path, rows):
    return record_jsonl(path, rows)


def create_fixture(eid, scenario, seed):
    if eid not in SUPPORTED:
        raise ValueError(f"BLOCKED_CODE: no fixture/metric recipe yet for {eid}")
    if eid == "AE-S3-02":
        records, events = safety_fixture(scenario, seed)
        config = {**CONFIG, "scenario": scenario, "seed": seed}
    else:
        records, events, config = stages.fixtures(eid, scenario, seed)
    declared_feedback=records[0]['feedback_kind'] if eid=='AE-S1-02' and records else None
    run = core.new_run(eid, config=config, feedback_kind=declared_feedback)
    manifest = core.read_json(run / "manifest.initial.yaml")
    try:
        if config.get('adapter')=='directed_polyline_observation_v1':
            from .route_following import freeze_sources
            freeze_sources(run,config)
        if eid=='AE-S6-06':
            from .attribution import bind_session,freeze_sources
            bind_session(records,manifest['session_id']);freeze_sources(run,config)
        if eid=='AE-S6-04':
            from .degradation import bind_session,freeze_sources
            bind_session(records,manifest['session_id']);freeze_sources(run,config)
        if eid=='AE-S6-03':
            from .inspection_route import bind_session,freeze_sources
            bind_session(records,manifest['session_id']);freeze_sources(run,config)
        if eid=='AE-S5-02':
            from .baseline import freeze_capabilities
            freeze_capabilities(run)
        if eid=='AE-S6-01':
            from .magnetic_calibration import freeze_sources
            freeze_sources(run,config)
        raw = []
        for index, row in enumerate(records):
            stamp = int(row["t_ns"])
            source = raw_path(run).relative_to(run)
            raw.append({**row, "run_id": run.name, "session_id": manifest["session_id"],
                        "source_id": "production_pure_cores_fixture" if eid=="AE-S3-02" else "analytic_stage_fixture", "host_id": "fixture_host",
                        "boot_id": "fixture_boot_1", "clock_id": "fixture_monotonic",
                        "record_id": str(index), "timestamp_kind": "SYNTHETIC_EXACT_MAPPING",
                        "value_valid": True, "missing_reason": None,
                        "field_missing_reasons": {**row.get('field_missing_reasons', {}), "feedback_value": "NO_PHYSICAL_SENSOR",
                                                  "source_stamp_ns": "NO_PACKET" if eid=="AE-S3-02" and row.get("source_stamp_ns") is None else None},
                        "source_seq": row.get("source_seq", index),
                        "source_stamp_ns": row.get("source_stamp_ns", str(1_700_000_000_000_000_001+stamp)),
                        "receive_monotonic_ns": row.get("receive_monotonic_ns", str(100_000_000_001+stamp)),
                        "receive_utc_ns": row.get("receive_utc_ns", str(1_800_000_000_000_000_001+stamp)),
                        "source_file": str(source), "source_offset": index + 1,
                        "source_kind": "SYNTHETIC", "command_unit": "percent"})
        with interruption_handlers():
            jsonl(raw_path(run), raw)
            jsonl(run / "events.jsonl", events)
        core.finish_run(run)
    except BaseException as exc:
        if not (run / "manifest.final.yaml").exists():
            core.finish_run(run, status="ABORTED", reason=f"{type(exc).__name__}: {exc}")
        raise
    return run


def analyze(run):
    from . import pcap
    if pcap.is_pcap(run):return pcap.analyze(run)
    from . import bags
    if bags.is_bag(run):
        return bags.analyze(run)
    errors = core.verify(run)
    if errors:
        raise ValueError("; ".join(errors))
    manifest = core.read_json(run / "manifest.initial.yaml")
    eid = manifest["experiment_id"]
    if eid not in SUPPORTED:
        raise ValueError(f"BLOCKED_CODE: no metric recipe for {eid}")
    revision = core.revision(run, "derived")
    raw = core.read_records(raw_path(run))
    config=core.read_json(run/'config_snapshot/config.json')
    process_capture=config.get('adapter')=='tegrastats_process_v1'
    csv_mapped=config.get('adapter')=='csv_mapped'
    npz_mapped=config.get('adapter')=='instrument_npz'
    file_coordinate=csv_mapped or npz_mapped
    model_execution=config.get('adapter')=='bounded_existing_guidance_comparison' and manifest['source_kind']=='SIMULATION' and manifest['run_mode']=='offline_guidance_rollout'
    contract=stages.CONTRACTS.get(eid)
    if config.get('adapter')=='directed_polyline_observation_v1':
        from .route_following import FIELDS
        contract=FIELDS
    if config.get('adapter')=='spatial_independent_reference_v1':
        from .spatial_reference import FIELDS
        contract=FIELDS
    rows, quality = validate(raw, manifest, contract,
                             clock_field='analysis_time_ns' if file_coordinate else 'receive_monotonic_ns')
    capture_summary=None
    if process_capture:
        from .tegrastats_capture import analyze_rows
        rows,capture_metrics,capture_summary=analyze_rows(run,rows,config)
        quality['observation_status']=capture_summary['observation_status']
        quality['validity_scope']='common validation checks byte receipt records, not all sensor values or target acceptance'
        quality['clock_scope']=capture_summary['clock_scope']
    if csv_mapped:
        quality['clock_scope']='native file coordinate only; unrecorded receive clocks remain null, no network latency claim'
        quality['csv_inventory']=core.read_json(run/'raw/csv_inventory.json')
    if npz_mapped:
        quality['clock_scope']='stored array/sample-index coordinate only; native source clocks are separate; no inferred receive clock, original fs or hardware loss rate'
        quality['instrument_inventory']=core.read_json(run/'raw/instrument_inventory.json')
    if eid=='AE-S3-05':
        from .overhead import issues
        semantic=issues(rows,config)
        quality['pairing_issues']=semantic
        if semantic:quality['status']='FAIL'
    if eid=='AE-S5-02':
        from .baseline import issues
        semantic=issues(rows,config);quality['comparison_issues']=semantic
        if not (run/'raw/capability_inventory.json').is_file():semantic.append('MISSING_FROZEN_CAPABILITY_SOURCE_INVENTORY')
        if semantic:quality['status']='FAIL'
    if eid=='AE-S6-01':
        from .magnetic_calibration import issues
        semantic=issues(rows,config);quality['magnetic_calibration_issues']=semantic
        if not (run/'raw/source_contract.json').is_file():semantic.append('MISSING_FROZEN_INSTRUMENT_SOURCE_CONTRACT')
        if semantic:quality['status']='FAIL'
    if eid=='AE-S6-03':
        from .inspection_route import issues
        semantic=issues(rows,config);quality['inspection_route_issues']=semantic
        if not (run/'raw/inspection_source_contract.json').is_file():semantic.append('MISSING_FROZEN_INSPECTION_COMPONENT_SOURCES')
        if semantic:quality['status']='FAIL'
    if eid=='AE-S6-04':
        from .degradation import issues
        semantic=issues(rows,config);quality['degradation_issues']=semantic
        if not (run/'raw/degradation_source_contract.json').is_file():semantic.append('MISSING_FULL_V2_FROZEN_SOURCES')
        if semantic:quality['status']='FAIL'
    if eid=='AE-S6-06':
        from .attribution import issues
        semantic=issues(rows,config);quality['attribution_issues']=semantic
        if not (run/'raw/attribution_source_contract.json').is_file():semantic.append('MISSING_FROZEN_ATTRIBUTION_SOURCES')
        if semantic:quality['status']='FAIL'
    if config.get('adapter')=='directed_polyline_observation_v1':
        from .route_following import issues
        semantic=issues(rows,config);quality['route_observation_issues']=semantic
        if not (run/'raw/route_source_contract.json').is_file():semantic.append('MISSING_FROZEN_NATIVE_GEOMETRY_SOURCES')
        if semantic:quality['status']='FAIL'
    magnetic_summary=None
    if eid == "AE-S3-02":
        metrics, responses = safety_metrics(rows, core.read_records(run / "events.jsonl"))
    else:
        responses = []
        if quality["status"] == "PASS":
            if process_capture:
                metrics=capture_metrics
            elif eid=='AE-S6-01':
                from .magnetic_calibration import analyze as analyze_magnetic
                rows,metrics,magnetic_summary=analyze_magnetic(rows,config)
            else:rows, metrics = stages.analyze(eid, rows, core.read_json(run / "config_snapshot/config.json"))
        else:
            metrics = {}
    jsonl(revision / "normalized.jsonl", rows)
    core.write_csv(revision / "normalized.csv", rows)
    core.write_csv(revision / "association.csv", [{"record_id": r["record_id"],
                   "session_id": r["session_id"], "clock_id": r.get("clock_id"),
                   "association": "HOST_READ_COMPLETION_ONLY_NOT_SOURCE_TIME" if process_capture else "PLANNED_POINT_NOT_OBSERVED" if r.get('missing_planned_observation') else "NPZ_ARRAY_COORDINATE_ONLY" if npz_mapped else "CSV_NATIVE_COORDINATE_ONLY" if csv_mapped else "EXACT_SYNTHETIC" if manifest["source_kind"] == "SYNTHETIC" else "LOCAL_RECORD_ONLY",
                   "physical_feedback_association": "UNMATCHED",
                   **({'route_association':'ELIGIBLE' if r['association_valid'] else 'UNMATCHED',
                       'route_exclusion_reason':r['association_reason']} if config.get('adapter')=='directed_polyline_observation_v1' and quality['status']=='PASS' else {}),
                   **({'reference_association':'ELIGIBLE_CONDITIONAL' if r['eligible'] else 'EXCLUDED',
                       'reference_exclusion_reasons':r['reference_exclusion_reasons']} if eid=='AE-S4-03' and quality['status']=='PASS' else {}),
                   **({'reference_orientation_association':'ELIGIBLE_CONDITIONAL' if r['orientation_eligible'] else 'EXCLUDED',
                       'reference_heading_association':'ELIGIBLE_CONDITIONAL' if r['heading_eligible'] else 'EXCLUDED',
                       'orientation_exclusion_reasons':r['orientation_exclusion_reasons'],
                       'heading_exclusion_reasons':r['heading_exclusion_reasons']} if config.get('adapter')=='spatial_independent_reference_v1' and quality['status']=='PASS' else {})} for r in rows])
    core.write_json(revision / "quality.json", quality)
    core.write_json(revision / "metrics.json", {f"{eid}-{key}": value for key,value in metrics.items()})
    if capture_summary is not None:
        core.write_json(revision/'tegrastats_summary.json',capture_summary)
    if config.get('adapter')=='directed_polyline_observation_v1' and quality['status']=='PASS':
        from .route_following import summary
        core.write_json(revision/'route_summary.json',summary(rows,config))
        core.write_json(revision/'planned_samples.json',config['planned_samples'])
    if eid=='AE-S6-03' and quality['status']=='PASS':
        from .inspection_route import summary
        core.write_json(revision/'inspection_summary.json',summary(rows,config))
        core.write_json(revision/'planned_samples.json',config['planned_samples'])
        core.write_csv(revision/'chain_association.csv',[{'sample_id':r['sample_id'],
            'time_s':r['time_s'],'chain_complete':r['chain_complete'],**r['layer_eligible'],
            'exclusions':r['inspection_exclusions']} for r in rows])
    if magnetic_summary is not None:
        core.write_json(revision/'magnetic_summary.json',magnetic_summary)
        core.write_json(revision/'planned_acquisitions.json',config['sessions'])
        core.write_csv(revision/'acquisition_results.csv',magnetic_summary['sessions'])
        core.write_json(revision/'calibration_profile.json',{'calibration_id':magnetic_summary['calibration_id'],
            'profile':magnetic_summary['profile'],'selected_for_device':'NOT_SELECTED','field_release_authorized':False})
    if eid=='AE-S1-02' and quality['status']=='PASS':
        from .actuator_step import summarize
        trials, _ = summarize(rows, config)
        core.write_json(revision/'trial_results.json', trials)
        core.write_csv(revision/'trial_results.csv', trials)
        core.write_json(revision/'planned_trials.json', config['planned_trials'])
    if eid=='AE-S4-03' and quality['status']=='PASS':
        from .external_reference import summary
        core.write_json(revision/'reference_summary.json',summary(rows,metrics,config))
        core.write_json(revision/'planned_samples.json',config['planned_samples'])
    baseline_summary=None
    if eid=='AE-S5-02' and quality['status']=='PASS':
        from .baseline import summarize
        baseline_summary,_=summarize(rows,config)
        core.write_json(revision/'comparison_summary.json',baseline_summary)
        core.write_csv(revision/'attempt_results.csv',baseline_summary['attempts'])
        core.write_json(revision/'pair_results.json',baseline_summary['pairs'])
    degradation_summary=None
    if eid=='AE-S6-04' and quality['status']=='PASS':
        from .degradation import summarize
        degradation_summary,_=summarize(rows,config)
        core.write_json(revision/'degradation_summary.json',degradation_summary)
        core.write_json(revision/'planned_samples.json',config['planned_samples'])
        core.write_csv(revision/'window_results.csv',degradation_summary['windows'])
    attribution_summary=None
    if eid=='AE-S6-06' and quality['status']=='PASS':
        from .attribution import summarize
        attribution_summary,_=summarize(rows,config)
        core.write_json(revision/'attribution_summary.json',attribution_summary)
        core.write_json(revision/'planned_acquisitions.json',config['planned_acquisitions'])
        core.write_json(revision/'executed_calibrations.json',config['executed_calibrations'])
        core.write_csv(revision/'test_results.csv',attribution_summary['test_cases'])
    overhead_summary=None
    if eid=='AE-S3-05' and quality['status']=='PASS':
        from .overhead import summarize,add_log_inventory
        overhead_summary,_=summarize(rows,config)
        if config.get('adapter')=='host_overhead':
            add_log_inventory(run,config,overhead_summary)
        core.write_json(revision/'overhead_summary.json',overhead_summary)
    semantic_table_status=None
    for asset in core.experiment(eid)["assets"]:
        if asset["kind"] == "T":
            if eid=='AE-S0-02':
                from .protocol_table import from_generic
                from_generic(run,revision,rows)
                continue
            from .semantic_tables import write_table,extra_metadata
            semantic_table_status=write_table(run,revision,eid,rows)
            if semantic_table_status is not None:continue
            if eid=='AE-S6-06' and attribution_summary is None:continue
            if eid=='AE-S6-04' and degradation_summary is None:continue
            if eid=='AE-S3-05' and overhead_summary is None:continue
            if eid=='AE-S5-02' and baseline_summary is None:continue
            if eid=='AE-S5-02':
                from .baseline import capability_table
                table_rows=capability_table(run)
            else:table_rows=attribution_summary['groups'] if attribution_summary else degradation_summary['windows'] if degradation_summary else overhead_summary['modes'] if overhead_summary else rows
            core.write_csv(revision / f"{asset['id']}.csv", table_rows)
            core.write_json(revision / f"{asset['id']}.json", {"asset_id":asset["id"], "source_kind":manifest["source_kind"],
                "title":asset["title"], "run_id":run.name, "session_id":manifest["session_id"], "raw_sha256":core.digest(raw_path(run)),
                "columns":list(table_rows[0]) if table_rows else [], "artifact_status":"GENERATED", "limitation":"repository source capability/responsibility evidence only; no hardware/firmware capability or algorithm innovation inferred; performance separate in comparison_summary" if eid=='AE-S5-02' else "paired recorder configuration summary; local workload only, target NOT_RUN" if overhead_summary else "normalized file records; source/processing as manifest; not a field inspection or human signoff" if csv_mapped else "analytic fixture table; not a field inspection or human signoff",
                **({'table_evidence_kind':'REPOSITORY_SOURCE_AUDIT_NOT_HARDWARE'} if eid=='AE-S5-02' else {}),
                **({'table_evidence_kind':'EXECUTED_V2_WINDOW_OUTCOMES_NOT_PHYSICAL',
                    'limitation':'full planned-window synthetic v2 API outcomes; unknown and negative cases retained; no target identity classifier, actual motion or field acceptance'} if eid=='AE-S6-04' else {}),
                **({'table_evidence_kind':'EXISTING_METHOD_PAIRED_SYNTHETIC_FINAL_TEST',
                    'limitation':'all three groups and nine TEST plans retained; native fit/release results, parameter count and unmeasured timing separated; no independent physical method benefit'} if eid=='AE-S6-06' else {}),
                **extra_metadata(eid)})
    core.write_csv(revision / "responses.csv", responses,
                   ["condition", "trigger_ns", "detection_delay_ms", "revocation_delay_ms", "zero_command_delay_ms", "physical_stop_delay_ms", "physical_stop_reason"])
    environment=core.snapshot()
    core.archive_sources(revision/'source_snapshot',environment)
    core.write_json(revision / "analysis_manifest.json", {
        "run_id": run.name, "session_id": manifest["session_id"], "source_kind": manifest["source_kind"],
        "created_utc": core.utc(), "command": sys.argv,
        "source_hashes": core.read_json(run / "manifest.final.yaml")["raw_hashes"],
        "events_sha256": core.digest(run / "events.jsonl"),
        "parameters": core.read_json(run / "config_snapshot/config.json"),
        "environment": environment, "exclusion": "All frozen planned samples retained; missing points withdraw full-window metrics" if config.get('adapter')=='directed_polyline_observation_v1' else "analysis_valid=false rows excluded; raw retained",
        "analysis_status": "FAIL" if quality["status"] != "PASS" or semantic_table_status=='FAIL' else "PARTIAL" if semantic_table_status=='PARTIAL' or process_capture or eid=="AE-S3-02" and (metrics["M05"]["value"] or metrics["M06"]["value"]) else "PASS",
        **({'semantic_table_status':semantic_table_status} if semantic_table_status is not None else {}),
        "claim_status": "NOT_EVALUABLE", "claim_scope": "executed existing offline guidance/plant model; local host kernel counters are separate, never target/vehicle safety" if model_execution else "real local host counters on separately declared synthetic workload; never target/vehicle safety" if config.get('adapter')=='host_overhead' else "file-only imported observation; source kind/clock as manifest, never physical safety" if file_coordinate else "software fixture only; never physical safety",
        "physical_feedback": "BLOCKED_DATA", "field_release_authorized": False})
    core.seal(run, revision)
    return revision


def plot(run, figure):
    from . import pcap
    if pcap.is_pcap(run):return pcap.plot(run,figure)
    from . import bags
    if bags.is_bag(run):
        return bags.plot(run,figure)
    if core.verify(run):
        raise ValueError("sealed evidence changed")
    manifest = core.read_json(run / "manifest.initial.yaml")
    eid = manifest["experiment_id"]
    spec = core.experiment(eid)
    if figure not in [a["id"] for a in spec["assets"] if a["kind"] == "F"]:
        raise ValueError("figure does not belong to experiment")
    recipe=next(a for a in spec['assets'] if a['id']==figure).get('recipe')
    if eid=='AE-S3-02' and figure not in {'AE-S3-02-F01','AE-S3-02-F02'} and recipe!='safety_age':
        raise ValueError('BLOCKED_CODE: newly planned aspect has no implemented recipe')
    analysis = core.latest(run, "derived", "analysis_manifest.json")
    quality = core.read_json(analysis / "quality.json")
    if quality["status"] != "PASS":
        raise ValueError("BLOCKED_DATA: invalid or empty input; no curve generated")
    if eid != "AE-S3-02":
        return stage_plot(run, figure, analysis)
    revision = core.revision(run, "figures")
    import matplotlib
    matplotlib.use("Agg")
    import matplotlib.pyplot as plt
    import numpy as np
    rows = core.read_records(run / "raw/safety.jsonl")
    t = np.array([int(r["t_ns"]) for r in rows]) / 1e9
    fig, axes = plt.subplots(4, 1, figsize=(10, 8), sharex=True, constrained_layout=True)
    fig.suptitle(f"{figure} | {manifest['source_kind']} / {manifest['processing_mode']}\nFile-only production-core harness; no physical actuation")
    axes[0].plot(t, [r["sample_age_ms"] for r in rows], label="Source sample age (fixture)", ls="-")
    axes[0].plot(t, [r["receive_age_ms"] for r in rows], label="Receive age", ls="--")
    axes[0].set_ylabel("Age (ms)")
    axes[0].legend(loc="upper left", fontsize=9)
    if all(r["sample_age_ms"] is None and r["receive_age_ms"] is None for r in rows):
        axes[0].text(.5,.5,"No valid packet: sample / receive age undefined",ha="center",transform=axes[0].transAxes)
    axes[1].step(t, [int(r["autonomy_allowed"]) for r in rows], where="post", label="Guard permission (software)")
    axes[1].step(t, [int(r["detector_active"]) for r in rows], where="post", label="Detector/fallback", ls="--")
    axes[1].set_ylabel("Boolean")
    axes[1].legend(loc="upper left", fontsize=9)
    axes[2].step(t, [r["command_percent"] for r in rows], where="post", label="Selected thrust command")
    axes[2].set_ylabel("Command (%)")
    axes[2].legend(loc="upper left", fontsize=9)
    axes[3].text(.5, .5, "Actual feedback: NOT OBSERVED\nPhysical stop latency: NOT_EVALUABLE", transform=axes[3].transAxes, ha="center", va="center")
    axes[3].set_ylabel("Feedback")
    axes[3].set_xlabel("Time in fixture (s)")
    for ax in axes:
        ax.grid(alpha=.25)
        for event in core.read_records(run / "events.jsonl"):
            ax.axvline(int(event["t_ns"]) / 1e9, color=".5", ls=":", lw=.8)
    if figure.endswith("F02"):
        plt.close(fig)
        fig, ax = plt.subplots(figsize=(10, 4), constrained_layout=True)
        metrics = core.read_json(analysis / "metrics.json")
        names, values = [], []
        for i, title in enumerate(("Detection", "Revocation", "Zero command", "Physical stop"), 1):
            value = metrics[f"{eid}-M{i:02d}"]["value"]
            names.append(title)
            values.append(value)
            if value is None:
                ax.text(i-1, .1, "NOT\nOBSERVED", va="bottom", ha="center", fontsize=9)
        ax.bar([i for i,v in enumerate(values) if v is not None], [v for v in values if v is not None], hatch="//", fill=False)
        ax.set_xticks(range(4), names)
        ax.set_xlim(-.6,3.6)
        ax.set_ylim(0, max([v for v in values if v is not None] or [1]) * 1.4 + 1)
        ax.set_ylabel("Delay from injected fault (ms)")
        ax.set_title(f"{figure} | {manifest['source_kind']}\nOne fixture fault; no statistical reliability claim")
    elif recipe=='safety_age':
        plt.close(fig)
        fig,ax=plt.subplots(figsize=(10,4),constrained_layout=True)
        ax.plot(t,[r['sample_age_ms'] for r in rows],label='Source sample age')
        ax.plot(t,[r['receive_age_ms'] for r in rows],label='Receive age',ls='--')
        ax.set_title(f"{figure} | {manifest['source_kind']} | sample vs receive freshness")
        ax.set_xlabel('Fixture time (s)')
        ax.set_ylabel('Age (ms)')
        ax.legend()
    # Tick locators also create labels outside view limits, which Axis.draw omits.
    from .rendering import text_bounds
    render_check = text_bounds(fig)
    for ext in ("png", "svg"):
        fig.savefig(revision / f"{figure}.{ext}", dpi=150)
    plt.close(fig)
    environment=core.snapshot()
    core.write_json(revision / f"{figure}.json", {
        "figure_id": figure, "experiment_id": eid, "run_id": run.name,
        "session_id": manifest["session_id"], "source_kind": manifest["source_kind"],
        "processing_mode": manifest["processing_mode"], "created_utc": core.utc(),
        "source_hashes": {"raw/safety.jsonl": core.digest(run / "raw/safety.jsonl"),
                          str((analysis / "metrics.json").relative_to(run)): core.digest(analysis / "metrics.json")},
        "analysis_revision": analysis.name, "columns": list(rows[0]),
        "time_window_ns": [rows[0]["t_ns"], rows[-1]["t_ns"]],"time_window_coordinate":"fixture-relative t_ns; not source_stamp_ns",
        "exclusion": "none; invalid quality refused", "reference": "NONE",
        "units": {"time": "s", "age": "ms", "command": "percent"}, "coordinate_frame": "NOT_APPLICABLE",
        "synchronization": "exact fixture clock, not a real cross-host map",
        "script": "tools/auv_evidence/pipeline.py", "script_sha256": core.digest(Path(__file__)),
        "command": sys.argv, "parameters": core.read_json(run / "config_snapshot/config.json"),
        "allowed_claim": "offline software behavior only", "missing": ["physical feedback", "target timing"],
        "render_check": render_check,"environment":environment,
        "artifact_status": "NEEDS_REVIEW", "human_visual_review": "NOT_RUN"})
    core.archive_sources(revision/'source_snapshot',environment)
    core.seal(run, revision)
    return revision


def stage_plot(run, figure, analysis):
    if figure not in stages.RECIPES:
        raise ValueError(f"BLOCKED_CODE: missing recipe {figure}")
    import matplotlib
    matplotlib.use("Agg")
    import matplotlib.pyplot as plt
    x_column, series = stages.RECIPES[figure]
    rows = core.read_records(analysis / "normalized.jsonl")
    manifest = core.read_json(run / "manifest.initial.yaml")
    if core.read_json(run/'config_snapshot/config.json').get('adapter')=='tegrastats_process_v1':
        from .tegrastats_capture import render
        fig,details=render(rows,core.read_json(run/'config_snapshot/config.json'),figure,manifest['source_kind'])
        return save_stage_figure(run,figure,analysis,rows,manifest,x_column,series,fig,details)
    if core.read_json(run/'config_snapshot/config.json').get('adapter')=='directed_polyline_observation_v1':
        from .route_following import render
        fig,details=render(rows,core.read_json(run/'config_snapshot/config.json'),figure,manifest['source_kind'])
        return save_stage_figure(run,figure,analysis,rows,manifest,x_column,series,fig,details)
    if manifest['experiment_id']=='AE-S6-06':
        from .attribution import render
        fig,details=render(rows,core.read_json(run/'config_snapshot/config.json'),figure,
                           manifest['source_kind']+' / '+manifest['processing_mode'])
        return save_stage_figure(run,figure,analysis,rows,manifest,x_column,series,fig,details)
    if manifest['experiment_id']=='AE-S6-04':
        from .degradation import render
        fig,details=render(rows,core.read_json(run/'config_snapshot/config.json'),figure,
                           manifest['source_kind']+' / '+manifest['processing_mode'])
        return save_stage_figure(run,figure,analysis,rows,manifest,x_column,series,fig,details)
    if manifest['experiment_id']=='AE-S6-03':
        from .inspection_route import render
        fig,details=render(rows,core.read_json(run/'config_snapshot/config.json'),figure,
                           manifest['source_kind']+' / '+manifest['processing_mode'])
        return save_stage_figure(run,figure,analysis,rows,manifest,x_column,series,fig,details)
    if manifest['experiment_id']=='AE-S6-01':
        from .magnetic_calibration import render
        fig,details=render(rows,core.read_json(run/'config_snapshot/config.json'),figure,
            core.read_json(analysis/'magnetic_summary.json'),manifest['source_kind']+' / '+manifest['processing_mode']+'; device/field NOT_RUN')
        details.update(recipe_script='tools/auv_evidence/magnetic_calibration.py',recipe_sha256=core.digest(Path(__file__).with_name('magnetic_calibration.py')))
        return save_stage_figure(run,figure,analysis,rows,manifest,x_column,series,fig,details)
    if manifest['experiment_id']=='AE-S5-02':
        from .baseline import render
        fig,details=render(rows,core.read_json(run/'config_snapshot/config.json'),figure,
                           manifest['source_kind']+'; target NOT_RUN')
        details.update(recipe_script='tools/auv_evidence/baseline.py',recipe_sha256=core.digest(Path(__file__).with_name('baseline.py')))
        return save_stage_figure(run,figure,analysis,rows,manifest,x_column,series,fig,details)
    if manifest['experiment_id']=='AE-S4-03':
        from .external_reference import render
        fig,details=render(rows,core.read_json(run/'config_snapshot/config.json'),figure,
                           manifest['source_kind']+'; field acceptance NOT_RUN')
        recipe='spatial_reference.py' if core.read_json(run/'config_snapshot/config.json').get('adapter')=='spatial_independent_reference_v1' else 'external_reference.py'
        details.update(recipe_script='tools/auv_evidence/'+recipe,
                       recipe_sha256=core.digest(Path(__file__).with_name(recipe)))
        return save_stage_figure(run,figure,analysis,rows,manifest,x_column,series,fig,details)
    if manifest['experiment_id']=='AE-S3-05':
        from .overhead import render
        config=core.read_json(run/'config_snapshot/config.json')
        caption=('REAL host counters | SYNTHETIC workload | target NOT_RUN' if config.get('adapter')=='host_overhead' else 'SYNTHETIC timing fixture; target NOT_RUN')
        fig,details=render(rows,config,figure,caption)
        details.update(recipe_script='tools/auv_evidence/overhead.py',recipe_sha256=core.digest(Path(__file__).with_name('overhead.py')))
        return save_stage_figure(run,figure,analysis,rows,manifest,x_column,series,fig,details)
    if manifest['experiment_id']=='AE-S1-02':
        from .actuator_step import render
        caption=manifest['source_kind']+' / '+manifest['processing_mode']+'; field acceptance NOT_RUN'
        fig,details=render(rows,core.read_json(run/'config_snapshot/config.json'),figure,caption)
        details.update(recipe_script='tools/auv_evidence/actuator_step.py',
                       recipe_sha256=core.digest(Path(__file__).with_name('actuator_step.py')))
        return save_stage_figure(run,figure,analysis,rows,manifest,x_column,series,fig,details)
    x = [r[x_column] for r in rows]
    source_caption='Analytic software fixture; field acceptance NOT_RUN' if manifest['run_mode']=='fixture' else 'Offline file analysis; field acceptance NOT_RUN'
    fig, axes = plt.subplots(len(series), 1, figsize=(10, max(3, 2*len(series))), squeeze=False,
                             sharex=manifest['experiment_id']=='AE-S1-04',
                             constrained_layout=True)
    fig.suptitle(f"{figure} | {manifest['source_kind']} / {manifest['processing_mode']}\n{next(a['title'] for a in core.experiment(manifest['experiment_id'])['assets'] if a['id']==figure)}",
                 fontfamily="DejaVu Sans")
    # Chinese titles are kept in metadata; render ASCII labels to avoid missing glyphs.
    fig._suptitle.set_text(f"{figure} | {manifest['source_kind']} / {manifest['processing_mode']}\n{source_caption}")
    for index, (field, label) in enumerate(series):
        ax = axes[index,0]
        values = [r.get(field) for r in rows]
        if all(v is None for v in values):
            ax.text(.5,.5,"NOT_EVALUABLE: required data/reference absent",ha="center",va="center",transform=ax.transAxes)
        elif manifest['experiment_id']=='AE-S1-04':
            maximum_gap = core.read_json(run/'config_snapshot/config.json')['maximum_gap_s']
            segments = [[]]
            for row in rows:
                if segments[-1] and row[x_column]-segments[-1][-1][x_column]>maximum_gap:
                    segments.append([])
                segments[-1].append(row)
            for segment in segments:
                xs = [r[x_column] for r in segment]
                ys = [float(r[field]) if r.get(field) is not None else float('nan') for r in segment]
                if field=='load_active':
                    ax.step(xs,ys,where='post',marker='o',markersize=3,color='C0')
                else:
                    ax.plot(xs,ys,marker='o',markersize=3,ls='--' if index%2 else '-',color='C0')
        else:
            if "channel" in rows[0]:
                for channel in sorted({r["channel"] for r in rows}):
                    subset=[r for r in rows if r["channel"]==channel]
                    ax.plot([r[x_column] for r in subset],[r.get(field) for r in subset],marker="o",label=f"Channel {channel}")
                ax.legend(fontsize=8)
            elif field in {"transition_allowed","mode_code","source_code","sample_received","queue_dropped","saturated","stream_received","restart_count","association_valid","fallback","miss","takeover","state_code","permission","stop_requested","command","load_active"}:
                ax.step(x,[float(v) if v is not None else float("nan") for v in values],where="post",marker="o",markersize=3,ls="--" if index%2 else "-")
            else:
                ax.plot(x, [float(v) if v is not None else float("nan") for v in values], marker="o", markersize=3,
                        ls="--" if index%2 else "-")
        ax.set_ylabel(textwrap.fill(label,width=27), fontsize=9)
        ax.grid(alpha=.25)
    csv_coordinate=core.read_json(run/'config_snapshot/config.json').get('adapter')=='csv_mapped'
    axes[-1,0].set_xlabel('Native CSV coordinate since first recorded time (s)' if csv_coordinate and x_column=='time_s' else x_column)
    # Recipes that encode distributions or geometry use the corresponding
    # semantic view rather than joining unrelated samples into a time curve.
    eid=manifest["experiment_id"]
    if figure in {"AE-S3-01-F01","AE-S3-01-F02","AE-S3-03-F02","AE-S6-02-F01","AE-S6-02-F02"}:
        plt.close(fig)
        fig,ax=plt.subplots(figsize=(10,4.8),constrained_layout=True)
        fig.suptitle(f"{figure} | {manifest['source_kind']} / {manifest['processing_mode']}\n{source_caption}")
        if figure=="AE-S3-01-F01":
            for i,r in enumerate(rows):
                if r['latency_ms'] is None:
                    ax.text(0,i,"UNMATCHED / CLOCK MAP UNVERIFIED",va='center')
                else:
                    ax.barh(i,r['latency_ms'],height=.5,xerr=r['mapping_uncertainty_ms'],hatch='//',fill=False)
            ax.set_yticks(range(len(rows)),[r['input_id'] for r in rows])
            ax.set_xlabel('Input to acceptance on mapped clock (ms)')
            ax.set_ylabel('Fixture input ID')
        elif figure=="AE-S3-01-F02":
            valid=[r['latency_ms'] for r in rows if r['latency_ms'] is not None]
            ax.hist(valid,bins=5,histtype='step',linewidth=2)
            ax.set_xlabel('Mapped input-to-acceptance latency (ms)')
            ax.set_ylabel('Associated input count')
            ax.text(.02,.95,f'Valid associations {len(valid)}/{len(rows)}; uncertainty in F01',transform=ax.transAxes,va='top')
        elif figure=="AE-S3-03-F02":
            valid=[r['elapsed_ms'] for r in rows if r['elapsed_ms'] is not None]
            ax.hist(valid,bins=[0,20,40,60,80],histtype='step',linewidth=2)
            ax.axvline(rows[0]['deadline_ms'],ls='--',color='black',label='Fixture deadline')
            ax.set_xlabel('Compute latency (ms)')
            ax.set_ylabel('Timed cycles')
            ax.text(.02,.95,f"Planned {len(rows)}; timed {len(valid)}; misses {sum(r['miss'] for r in rows)}\nOne fixture condition; pressure comparison BLOCKED_DATA",transform=ax.transAxes,va='top')
            ax.legend(loc='upper right')
        elif figure=="AE-S6-02-F01":
            ax.plot([r['x'] for r in rows],[r['envelope'] for r in rows],label='Envelope')
            half=rows[0]['half_level']
            if half is not None:
                ax.axhline(half,color='black',ls='--',label='Half height')
            center,width=rows[0]['center'],rows[0]['width']
            if center is not None and width is not None:
                for point,label,style in ((center-width/2,'Left crossing',':'),(center+width/2,'Right crossing','-.'),(center,'Centre','--')):
                    ax.axvline(point,ls=style,label=label)
            ax.set_xlabel('Spatial scan position (m)')
            ax.set_ylabel('Background-corrected envelope (nT)')
            ax.legend(fontsize=9)
        else:
            values=[rows[0]['center'],rows[0]['width'],rows[0]['relative_z'],None]
            labels=['Centre','Width','Relative z','Axis burial depth']
            for i,v in enumerate(values):
                if v is None:
                    ax.text(i,.05,'NOT\nEVALUABLE',ha='center',va='bottom')
                else:
                    ax.bar(i,v,hatch='//',fill=False)
                    ax.text(i,v+.03,f'{v:.3g}',ha='center')
            ax.set_xticks(range(4),labels)
            ax.set_xlim(-.6,3.6)
            ax.set_ylim(0,max([v for v in values if v is not None]or[1])*1.3+.1)
            ax.set_ylabel('Geometry output (m); one fixture scan')
        ax.grid(alpha=.25)
    return save_stage_figure(run,figure,analysis,rows,manifest,x_column,series,fig)


def save_stage_figure(run,figure,analysis,rows,manifest,x_column,series,fig,details=None):
    import matplotlib.pyplot as plt
    from .rendering import text_bounds
    config=core.read_json(run/'config_snapshot/config.json')
    model_execution=config.get('adapter')=='bounded_existing_guidance_comparison' and manifest['source_kind']=='SIMULATION' and manifest['run_mode']=='offline_guidance_rollout'
    export_dpi=(details or {}).get('export_dpi',150)
    if 'export_dpi' in (details or {}):fig.set_dpi(export_dpi)
    render_check = text_bounds(fig)
    dest = core.revision(run, "figures")
    export_formats=(details or {}).get('export_formats',('png','svg'))
    for ext in export_formats:
        fig.savefig(dest / f"{figure}.{ext}", dpi=export_dpi)
    if config.get('adapter') in {'directed_polyline_observation_v1','tegrastats_process_v1','spatial_independent_reference_v1'}:
        (dest/'thesis_plot_style.py').write_bytes((core.ROOT/'tools/thesis_plot_style.py').read_bytes())
    plt.close(fig)
    environment=core.snapshot()
    units=dict(stages.CONTRACTS[manifest['experiment_id']])
    if config.get('adapter')=='directed_polyline_observation_v1':
        from .route_following import FIELDS
        units=dict(FIELDS)
    if config.get('adapter')=='spatial_independent_reference_v1':
        from .spatial_reference import FIELDS
        units=dict(FIELDS)
    units.update((details or {}).get('derived_units',{}))
    if units.get('feedback')=='explicit_feedback_unit':
        units.update(feedback=rows[0]['feedback_unit'],trial_elapsed_s='s',
                     feedback_for_analysis=rows[0]['feedback_unit'] if any(r.get('feedback_for_analysis') is not None for r in rows) else 'NOT_EVALUABLE',
                     steady_feedback=rows[0]['feedback_unit'] if any(r.get('steady_feedback') is not None for r in rows) else 'NOT_EVALUABLE')
    core.write_json(dest / f"{figure}.json", {
        "figure_id":figure,"experiment_id":manifest["experiment_id"],"run_id":run.name,"session_id":manifest["session_id"],
        "source_kind":manifest["source_kind"],"processing_mode":manifest["processing_mode"],
        "source_hashes":{str(raw_path(run).relative_to(run)):core.digest(raw_path(run)),
                         str((analysis/"normalized.jsonl").relative_to(run)):core.digest(analysis/"normalized.jsonl"),
                         str((analysis/"metrics.json").relative_to(run)):core.digest(analysis/"metrics.json")},
        "columns":(details or {}).get('input_columns',[x_column]+[s[0] for s in series]),"time_window_ns":(details or {}).get('analysis_time_window_ns',[rows[0]["t_ns"],rows[-1]["t_ns"]]),
        "time_window_coordinate":"normalized t_ns; native source/receive stamps remain separate raw fields",
        "analysis_revision":analysis.name,"script":"tools/auv_evidence/pipeline.py","script_sha256":core.digest(Path(__file__)),
        "export_formats":list(export_formats),"export_dpi":export_dpi,
        "parameters":core.read_json(run/"config_snapshot/config.json"),"command":sys.argv,
        "units":units,"coordinate_frame":"SCRIPT_LOCAL_XY; ENU/NED not established" if model_execution else "per normalized records; UNVERIFIED otherwise",
        "exclusion":"scientific validity and outcome gates in selection_and_exclusions; failed common validation prevents plotting" if details else "none; failed common validation prevents plotting","reference":"sampled planned model route; not independent navigation truth" if model_execution else "fixture-only; never independent real reference" if manifest['run_mode']=='fixture' else "declared source/profile, reference not independently established by file import",
        "allowed_claim":"executed existing tangent/LOS and shared offline plant; host counters are not target timing or vehicle mission evidence" if model_execution else "software analytic fixture workflow only" if manifest['run_mode']=='fixture' else "file-only normalized-data analysis; origin and clock scope as frozen profile",
        "missing":["real data","target platform","human safety review"] if manifest['run_mode']=='fixture' else ["independent reference verification","target platform","human safety review"],
        "render_check":render_check,"environment":environment,
        "artifact_status":"NEEDS_REVIEW","human_visual_review":"NOT_RUN",
        "selection_and_exclusions":details or {'selection':'all normalized records'}})
    core.archive_sources(dest/'source_snapshot',environment)
    core.seal(run,dest)
    return dest


def report(run, audience="both"):
    from . import pcap
    if pcap.is_pcap(run):return pcap.report(run,audience)
    from . import bags
    if bags.is_bag(run):
        return bags.report(run,audience)
    if core.verify(run):
        raise ValueError("sealed evidence changed")
    manifest = core.read_json(run / "manifest.initial.yaml")
    config=core.read_json(run/'config_snapshot/config.json')
    software_scope = ('file-only production-core fixture' if manifest['experiment_id']=='AE-S3-02' else 'file-only analytic stage fixture') if manifest['run_mode']=='fixture' else 'file-only normalized-data analysis'
    if config.get('adapter')=='tegrastats_process_v1':
        software_scope='bounded own foreground process capture; exact byte/receipt observations only; native sampling clock/count, compute association and target acceptance unverified'
    if manifest['experiment_id']=='AE-S6-06':
        software_scope='executed original constant-factor and affine-width calibration APIs on identical synthetic scans with TRAIN/acceptance HOLDOUT/final TEST isolation; no controller, physical benefit or native timing measurement'
    if manifest['experiment_id']=='AE-S6-04':
        software_scope='executed full original pure v2 perception/guidance API with scripted navigation and separate synthetic scenario annotations; no plant or real transport'
    if core.read_json(run/'config_snapshot/config.json').get('adapter')=='host_overhead':
        software_scope='file-only host recorder microbenchmark on separately declared synthetic workload'
    if core.read_json(run/'config_snapshot/config.json').get('adapter')=='bounded_existing_guidance_comparison' and manifest['source_kind']=='SIMULATION' and manifest['run_mode']=='offline_guidance_rollout':
        software_scope='executed existing offline tangent/LOS guidance and shared plant; simulated states with separate local host kernel counters'
    analysis = core.latest(run, "derived", "analysis_manifest.json")
    analysis_meta=core.read_json(analysis/'analysis_manifest.json')
    quality=core.read_json(analysis/'quality.json')
    metrics = core.read_json(analysis / "metrics.json")
    revision = core.revision(run, "reports")
    figures = []
    from .ledger import pending_asset_status
    for asset in core.experiment(manifest['experiment_id'])['assets']:
        if asset['kind']!='F':
            continue
        paths=sorted((run/'figures').glob('r*/'+asset['id']+'.json'))
        if paths:
            path=paths[-1];sidecar=core.read_json(path)
            figures.append({'id':asset['id'],'path':str(path.relative_to(run)),'status':sidecar['artifact_status']})
        else:
            figures.append({'id':asset['id'],'path':None,'status':pending_asset_status(asset,run,manifest['experiment_id'] in SUPPORTED)})
    eid = manifest['experiment_id']
    gap = {"id": f"{eid}-G002", "kind": "BLOCKED_DATA",
           "discovered_utc": core.utc(), "problem": "No independent measured actuator/motion feedback",
           "fields": ["feedback_value", "feedback_unit", "feedback_kind", "clock_id", "time_mapping_error_ns"],
           "minimum_capture": "same session, before fault through response and recovery; synchronized reference",
           "requires_recapture": True, "requires_human": True,
           "next_command": f"python tools/auv_evidence/ae.py resume --id {manifest['experiment_id']} --dry-run",
           "closure_evidence": "read-only raw feedback + hash + validated clock mapping"}
    if eid != "AE-S3-02":
        gap.update(problem="No verified same-session real input/reference for this experiment",
                   fields=stages.CONTRACTS.get(eid,{}), minimum_capture=core.experiment(eid)["hardware_preconditions"],
                   closure_evidence="read-only real raw + source/clock/unit/reference verification; preserve gaps")
    if eid=='AE-S3-05':
        gap.update(problem='Target Jetson/ROS/GUI recorder workload and thresholds not measured; host file/Agg scope only',
                   minimum_capture='same target workload, minimum independent observer, matched configs/order and full cycle denominator; target profile read-only',
                   closure_evidence='target passive matched recorder study; no power/fan/frequency or control changes')
    if eid=='AE-S5-02':
        gap.update(problem='Original vehicle firmware/capability and matched real task comparison not verified; offline model windows are not vehicle missions',
                   minimum_capture='frozen original/new software and same reviewed firmware, safe autonomous profiles, matched route/environment/inputs/speed policy and ALL planned outcomes/interventions',
                   closure_evidence='read-only source/firmware/config witnesses plus matched real attempt records and declared reference/time scope; no protection-disabling field ablation')
    if eid=='AE-S6-01':
        gap.update(problem='Native instrument originals, verified transfer/AC applicability, independent session reference and total calibration uncertainty remain unverified',
                   minimum_capture='separate canonical training/holdout files with native count/voltage and clock roles, scale/version evidence, source current/frequency, geometry/lever/delay and independent reference bounds',
                   closure_evidence='read-only native originals and witnessed calibration/reference provenance; no device profile activation or field release')
    if eid=='AE-S6-03':
        gap.update(problem='Finite numeric trace only; complete perception, actual PC104/STM32 transport, independent motion/target reference and same-run real inspection NOT_RUN',
                   minimum_capture='one canonical session with raw magnetic/estimate/mission/setpoint, associated request/accept/apply IDs, native clock/boot mapping, independent navigation/target line and all interventions/outcomes',
                   closure_evidence='actual same-run raw records and independent reference/time provenance; no synthetic adapters or predefined route substituted for a vehicle closed loop')
    core.write_json(revision / "gaps.json", [gap])
    core.write_json(revision / "claim_links.json", {"claim_id": f"{manifest['experiment_id']}-C01",
        "status": "NOT_EVALUABLE" if analysis_meta['analysis_status']=='FAIL' else "SUPPORTED", "scope": software_scope+" and evidence workflow; origin/processing remain as manifest",
        "run_id": run.name, "metrics": list(metrics), "figures": figures,
        "physical_safety_claim": "NOT_EVALUABLE"})
    for kind in (["paper", "defense"] if audience == "both" else [audience]):
        lines = [f"# {manifest['experiment_id']} — {kind}", "",
                 f"Run: `{run.name}`; session: `{manifest['session_id']}`.",
                 f"Source: **{manifest['source_kind']}**; processing: {manifest['processing_mode']}; environment: offline_host.",
                 f"Raw capture status: {core.read_json(run/'manifest.final.yaml')['status']}.",
                 f"Analysis status: **{analysis_meta['analysis_status']}**; quality: {quality['status']}; valid rows: {quality.get('valid_rows')}/{quality.get('rows')}.",
                 "No hardware actuation. field_release_authorized=false. Safety review: NOT_REQUESTED.", "",
                 "## Metrics", "", "| ID | Value | Unit | Denominator | Limitation |", "|---|---|---|---|---|"]
        for key,m in metrics.items():
            lines.append(f"| {key} | {m['value']} | {m['unit']} | {m['denominator']} | {m['missing_reason'] or m['threshold_status']} |")
        lines += ["", f"Analysis: `{analysis.relative_to(run)}`; raw checksums: `manifest.final.yaml`.",
                  f"Raw record count: {len(core.read_records(raw_path(run)))}. Time samples are not independent repeated trials.",
                  ("Local host timing/resource counters are real observations; input payload is separately SYNTHETIC. The observer is in the same process; no independent target/device clock is established." if eid=='AE-S3-05' else "Permission and selected command are software observations; measured physical response is absent." if eid=='AE-S3-02' else
                   "Quantity roles and measurement points are declared in the record contract; this report establishes no independent real measurement."),
                  "Thresholds and windows are frozen analysis configuration; no approved field acceptance is established here.", "",
                  "## Figures", "", *[f"- {f['id']}: `{f['path']}` ({f['status']})" for f in figures], "",
                  "## Claim boundary", "",
                  f"This demonstrates a {software_scope} and evidence workflow. It does not verify ROS scheduling, Jetson timing, PC104 acceptance, physical stop or underwater safety.",
                  "A receive-age check cannot by itself establish source-sample freshness. Frozen-source scenarios may expose continued permission and must remain visible.", "",
                  "## Next capture", "", json.dumps(gap, ensure_ascii=False, indent=2)]
        from .ledger import FORMULAS
        lines += ["", "## Metric definitions", "", FORMULAS.get(eid,"BLOCKED_CODE"),
                  "", "Frozen parameters: `config_snapshot/config.json`; source/config/environment hashes and archived sources: `config_snapshot/`."]
        if eid=='AE-S0-02':
            from .protocol_table import report_lines
            lines += report_lines(analysis)
        from .semantic_tables import report_lines as semantic_report_lines
        lines += semantic_report_lines(analysis,eid)
        if config.get('adapter')=='directed_polyline_observation_v1':
            from .route_following import FORMULA
            lines += ['', '## Directed-polyline observation scope', '', FORMULA,
              'Only existing pure geometry is executed; planned route is not independent navigation truth. No guidance/controller, ROS, transport, target or physical autonomous mission is executed.',
              'Global nearest projection is diagnostic only. Stateful progress association uses frozen task anchors and elapsed-time bounds; missing/invalid/ambiguous observations lose association until an explicit predeclared anchor.',
              'Generator progress/segment annotations never enter projection or eligibility. All planned evaluation points, including manual/hold/abort/missing observations, remain in denominators.',
              json.dumps(core.read_json(analysis/'route_summary.json'),ensure_ascii=False,indent=2) if (analysis/'route_summary.json').is_file() else 'BLOCKED_DATA: common or semantic quality failed; no route metrics inferred.']
        if kind == "defense":
            narrative=("这张图展示同一离线夹具内的失效、软件权限和命令变化。最下层留空表示没有独立执行反馈，因此只能说明软件行为，不能说明艇体已经停止。" if eid=='AE-S3-02' else
                       "这张图按本run的原始来源、测点、单位和分析窗口展示数据；文件导入不增加独立试次，缺测与未核实的实物结论继续保留。")
            lines += ["", "口述稿："+narrative+"完整数据与指标在同一 run 的 raw、derived 和 sidecar 中。"]
        if eid=='AE-S1-02' and (analysis/'trial_results.json').is_file():
            trials=core.read_json(analysis/'trial_results.json')
            eligible=sum(t['steady_feedback'] is not None for t in trials)
            lines += ['', '## Declared trials and measurement roles', '',
                      f'Eligible stable independent-feedback trials: {eligible}/{len(trials)}. Missing and failed attempts remain in this denominator.',
                      f'Full per-trial results, timing brackets, noise/band definitions and exclusion reasons: `{analysis.relative_to(run)}/trial_results.json` and `.csv`.',
                      'M02 is the first observed 10% crossing, not pure actuator dead time. Rise and settling remain sampled observations within the declared window.',
                      'M05/M06 are sampled onset brackets. M07 uses only matched amplitudes with all planned replicas eligible; incomplete pairs remain listed as excluded.',
                      'Current is electrical data; command echoes and unverified clock domains are not independent motion/force. Numeric replicas are not physical independent trials.']
        if eid=='AE-S6-06':
            lines += ['', '## Paired existing-method and independent final TEST scope', '',
                      'Original calibrate_shape_factor and calibrate_affine_width are fitted on TRAIN; HOLDOUT controls native acceptance only. Final TEST labels do not enter either runtime estimator.',
                      'Both arms share scans, FWHM parameters, baseline/noise declarations and existing shape/release gates. Simulation calibration is explicitly allowed only inside this offline API replay; no production profile is selected.',
                      'The primary effect is withheld unless all nine TEST cases in all three predeclared numerical groups are eligible. Native rejection, missing records and unknown generator references remain in full denominators.',
                      'Parameter counts (one versus two) are a model complexity fact, not measured execution cost. Kernel counters, controller performance and independent physical trials are NOT_RUN.',
                      f'Full planned identities, native fits, per-TEST failures and group table: `{analysis.relative_to(run)}/attribution_summary.json`, `executed_calibrations.json`, `test_results.csv` and registered T01.']
        if eid=='AE-S6-04':
            lines += ['', '## Degradation and annotation scope', '',
                      'The full existing pure AuvMagTrackingPipelineV2.step_with_guidance was executed; navigation is a scripted replay including discontinuous repositioning, not a physical or closed-loop trajectory.',
                      'Only navigation and magnetic structures enter the algorithm. Independent scenario annotations are evaluated afterwards; unknown or algorithm-derived labels cannot yield detection/acceptance rates.',
                      'Geometric Track/lateral acceptance does not establish named-target identity or execution permission. Cached acceptance during stale inputs, short loss, false peaks and background changes is retained as a negative result, not repaired by this evidence code.',
                      'M01 counts anomaly detection during named-target absence, not accuracy of an implemented named-target classifier. M02/M03 describe the predeclared scenario contract. Recovery requires initial acquisition, observed withdrawal and the complete planned restoration window.',
                      f'Window outcomes, all missing/unqualified cases and parameters: `{analysis.relative_to(run)}/degradation_summary.json`, `window_results.csv`, and registered T01. Independent actions/motion and physical recovery remain NOT_RUN.']
        if eid=='AE-S3-05':
            lines += ['', '## Recorder comparison scope', '',
                      f'Per-arm and paired results: `{analysis.relative_to(run)}/overhead_summary.json`; registered T01 is the configuration/mode summary.',
                      'Response = completion minus declared schedule; it includes scheduling lateness. Independent minimum observation is common to every mode and remains in RAM during timing.',
                      'CPU is process time. RSS is sampled process growth in MiB in a warmed shared process, not exclusive allocation. OS write_bytes is not a power/disk-throughput certification.',
                      'Preview import/initial draw is recorded separately; the minimal arm also retains the warmed preview allocation. Full Qt/ROS/video/Jetson workload and target configuration selection remain NOT_RUN.',
                      'Missing/failed cycles remain in full planned denominators; resource/latency differences require complete matched arms. Counter resolution is not metrological accuracy.']
        if eid=='AE-S4-03' and (analysis/'reference_summary.json').is_file():
            reference=core.read_json(analysis/'reference_summary.json')
            lines += ['', '## Independent reference comparison scope', '',
                      f"Eligible points: {reference['eligible_samples']}/{reference['planned_samples']}; all planned points and adjacent-interval duration remain in coverage denominators.",
                      f"Full exclusions, calibration, intervals and bounds: `{analysis.relative_to(run)}/reference_summary.json`.",
                      ('Spatial body-origin ENU position and SO(3) attitude; horizontal and yaw meanings preserved. Position/attitude/yaw have separate coverage. Vertical ENU is not depth below a verified water surface; velocity accuracy NOT_RUN.' if config.get('adapter')=='spatial_independent_reference_v1' else 'Horizontal body-origin ENU and wrapped yaw only; no depth/3D/velocity accuracy claim. Reference sensor pose uses a separately frozen frame, yaw and lever calibration; no fit to evaluated navigation.'),
                      ('Independent reference attitude alone enters the original 3D lever helper. Proper rotation matrices, full sensor-position covariance, origin/frame identity and separate calibration are required. Near-vertical or insufficiently bounded yaw remains null; position/attitude can remain evaluable.' if config.get('adapter')=='spatial_independent_reference_v1' else 'No interpolation/extrapolation; mapped association time error and declared speed/yaw bounds enter the comparison uncertainty. Position covariance is sensor-only; comparison bounds are not estimator confidence intervals.'),
                      'No interpolation/extrapolation or evaluated-track fitting. Declared reference/calibration/lever/time bounds are separate from sensor-only covariance and are not estimator confidence intervals.',
                      'Independence, calibration and clocks are explicit provenance conditions, not facts established by matching curves. Synthetic reference is only an algorithm fixture; actual external apparatus, calibration and field accuracy remain NOT_RUN.']
            if config.get('adapter')=='spatial_independent_reference_v1':
                lines += [f"Separate quantity counts: position {reference['eligible_samples']}, attitude {reference['orientation_eligible_samples']}, yaw {reference['heading_eligible_samples']}, each out of {reference['planned_samples']} frozen planned points.",
                          'Missing reference position/covariance only withholds position; independently qualified reference attitude can remain evaluable. All per-quantity exclusions and intervals remain in reference_summary.json.']
        if eid=='AE-S5-02' and (analysis/'comparison_summary.json').is_file():
            comparison=core.read_json(analysis/'comparison_summary.json')
            lines += ['', '## Capability and matched-comparison scope', '',
                      f"Condition-matched pairs: {comparison['condition_matched_pairs']}/{comparison['planned_pairs']}; complete error/control/timing pairs: {comparison['performance_pairs']}.",
                      f"Full plan, outcomes, missing attempts, intervention and duplicate-copy counts: `{analysis.relative_to(run)}/comparison_summary.json`.",
                      'T01 is a repository source capability/responsibility audit with frozen files, not a device capability certificate. Original firmware/PID/allocation placement remains UNVERIFIED.',
                      'Manual/autonomous, unsafe, different plant/firmware/route/environment/initial state/inputs/speed/period/measurement profiles are not algorithm performance matches.',
                      'Documented unassisted success uses every condition-matched planned attempt, including failure/abort/invalid/missing. Missing is not silently relabeled as observed failure. Conditional error/control/timing pairs have separate denominators; full-window failures remain included.',
                      'Numeric/kinematic completion is only the declared offline window, not vehicle mission completion. Route error is to sampled planned-path points, not independent navigation truth. Timing is the declared kernel/host scope, not target real-time certification. No method or firmware is selected for the vehicle.']
        if eid=='AE-S6-03' and (analysis/'inspection_summary.json').is_file():
            inspection=core.read_json(analysis/'inspection_summary.json')
            lines += ['', '## Same-session finite inspection trace scope', '',
                      f"Recorded samples: {inspection['recorded_samples']}/{inspection['planned_samples']}; frozen core Track window: {inspection['core_window_s']} s.",
                      f"Per-layer denominators/exclusions: `{analysis.relative_to(run)}/inspection_summary.json` and `chain_association.csv`.",
                      'Existing vendor detector/state/correction are executed. Qualified geometry, bridge/PC104/STM32 and kinematic motion are explicitly synthetic fixture adapters; complete v2 perception and actual transport NOT_RUN.',
                      'M07 is the declared numeric trace contract/model outcome only. Associated records do not prove causality; native model timestamps do not establish hardware latency. M11 physical mission result is always null.',
                      'Cross-track requires the independent declared model target throughout the entire frozen core window. Sample-occupied cells do not prove continuous spatial coverage.',
                      'Missing samples, broken IDs, mixed sessions/source grades, missing execution links, unmapped clocks, preset routes and interventions cannot certify an autonomous inspection. Human safety review and real same-run navigation/target/video remain NOT_RUN.']
        if eid=='AE-S6-01' and (analysis/'magnetic_summary.json').is_file():
            magnetic=core.read_json(analysis/'magnetic_summary.json')
            lines += ['', '## Magnetic calibration and holdout scope', '',
                      f"Training/holdout plan, all session denominators and exclusions: `{analysis.relative_to(run)}/magnetic_summary.json`.",
                      f"Training-only calibration ID: {magnetic['calibration_id']}; fit exclusions: {magnetic['fit_reasons']}.",
                      'Scalar norm fitting does not identify vector sign/orientation. A sign-reversed signal may fit the sphere well while independent vector error rejects it.',
                      'M04/M05/M07 condition on complete eligible holdout sessions; M06/M09 retain ALL planned sample/session denominators. Individual time points are not independent experimental trials.',
                      'ADC rounding is one component on native-count rows, not total calibration/model/frame/temperature uncertainty; M08 remains null. Reused library health is not device acceptance.',
                      'Stored recorder NPZ voltage can be resampled to 2000 Hz; absent original counts or sample clocks cannot be reconstructed. Current synthetic static pose sequences and frequency-independent transfer are software models, not physical rotation or AC calibration evidence.',
                      'No calibration profile is selected, saved into vendor device settings, or activated; field_release_authorized=false. Native import source declarations and independent real reference still require separate evidence.']
            if core.read_json(run/'config_snapshot/config.json').get('adapter')=='instrument_npz':
                lines += ['', 'NPZ originals, all member shapes/dtypes, native float-header bits, bindings and hashed acquisition witnesses are frozen in raw/instrument_inventory.json and raw/originals/. Hashes do not authenticate physical origin.',
                          'Stored array coordinates are not receive times or native ADC counters. Absent counts/source clocks remain null. Header calibration metadata is not automatically applied. Original sample rate before possible recorder resampling is unknown.',
                          'Independent reference arrays require a separate original/witness; exact equal native per-point clocks and zero declared delay are supported. Missing/unequal clocks or nonzero delay withdraw reference eligibility; cross-clock interpolation/correction is not implemented.']
        (revision / f"{kind}.md").write_text("\n".join(lines) + "\n", encoding="utf-8")
    environment=core.snapshot()
    core.archive_sources(revision/'source_snapshot',environment)
    core.write_json(revision / "report_manifest.json", {"run_id": run.name, "analysis": str(analysis.relative_to(run)),
        "analysis_sha256": core.digest(analysis / "analysis_manifest.json"), "figures": figures, "command": sys.argv,
        "software_scope":software_scope,"environment":environment})
    core.seal(run, revision)
    sync_ledgers()
    return revision


def runs():
    return sorted((p.parent for p in core.data_root().glob("*/*/manifest.initial.yaml")),key=lambda r:r.name)


def sync_ledgers():
    """Replace only tool-owned blocks; retain human planning and historical notes."""
    lines = ["| Experiment | Run | Source | Analysis | Files |", "|---|---|---|---|---|"]
    for run in runs():
        m = core.read_json(run / "manifest.initial.yaml")
        status = "NOT_RUN"
        try:
            a = core.latest(run, "derived", "analysis_manifest.json")
            status = core.read_json(a / "analysis_manifest.json")["analysis_status"]
        except ValueError:
            pass
        lines.append(f"| {m['experiment_id']} | {run.name} | {m['source_kind']} | {status} | [{run.name}]({run.relative_to(core.ROOT) if run.is_relative_to(core.ROOT) else run}) |")
    body = "\n".join(lines)
    for name in ("PLAN", "OUTPUT"):
        path = core.ROOT / f"AUV-EVID-S0S6_{name}.md"
        text = path.read_text()
        start, end = "<!-- AE:RUNS:BEGIN -->", "<!-- AE:RUNS:END -->"
        block = f"{start}\n{body}\n{end}"
        if start in text:
            text = re.sub(re.escape(start) + ".*?" + re.escape(end), lambda _:block, text, flags=re.S)
        else:
            text += "\n\n## 本轮运行索引（工具维护）\n\n" + block + "\n"
        replace_ledger(path,text)
    from .ledger import update_cards
    update_cards(runs(),SUPPORTED)


def replace_ledger(path,text):
    temporary = path.with_name(path.name + f".{uuid.uuid4().hex}.ae-tmp")
    temporary.write_text(text, encoding="utf-8")
    # Some shared/mounted workspaces transiently hold a file busy while
    # indexing it. Retain the old ledger until replacement really succeeds.
    for attempt in range(6):
        try:
            temporary.replace(path)
            break
        except OSError as exc:
            if exc.errno not in {16,26} or attempt==5:
                raise
            time.sleep(.05*(attempt+1))


def audit(eid=core.PROJECT):
    reg = core.registry()
    selected = [e for e in reg["experiments"] if eid == core.PROJECT or e["id"] == eid]
    if not selected:
        raise ValueError("unknown ID")
    errors, coverage, gaps = [], [], []
    all_runs = runs()
    for e in selected:
        matching = [r for r in all_runs if core.read_json(r / "manifest.initial.yaml")["experiment_id"] == e["id"]]
        generated = set()
        media_inventories = []
        for run in matching:
            if (run / "manifest.final.yaml").is_file():
                errors.extend(f"{run.name}: {s}" for s in core.verify(run))
            else:
                errors.append(f"{run.name}: missing final manifest")
            from . import media
            media_inventory = media.inventory(run)
            if media_inventory:
                media_inventories.append({'run_id': run.name, 'status': media_inventory['status'],
                    'entries': [{k: entry[k] for k in ('media_id', 'asset_id', 'media_kind', 'source_kind', 'review_status', 'planned_physical_asset_status')}
                                for entry in media_inventory['entries']]})
            for path in (run / "figures").glob("r*/*.json"):
                sidecar = core.read_json(path)
                if sidecar.get("figure_id") not in {a["id"] for a in e["assets"]}:
                    errors.append(f"orphan figure {path}")
                    continue
                generated.add(sidecar["figure_id"])
                for file,sha in sidecar["source_hashes"].items():
                    if not (run / file).is_file() or core.digest(run / file) != sha:
                        errors.append(f"figure source missing/changed {path}:{file}")
            for path in (run / "derived").glob("r*/AE-*-T*.json"):
                sidecar = core.read_json(path)
                if sidecar.get("asset_id") in {a["id"] for a in e["assets"]}:
                    generated.add(sidecar["asset_id"])
                if not path.with_suffix(".csv").is_file():
                    errors.append(f"missing table {path}")
        from .ledger import pending_asset_status
        pending={a['id']:('PLANNED' if any(pending_asset_status(a,r,e['id'] in SUPPORTED)=='PLANNED' for r in matching) else
                          pending_asset_status(a,matching[-1] if matching else None,e['id'] in SUPPORTED)) for a in e['assets'] if a['id'] not in generated}
        gap = {"id": f"{e['id']}-G001", "kind": "BLOCKED_DATA" if e["id"] in SUPPORTED else "BLOCKED_CODE", "priority":e["priority"],
               "experiment": e["id"], "missing": [a["id"] for a in e["assets"] if a["id"] not in generated],
               "minimum_next_step": "implement stage-specific metric/recipe" if e["id"] not in SUPPORTED else
                    "reuse registered raw: analyze/plot pending assets before new capture; physical/reference gap remains separate" if 'PLANNED' in pending.values() else
                    "same-session read-only real capture + reference + human review",
               "pending_reuse_assets":[a for a,state in pending.items() if state=='PLANNED'],
               "hardware_preconditions": e["hardware_preconditions"]}
        gaps.append(gap)
        coverage.append({"experiment": e["id"], "priority": e["priority"], "stage": e["stage"],
                         "implementation": "IMPLEMENTED" if e["id"] in SUPPORTED else "NOT_STARTED",
                         "runs": len(matching), "generated_figures": sum(a['id'] in generated and a['kind']=='F' for a in e['assets']),
                         "generated_tables":sum(a['id'] in generated and a['kind']=='T' for a in e['assets']),
                         "expected_assets": len(e["assets"]),
                         "media_inventories": media_inventories,
                         "real_runs": sum(core.read_json(r/"manifest.initial.yaml")["source_kind"]=="REAL" for r in matching),
                         "host_measured_runs":sum(core.read_json(r/'config_snapshot/config.json').get('adapter')=='host_overhead' for r in matching),
                         "non_host_real_runs":sum(core.read_json(r/'manifest.initial.yaml')['source_kind']=='REAL' and core.read_json(r/'config_snapshot/config.json').get('adapter')!='host_overhead' for r in matching),
                         "assets": [{**a, "status": "NEEDS_REVIEW" if a["id"] in generated and a['kind']=='F' else "GENERATED" if a['id'] in generated else
                            pending[a['id']]} for a in e["assets"]]})
    affected=[]
    for run in all_runs:
        if run.name.startswith("AE-S3-02__"):
            try:
                a=core.latest(run,"derived","metrics.json")
                m=core.read_json(a/"metrics.json")
                if m["AE-S3-02-M05"]["value"]:
                    affected.append(run.name)
            except ValueError:
                pass
    if affected and eid in {core.PROJECT,"AE-S3-02"}:
        gaps.append({"id":"AE-S3-02-G003","priority":"P0","kind":"BLOCKED_CODE",
                     "problem":"Receive-age-only guard cannot establish source sample freshness in frozen-source fixture",
                     "affected_runs":affected,"scope":"synthetic pure-core, production bridge range not yet established",
                     "minimum_next_step":"trace source stamp/sequence and packet-time gates offline; record policy review before any production change"})
    # Neither a missing run nor a raw-only run constitutes an offline pass.
    for name in ("PLAN", "OUTPUT"):
        text = (core.ROOT / f"AUV-EVID-S0S6_{name}.md").read_text()
        for e in selected:
            if e["id"] not in text:
                errors.append(f"{name}: missing experiment {e['id']}")
            for a in e["assets"]:
                if a["id"] not in text:
                    errors.append(f"{name}: missing asset {a['id']}")
    blocks = []
    for name in ("PLAN", "OUTPUT"):
        text = (core.ROOT / f"AUV-EVID-S0S6_{name}.md").read_text()
        m = re.search(r"<!-- AE:RUNS:BEGIN -->(.*?)<!-- AE:RUNS:END -->", text, re.S)
        blocks.append(m.group(1) if m else None)
    if blocks[0] is None or blocks[0] != blocks[1]:
        errors.append("PLAN/OUTPUT run indices missing or disagree")
    destination = core.data_root() / "audits" / core.uid("audit")
    destination.mkdir(parents=True)
    result = {"project_id": core.PROJECT, "created_utc": core.utc(),
              "integrity_status": "FAIL" if errors else "PASS", "errors": errors,
              "experiment_denominator": len(selected), "coverage": coverage, "gaps": gaps,
              "real_data_coverage": {"numerator": sum(c["real_runs"]>0 for c in coverage), "denominator": len(selected)},
              "host_measurement_coverage":{"numerator":sum(c['host_measured_runs']>0 for c in coverage),'denominator':len(selected)},
              "non_host_real_data_coverage":{"numerator":sum(c['non_host_real_runs']>0 for c in coverage),'denominator':len(selected)},
              "physical_claim_coverage": {"numerator": 0, "denominator": len(selected)},
              "field_release_authorized": False}
    core.write_json(destination / "audit.json", result)
    core.write_csv(destination / "coverage.csv", [{k:v for k,v in c.items() if k != "assets"} for c in coverage])
    core.write_json(destination / "gaps.json", gaps)
    return destination, result


def import_file(eid, source):
    source = Path(source).resolve()
    source_meta = source.parent.parent / "manifest.initial.yaml"
    if not source_meta.is_file():
        raise ValueError("BLOCKED_DATA: normalized import requires source run manifest; unknown provenance refused")
    original = core.read_json(source_meta)
    if original["experiment_id"] != eid:
        raise ValueError("experiment mismatch")
    if core.verify(source_meta.parent):
        raise ValueError("source integrity failed")
    config = core.read_json(source_meta.parent / "config_snapshot/config.json")
    run = core.new_run(eid, source_kind=original["source_kind"], run_mode="offline_import", processing="REPLAY",
                       session=original["session_id"], config=config,
                       external_source={"path": str(source), "sha256": core.digest(source), "run_id": original["run_id"]})
    # Original bytes are preserved; canonical normalization is a separate derived copy.
    shutil.copyfile(source, run / "raw/source.original.jsonl")
    records = core.read_records(source)
    for record in records:
        if record["source_kind"] != original["source_kind"] or record["session_id"] != original["session_id"]:
            raise ValueError("mixed source/session rejected")
        record["original_run_id"] = record["run_id"]
        record["run_id"] = run.name
        record["source_file"] = "raw/source.original.jsonl"
    jsonl(raw_path(run), records)
    shutil.copyfile(source_meta.parent / "events.jsonl", run / "events.jsonl")
    core.finish_run(run)
    return run
