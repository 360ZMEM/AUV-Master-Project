"""Synthetic native-file fixtures, including actual pure Recorder/Storage writers."""
from __future__ import annotations

import ast
import copy
import importlib.util
from pathlib import Path
import sys
import types

import numpy as np

from . import core,magnetic_calibration as magnetic
from .instrument_npz import UNITS

SCENARIOS=('extended','recorder','storage','unknown_scale','clock_mismatch','no_reference',
           'missing_acquisition','nonfinite_voltage','duplicate_content','canonical_alias','object_array','wrong_sensitivity')


def reviewed_recorder():
    root=core.ROOT/'hardware_wrappers/fangkong_adc/core'
    package='_auv_evidence_reviewed_adc_core_'+core.digest(root/'recorder.py')[:12]+core.digest(root/'calibration.py')[:12]
    if package not in sys.modules:
        module=types.ModuleType(package);module.__path__=[str(root)];sys.modules[package]=module
    key=package+'.recorder'
    if key not in sys.modules:
        spec=importlib.util.spec_from_file_location(key,root/'recorder.py')
        module=importlib.util.module_from_spec(spec);sys.modules[key]=module;spec.loader.exec_module(module)
    return sys.modules[key]


def storage_writer():
    source=core.ROOT/'hardware_wrappers/fangkong_adc/core/storage.py'
    tree=ast.parse(source.read_text());cls=next(n for n in tree.body if isinstance(n,ast.ClassDef) and n.name=='DataStorage')
    method=next(n for n in cls.body if isinstance(n,ast.FunctionDef) and n.name=='write_npz')
    namespace={'np':np,'LatestSnapshot':object}
    exec(compile(ast.Module(body=[method],type_ignores=[]),str(source),'exec'),namespace)
    return namespace['write_npz']


