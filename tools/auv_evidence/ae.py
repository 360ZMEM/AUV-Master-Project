#!/usr/bin/env python3
"""Single file-only AUV-EVID CLI. No live control or transport dependencies."""
from __future__ import annotations

import argparse
import json
import sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parents[2]))
from tools.auv_evidence import core


def main(argv=None):
    parser = argparse.ArgumentParser(description=__doc__)
    sub = parser.add_subparsers(dest="command", required=True)
    p = sub.add_parser('capture-tegrastats', help='bounded fixed local producer or exactly bound read-only Jetson process; no transport')
    group = p.add_mutually_exclusive_group(required=True)
    group.add_argument('--fixture', dest='capture_scenario')
    group.add_argument('--profile', type=Path)
    p.add_argument('--duration-seconds', type=float, default=5)
    p.add_argument('--idle-seconds', type=float, default=2)
    p.add_argument('--max-bytes', type=int, default=2_097_152)
    p.add_argument('--interval-ms', type=int, default=100)
    p = sub.add_parser("init")
    p.add_argument("--project", default=core.PROJECT, choices=[core.PROJECT])
    p = sub.add_parser("doctor")
    p.add_argument("--offline", action="store_true", required=True)
    p = sub.add_parser('inspect-bag')
    p.add_argument('--source',type=Path,required=True)
    p.add_argument('--profile',type=Path)
    p = sub.add_parser('inspect-pcap',help='bounded local capture inventory; never sniff or send')
    p.add_argument('--source',type=Path,required=True)
    p.add_argument('--profile',type=Path)
    p = sub.add_parser('fixture-pcap',help='write SYNTHETIC capture and explicit origin/profile contracts')
    p.add_argument('--output',type=Path,required=True)
    p.add_argument('--scenario',default='default')
    p = sub.add_parser('inspect-csv')
    p.add_argument('--source',type=Path,required=True)
    p.add_argument('--profile',type=Path)
    p = sub.add_parser('inspect-npz',help='bounded local ADC NPZ inventory, never unpickle or infer source kind')
    p.add_argument('--source',type=Path,required=True)
    p = sub.add_parser('fixture-npz',help='write SYNTHETIC acquisition originals and explicit replay contracts; never connect an ADC')
    p.add_argument('--output',type=Path,required=True)
    p.add_argument('--scenario',default='extended')
    p = sub.add_parser('index-media')
    p.add_argument('--run', required=True)
    p.add_argument('--manifest', type=Path, required=True)
    p = sub.add_parser('probe-video')
    p.add_argument('--source', type=Path, required=True)
    p.add_argument('--timeout-seconds', type=float, default=60)
    p = sub.add_parser('plot-video-preview')
    p.add_argument('--acceptance', type=Path, required=True)
    p = sub.add_parser('benchmark-recorder')
    p.add_argument('--profile',type=Path,default=core.CONFIG/'profiles/overhead_host.yaml')
    sub.add_parser('benchmark-guidance-pairs',help='bounded existing tangent/LOS offline model comparison; no solver or transport')
    for name in ("status", "audit", "resume", "extend", "prepare", "fixture", "import", "collect"):
        p = sub.add_parser(name)
        p.add_argument("--id", default=core.PROJECT if name in {"status", "audit"} else None, required=name not in {"status", "audit"})
        if name == "resume":
            p.add_argument("--dry-run", action="store_true", required=True)
        if name == "extend":
            p.add_argument("--aspect", required=True)
            p.add_argument("--kind",choices=list('FTPV'),default='F')
            p.add_argument("--recipe",choices=['safety_age'])
            group=p.add_mutually_exclusive_group(required=True)
            group.add_argument('--dry-run',action='store_true')
            group.add_argument('--apply',action='store_true')
        if name in {"prepare", "import"}:
            p.add_argument("--mode", choices=["offline"], default="offline")
        if name == "fixture":
            p.add_argument("--scenario", default="default")
            p.add_argument("--seed", type=int, default=42)
        if name == "import":
            p.add_argument("--source", required=True, type=Path)
            p.add_argument('--format',choices=['normalized','rosbag','csv','instrument-npz','pcap'],default='normalized')
            p.add_argument('--provenance',type=Path)
            p.add_argument('--profile',type=Path)
        if name == "collect":
            p.add_argument("--live-passive", action="store_true")
            p.add_argument("--profile", type=Path)
    for name in ("analyze", "plot", "report", "run"):
        p = sub.add_parser(name)
        p.add_argument("--run", required=True)
        if name == "plot":
            p.add_argument("--figure", required=True)
        if name == "report":
            p.add_argument("--audience", choices=["both", "paper", "defense"], default="both")
    args = parser.parse_args(argv)
    core.offline_guard()
    from tools.auv_evidence import pipeline
    try:
        if args.command == 'capture-tegrastats':
            from tools.auv_evidence.tegrastats_capture import capture
            run = capture(scenario=args.capture_scenario, profile=args.profile,
                duration_s=args.duration_seconds, idle_s=args.idle_seconds,
                max_bytes=args.max_bytes, interval_ms=args.interval_ms)
            receipt = core.read_json(run/'raw/capture_result.json')
            result = {'run_id': run.name, 'path': str(run), 'stop_reason': receipt['stop_reason'],
                      'source_kind': core.read_json(run/'manifest.initial.yaml')['source_kind'],
                      'target_validation': receipt['target_validation'], 'field_release_authorized': False}
            print(json.dumps(result, ensure_ascii=False, indent=2))
            return 0 if core.read_json(run/'manifest.final.yaml')['status']=='COMPLETE' else 2
        elif args.command == "init":
            core.registry()
            pipeline.sync_ledgers()
            result = {"project_id": core.PROJECT, "root": str(core.data_root())}
        elif args.command == "doctor":
            from tools.auv_evidence.adapters import capabilities
            result = capabilities()
            dest = core.data_root() / "doctor" / core.uid("doctor")
            core.write_json(dest / "capabilities.json", result)
            result["saved"] = str(dest)
        elif args.command == "prepare":
            e = core.experiment(args.id)
            dest = core.data_root() / "prepared" / core.uid(args.id)
            result = {"experiment": e, "mode": "offline", "status": "READY" if args.id in pipeline.SUPPORTED else "BLOCKED_CODE",
                      "field_release_authorized": False, "source_kind": "SYNTHETIC", "output": str(dest)}
            core.write_json(dest / "preparation.json", result)
        elif args.command == "fixture":
            run = pipeline.create_fixture(args.id, args.scenario, args.seed)
            result = {"run_id": run.name, "path": str(run)}
        elif args.command == "import":
            if args.format=='pcap':
                from tools.auv_evidence import pcap
                if args.profile is None or args.provenance is None:raise ValueError('PCAP import requires exact profile and origin provenance; inspect unknown files without a run')
                run=pcap.ingest(args.id,args.source,args.profile,args.provenance)
            elif args.format=='instrument-npz':
                from tools.auv_evidence import instrument_npz
                if args.profile is None or args.provenance is None:
                    raise ValueError('instrument NPZ import requires explicit bundle --source, --profile and --provenance')
                run=instrument_npz.ingest(args.id,args.source,args.profile,args.provenance)
            elif args.format=='csv':
                from tools.auv_evidence import csv_input
                if args.profile is None or args.provenance is None:
                    raise ValueError('CSV import requires explicit --profile and --provenance; no column/unit/source guessing')
                run=csv_input.ingest(args.id,args.source,args.profile,args.provenance)
            elif args.format=='rosbag':
                from tools.auv_evidence import bags
                if args.provenance is None:
                    raise ValueError('rosbag import requires explicit --provenance with exact source hashes and source kind')
                run=bags.ingest(args.id,args.source,args.provenance,core.read_json(args.profile) if args.profile else None)
            else:
                run = pipeline.import_file(args.id, args.source)
            result = {"run_id": run.name, "path": str(run)}
        elif args.command == 'inspect-pcap':
            from tools.auv_evidence import pcap
            dest=pcap.inspect_capture(args.source,args.profile);inventory=core.read_json(dest/'inventory.json')
            result={'output':str(dest),'read_status':inventory['read_status'],'source_kind':'UNVERIFIED','field_release_authorized':False}
            print(json.dumps(result,ensure_ascii=False));return 2 if inventory['read_status']=='FAIL' else 0
        elif args.command == 'fixture-pcap':
            from tools.auv_evidence import pcap_fixture
            result=pcap_fixture.make(args.output,args.scenario)
        elif args.command == 'inspect-bag':
            from tools.auv_evidence import bags
            dest=bags.inspect_bag(args.source,core.read_json(args.profile) if args.profile else None)
            result={'output':str(dest),'source_kind':'UNVERIFIED','mode':'DIRECT_READ_ONLY_NO_PUBLISH'}
        elif args.command == 'inspect-csv':
            from tools.auv_evidence import csv_input
            dest=csv_input.inspect(args.source,core.read_json(args.profile) if args.profile else None)
            result={'output':str(dest),'source_kind':'UNVERIFIED','mode':'READ_ONLY_FILE_INSPECTION'}
        elif args.command == 'inspect-npz':
            from tools.auv_evidence import instrument_npz
            dest=instrument_npz.inspect(args.source)
            result={'output':str(dest),'source_kind':'UNVERIFIED','status':core.read_json(dest/'inventory.json')['status'],
                    'mode':'READ_ONLY_NPZ_NO_PICKLE'}
            if result['status']=='FAIL':
                print(json.dumps(result,ensure_ascii=False));return 2
        elif args.command == 'fixture-npz':
            from tools.auv_evidence.npz_fixture import create
            bundle,profile,provenance=create(args.output,args.scenario)
            result={'bundle':str(bundle),'profile':str(profile),'provenance':str(provenance),
                    'source_kind':'SYNTHETIC','field_release_authorized':False}
        elif args.command == 'index-media':
            from tools.auv_evidence import media
            run = core.find_run(args.run)
            dest = media.index(run, args.manifest)
            pipeline.sync_ledgers()
            result = {'output': str(dest), 'status': 'INDEXED_NEEDS_REVIEW', 'field_release_authorized': False}
        elif args.command == 'probe-video':
            from tools.auv_evidence import video
            dest = video.probe(args.source, timeout_s=args.timeout_seconds)
            result = {'output': str(dest), 'status': core.read_json(dest/'probe_manifest.json')['status'],
                      'source_kind': 'UNVERIFIED', 'field_release_authorized': False}
        elif args.command == 'plot-video-preview':
            from tools.auv_evidence import video
            dest = video.render_acceptance_preview(args.acceptance)
            result = {'output':str(dest),'source_kind':'SYNTHETIC','status':'NEEDS_REVIEW'}
        elif args.command == 'benchmark-recorder':
            from tools.auv_evidence.overhead import capture
            run=capture(core.read_json(args.profile))
            result={'run_id':run.name,'path':str(run),'source_kind':'REAL','measurement_scope':'host counters on separate synthetic workload; target NOT_RUN'}
        elif args.command == 'benchmark-guidance-pairs':
            from tools.auv_evidence.baseline import capture
            run=capture()
            result={'run_id':run.name,'path':str(run),'source_kind':'SIMULATION',
                    'measurement_scope':'existing fixed-thrust tangent/LOS plant rollout, real local host kernel counters; not vehicle mission/target timing'}
        elif args.command in {"analyze", "plot", "report", "run"}:
            run = core.find_run(args.run)
            if args.command == "analyze":
                dest = pipeline.analyze(run)
            elif args.command == "plot":
                dest = pipeline.plot(run, args.figure)
            elif args.command == "report":
                dest = pipeline.report(run, args.audience)
            else:
                pipeline.analyze(run)
                for asset in core.experiment(core.read_json(run / "manifest.initial.yaml")["experiment_id"])["assets"]:
                    if asset["kind"] == "F":
                        pipeline.plot(run, asset["id"])
                dest = pipeline.report(run)
            result = {"run_id": run.name, "output": str(dest)}
        elif args.command == "audit":
            dest, result = pipeline.audit(args.id)
            print(json.dumps({"output": str(dest), "integrity_status": result["integrity_status"], "errors": result["errors"],
                              "experiments": result["experiment_denominator"]}, ensure_ascii=False))
            return 2 if result["errors"] else 0
        elif args.command == 'extend':
            from tools.auv_evidence.extensions import extend
            result=extend(args.id,args.aspect,kind=args.kind,apply=args.apply,recipe=args.recipe)
            if args.apply:
                pipeline.sync_ledgers()
        elif args.command in {"resume", "status"}:
            result = {"id": args.id, "experiment": core.experiment(args.id) if args.id != core.PROJECT else core.registry(),
                      "run_ids": [r.name for r in pipeline.runs() if args.id == core.PROJECT or r.name.startswith(args.id + "__")],
                      "dry_run": True, "aspect": getattr(args, "aspect", None), "changes": "NONE"}
        elif args.command == "collect":
            raise PermissionError("NOT_RUN / HANDOFF: live-passive profile and target interface approval are unverified on this host; no listener or subprocess started")
        print(json.dumps(result, ensure_ascii=False, indent=2))
        return 0
    except (ValueError, PermissionError, OSError, StopIteration) as exc:
        print(json.dumps({"status": "FAIL", "error": str(exc)}, ensure_ascii=False), file=sys.stderr)
        return 2


if __name__ == "__main__":
    raise SystemExit(main())