def create(destination,scenario='extended'):
    if scenario not in SCENARIOS:raise ValueError('unknown native NPZ fixture scenario')
    destination=Path(destination).resolve();destination.mkdir(parents=True,exist_ok=False)
    rows,config=magnetic.fixture('missing_holdout' if scenario=='missing_acquisition' else 'default')
    config=copy.deepcopy(config)
    config['scenario']='npz_'+scenario
    for key in ['fixture_forward_matrix','fixture_bias_ut']:config.pop(key,None)
    source_id='SYNTHETIC_NPZ_ADC'
    profile={'schema_version':1,'experiment_id':'AE-S6-01','allowed_source_kinds':['SYNTHETIC'],
             'source_id':source_id,'parameters':config,'acquisitions':{}}
    bundle={'schema_version':1,'entries':[]};files={};first_instrument=None
    legacy=scenario in {'recorder','storage','unknown_scale'}
    for j,s in enumerate(config['sessions']):
        aid=s['acquisition_id'];group=[r for r in rows if r['acquisition_id']==aid]
        spec={'sample_processing':'SNAPSHOT_WINDOW_UNVERIFIED' if scenario=='storage' else 'RECORDER_POSSIBLY_RESAMPLED' if legacy else 'ORIGINAL_UNFILTERED',
              'scale_verified':scenario!='unknown_scale','instrument_profile_id':config['instrument_profile']['id'],
              'constants':{'excitation_hz':s['frequency_hz']},'array_fields':{}}
        profile['acquisitions'][aid]=spec
        if not group:continue
        voltage=np.array([[r['voltage_'+a] for a in 'xyz'] for r in group],dtype=np.float64)
        arrays={'voltage':voltage,'sample_rate_hz':np.int32(2000),'channels':np.array([0,1,2],dtype=np.int16),
                'start_timestamp':np.float64(1_800_000_000.25+j),'sensitivity_mv_per_ut':np.array([20.,20.,20.]),
                'calibration_enabled':np.bool_(True),'calibration_bias_ut':np.array([100.,200.,300.]),
                'calibration_matrix':np.eye(3)*2,'calibration_name':np.str_('HEADER_METADATA_NOT_APPLIED')}
        path=destination/(aid+'.npz')
        if scenario=='recorder':
            producer=reviewed_recorder();recorder=producer.Recorder(str(destination/aid))
            recorder.start([0,1,2],2000);recorder._start_time=1_800_000_000.25+j
            recorder.feed(voltage)
            old=producer.MagnetometerCalibration(name='HEADER_NOT_APPLIED',created_at='SYNTHETIC',bias_ut=[100.,200.,300.],
                matrix=(np.eye(3)*2).tolist(),channels=[0,1,2],sensitivity_mv_per_ut=[20.,20.,20.])
            path=Path(recorder.stop_and_save([20.,20.,20.],old,True))
        elif scenario=='storage':
            folder=destination/aid;folder.mkdir()
            snapshot=types.SimpleNamespace(timestamp=1_800_000_000.25+j,sample_rate_hz=2000,channels=[0,1,2],waveform=voltage)
            storage_writer()(types.SimpleNamespace(raw_dir=folder),snapshot)
            path=next(folder.glob('*.npz'))
        else:
            if not legacy:
                arrays['raw24']=np.array([[r['counts_'+a] for a in 'xyz'] for r in group],dtype=np.int32)
                arrays['sample_native_ns']=np.array([int(r['sample_native_ns']) for r in group],dtype=np.int64)
                spec['array_fields']['sample_native_ns']={'input':'instrument','key':'sample_native_ns','unit':'ns_string_or_null'}
                for k,a in enumerate('xyz'):
                    spec['array_fields']['counts_'+a]={'input':'instrument','key':'raw24','column':k,'unit':'count_or_null'}
            if scenario=='nonfinite_voltage' and aid=='train_a':arrays['voltage'][0,0]=np.nan
            if scenario=='wrong_sensitivity':arrays['sensitivity_mv_per_ut']=np.array([20.1,20.,20.])
            if scenario=='object_array':arrays['unsafe_object']=np.array([{'not':'trusted'}],dtype=object)
            np.savez_compressed(path,**arrays)
        if first_instrument is None:first_instrument=path
        if scenario=='duplicate_content' and aid=='holdout_a':path.write_bytes(first_instrument.read_bytes())
        evidence=destination/(aid+'.acquisition.json')
        core.write_json(evidence,{'canonical_acquisition_id':s['canonical_acquisition_id'],'source_kind':'SYNTHETIC',
            'original_run_id':'SYNTHETIC_NATIVE_5_ACQUISITIONS_SEED42',
            'generator':'tools/auv_evidence/npz_fixture.py','generator_sha256':core.digest(__file__),
            'producer':'actual pure Recorder.stop_and_save' if scenario=='recorder' else 'actual pure DataStorage.write_npz AST' if scenario=='storage' else 'explicit numerical NPZ writer',
            'scope':'synthetic ADC data and declared synthetic clocks/geometry; no hardware observation'})
        def ref(p):files[str(p)]=core.digest(p);return {'path':str(p),'sha256':core.digest(p)}
        entry={'acquisition_id':aid,'canonical_acquisition_id':s['canonical_acquisition_id'],
               'instrument':ref(path),'acquisition_evidence':ref(evidence)}
        if not legacy and scenario!='no_reference':
            reference=destination/(aid+'.reference.npz')
            ref_arrays={'reference_ut':np.array([[r['reference_'+a+'_ut'] for a in 'xyz'] for r in group]),
                        'reference_ns':np.array([int(r['sample_native_ns']) for r in group],dtype=np.int64)}
            if scenario=='clock_mismatch' and s['split']=='HOLDOUT':ref_arrays['reference_ns']+=1
            for field in ['source_current_a','source_x_m','source_y_m','source_z_m','sensor_x_m','sensor_y_m','sensor_z_m']:
                ref_arrays[field]=np.array([r[field] if r[field] is not None else np.nan for r in group])
                spec['array_fields'][field]={'input':'reference','key':field,'unit':UNITS[field]}
            np.savez_compressed(reference,**ref_arrays)
            ref_id='SYNTHETIC_ANALYTIC_REFERENCE'
            reference_evidence=destination/(aid+'.reference.json')
            core.write_json(reference_evidence,{'canonical_acquisition_id':s['canonical_acquisition_id'],'source_kind':'SYNTHETIC',
                'reference_source_id':ref_id,'independent':True,'used_for_fit':False,'clock_id':s['clock_id'],
                'scope':'exact numerical reference held separate from fitter input; not an external physical apparatus'})
            entry.update(reference=ref(reference),reference_evidence=ref(reference_evidence))
            spec['constants'].update(reference_kind='SYNTHETIC_INDEPENDENT_VECTOR',reference_valid=True,
                reference_independent=True,reference_used_for_fit=False,reference_source_id=ref_id,
                reference_frame_verified=True,reference_clock_verified=True,geometry_verified=True,
                reference_bound_ut=0.,reference_delay_s=0.)
            spec['array_fields']['reference_sample_native_ns']={'input':'reference','key':'reference_ns','unit':'ns_string_or_null'}
            for k,a in enumerate('xyz'):
                spec['array_fields']['reference_'+a+'_ut']={'input':'reference','key':'reference_ut','column':k,'unit':'uT'}
        bundle['entries'].append(entry)
    if scenario=='canonical_alias':
        config['sessions'][2]['canonical_acquisition_id']=config['sessions'][0]['canonical_acquisition_id']
    bundle_path=destination/'bundle.json';profile_path=destination/'profile.json';provenance_path=destination/'provenance.json'
    core.write_json(bundle_path,bundle);files[str(bundle_path)]=core.digest(bundle_path)
    core.write_json(profile_path,profile)
    core.write_json(provenance_path,{'source_kind':'SYNTHETIC','original_run_id':'SYNTHETIC_NATIVE_5_ACQUISITIONS_SEED42',
        'session_id':'AES__SYNTHETIC_NATIVE_5_ACQUISITIONS_SEED42','source_hashes':files,
        'origin_evidence':[entry['acquisition_evidence'] for entry in bundle['entries']],
        'recording_host_id':'SYNTHETIC_FILE_WRITER','recording_boot_id':'SYNTHETIC_NO_DEVICE_BOOT'})
    return bundle_path,profile_path,provenance_path
