"""Source-pinned wire field/time-role inventory, never a second packet decoder.

AST dependencies describe the actual reviewed Python implementation. They do
not authenticate firmware, physical units, sender clocks or actuator feedback.
"""
from __future__ import annotations

import ast
from collections import Counter
import dataclasses
import hashlib
import json
from pathlib import Path
import struct

from . import core

CONTRACT = 'legacy_wire_field_clock_table_v1'
REVIEWED_PROTOCOL_SHA256 = '6ee3fbdcfec6dd12042902c5d2dc8180bf261faacd016c312368096ba5e8001e'
SOURCE_NAMES = ('common/protocol.py','common/enums.py','common/physics.py')

# Explicit source declarations; unknown physical semantics stay unknown. No
# suffix-based unit inference and no assumption that a declaration is calibrated.
UNIT_GROUPS = {
    'count': ('frame_number','pc104_downlink_echo_frame'),
    'address_byte': ('obj_address','auv_address'),
    'enum_byte': ('control_mode_byte','work_instruction'),
    'deg': ('right_fin_deg','top_fin_deg','left_fin_deg','bottom_fin_deg','orientation_deg',
            'heading_deg','pitch_deg','roll_deg','gps_heading_deg',
            'dead_reckoning_lon_deg','dead_reckoning_lat_deg','gps_lon_deg','gps_lat_deg'),
    'nominal_percent_not_force': ('thrust_percent',),
    'rpm': ('main_motor_rpm','side_motor_rpm'),
    'native_uint16_unit_UNVERIFIED': ('depth_protect_params','bottom_protect_params'),
    '0.1_min': ('preset_time_tenths_min',),
    'native_int16_unit_UNVERIFIED': ('spare_params',),
    'mixed_int32_int16_slot_units_UNVERIFIED': ('parameters',),
    'us': ('mock_amd_timestamp_us',),
    'ms': ('pc104_uptime_ms','pc104_dvl_bi_uptime_ms','pc104_downlink_recv_uptime_ms'),
    'm': ('target_depth_m','depth_m','altitude_m'),
    'psi': ('internal_pressure_psi',), 'degC': ('internal_temp_c',),
    'm/s': ('gps_speed_mps','dvl_speed_mps','dvl_body_x_mps','dvl_body_y_mps','dvl_body_z_mps'),
    'rad/s': ('gyro_x_rps','gyro_y_rps','gyro_z_rps'),
    'dimensionless': ('forward_sonar_slope',),
    'V': ('total_voltage_v',), 'A': ('total_current_a',),
    'native_uint8_unit_UNVERIFIED': ('soc','soh'),
    'bitmask32': ('device_power_status','operation_feedback','task_status','sys_abnorm_info',
                  'dev_abnorm_info','bms_abnorm_info','dev_abnorm_detail'),
    'byte_alias_of_sys_abnorm_info': ('system_alarm','depth_alarm','bottom_alarm'),
    'bool': ('pc104_time_valid','pc104_dvl_bi_time_valid','pc104_downlink_echo_valid'),
}
UNITS = {name:unit for unit,names in UNIT_GROUPS.items() for name in names}
GUARDS = {'pc104_uptime_ms':'pc104_time_valid',
          'pc104_dvl_bi_uptime_ms':'pc104_dvl_bi_time_valid',
          'pc104_downlink_recv_uptime_ms':'pc104_downlink_echo_valid',
          'pc104_downlink_echo_frame':'pc104_downlink_echo_valid'}
NOTES = {
    'thrust_percent':'Nominal RPM/scale command conversion, never calibrated force or independently measured thrust.',
    'mock_amd_timestamp_us':'Mock extension alias of Para2; no wire marker proves a physical sampling clock/boot.',
    'pc104_uptime_ms':'Controller counter guarded by 0x5453; not UTC or a complete sensor sampling time; no boot identity.',
    'pc104_dvl_bi_uptime_ms':'Guard requires time marker, positive DVL counter and DVL<=controller uptime; origin/boot still external.',
    'pc104_downlink_recv_uptime_ms':'Guarded downlink reception counter; reception/echo is not command application or motion.',
    'pc104_downlink_echo_frame':'Guarded 0..255 echo identity; zero may be valid, repeats/wrap/reset are not uniquely associated.',
    'orientation_deg':'UPLINK overlaps internal_pressure_psi at bytes35:37; alternatives are not independent measurements.',
    'internal_pressure_psi':'Overlaps orientation_deg; physical interpretation requires matched firmware/profile.',
    'right_fin_deg':'Current DOWNLINK multiplies raw by0.1; UPLINK returns raw float without that factor; no firmware correction inferred.',
    'top_fin_deg':'Current DOWNLINK scale0.1; UPLINK scale1; actual physical scaling UNVERIFIED.',
    'left_fin_deg':'Current DOWNLINK scale0.1; UPLINK scale1; actual physical scaling UNVERIFIED.',
    'bottom_fin_deg':'Current DOWNLINK scale0.1; UPLINK scale1; actual physical scaling UNVERIFIED.',
    'frame_number':'8-bit frame class counter, not verified sender count; no exact network loss or boot/reset proof.',
}


def compact(value):
    return json.dumps(value,ensure_ascii=False,sort_keys=True,separators=(',',':'),allow_nan=False)


def register_contract(experiment):
    experiment.setdefault('table_contracts',{}).setdefault('AE-S0-02-T01',{})[CONTRACT]={
        'evidence_kind':'REVIEWED_SOURCE_AND_FILE_OBSERVATIONS_NOT_DEVICE_PROOF',
        'reviewed_protocol_sha256':REVIEWED_PROTOCOL_SHA256,
        'record_kinds':['WIRE_FIELD','FRAME_RULE','PARAMETER_SLOT','RAW_ONLY','CONSTANT','ENUM_VALUE','EXTERNAL_CLOCK_OR_EVIDENCE','CAPTURE_INTERFACE'],
        'source_version_policy':'Refuse unreviewed codec SHA; PCAP uses its original frozen source, generic uses the analysis decoder snapshot.',
        'bag_scope':'Existing bag topic/schema/record-clock table stays separate; no UDP wire inference.',
        'missing_native_roles':['verified_boot_id','verified_source_clock_id','general_sensor_sample_time','independent_actuator_feedback'],
        'metric_change':'NONE; old M01-M03 and F01 retain their declared variant scopes.'}


def enum_rows(data,field_rows):
    """Declared values, without treating IntEnum membership as parser validation."""
    result=[];sha=hashlib.sha256(data).hexdigest()
    for cls in ast.parse(data).body:
        if not isinstance(cls,ast.ClassDef) or cls.name not in {'ControlModeByte','WorkInstruction'}:continue
        field='control_mode_byte' if cls.name=='ControlModeByte' else 'work_instruction'
        source_field=next(r for r in field_rows if r['record_kind']=='WIRE_FIELD' and r['field']==field)
        for node in cls.body:
            if not isinstance(node,ast.Assign) or not isinstance(node.targets[0],ast.Name):continue
            value=ast.literal_eval(node.value)
            if type(value) is not int or not 0<=value<=255:raise ValueError('Unsupported declared wire enum')
            result.append({'record_kind':'ENUM_VALUE','frame_kind':'both','field':cls.name+'.'+node.targets[0].id,
                'codec_declared_unit':'enum_byte','declared_value':value,'wire_accesses':source_field['wire_accesses'],
                'source_path':'common/enums.py','source_sha256':sha,'source_line':node.lineno,
                'evidence_kind':'PYTHON_ENUM_DECLARATION_NOT_DEVICE_PROOF','firmware_match':'UNVERIFIED','physical_unit_verified':False,
                'semantic_note':'Declared name/value only; native parser also accepts unknown byte values. No mode/actuator operation or permission inferred.'})
    return result


class SourceAudit:
    def __init__(self,data):
        self.sha256=hashlib.sha256(data).hexdigest()
        if self.sha256!=REVIEWED_PROTOCOL_SHA256:
            raise ValueError('UNREVIEWED_PROTOCOL_SOURCE: re-audit units/clock roles before using a different codec')
        self.lines=data.splitlines(keepends=True);self.tree=ast.parse(data)
        self.constants={};self.functions={n.name:n for n in self.tree.body if isinstance(n,ast.FunctionDef)}
        for n in self.tree.body:
            if isinstance(n,ast.Assign) and len(n.targets)==1 and isinstance(n.targets[0],ast.Name):
                try:self.constants[n.targets[0].id]=self.literal(n.value)
                except ValueError:pass

    def literal(self,n):
        if isinstance(n,ast.Constant) and isinstance(n.value,(int,float,str,bytes)) and not isinstance(n.value,bool):return n.value
        if isinstance(n,ast.Name) and n.id in self.constants:return self.constants[n.id]
        if isinstance(n,ast.BinOp) and isinstance(n.op,ast.Add):return self.literal(n.left)+self.literal(n.right)
        if isinstance(n,ast.BinOp) and isinstance(n.op,ast.LShift):return self.literal(n.left)<<self.literal(n.right)
        if isinstance(n,ast.BinOp) and isinstance(n.op,ast.BitOr):return self.literal(n.left)|self.literal(n.right)
        if isinstance(n,ast.Call) and isinstance(n.func,ast.Name) and n.func.id=='bytes' and len(n.args)==1:
            return bytes(ast.literal_eval(n.args[0]))
        raise ValueError('Unsupported literal in reviewed wire source')

    def segment(self,n):
        lines=self.lines[n.lineno-1:n.end_lineno]
        if len(lines)==1:return lines[0][n.col_offset:n.end_col_offset].decode('utf-8')
        return (lines[0][n.col_offset:]+b''.join(lines[1:-1])+lines[-1][:n.end_col_offset]).decode('utf-8')

    def dependencies(self,expression,assignments):
        reads=[];bindings={};visited=set()
        def packet_access(n,fmt='B'):
            if not isinstance(n,ast.Subscript) or not isinstance(n.value,ast.Name) or n.value.id!='packet':
                raise ValueError('Unsupported reviewed packet access')
            if isinstance(n.slice,ast.Slice):
                start=self.literal(n.slice.lower);end=self.literal(n.slice.upper)
            else:start=self.literal(n.slice);end=start+1
            if type(start) is not int or type(end) is not int or end-start!=struct.calcsize(fmt):
                raise ValueError('Wire span/type mismatch in source audit')
            reads.append({'offset':start,'length':end-start,'struct_format':fmt,
                          'byte_order':'BIG_ENDIAN' if fmt.startswith('>') else 'SINGLE_BYTE',
                          'source_path':'common/protocol.py','source_line':n.lineno})
        def visit(n):
            if isinstance(n,ast.Name):
                if n.id in assignments and n.id not in visited:
                    visited.add(n.id);bindings[n.id]=self.segment(assignments[n.id]);visit(assignments[n.id])
                return
            if isinstance(n,ast.Call) and isinstance(n.func,ast.Attribute) and isinstance(n.func.value,ast.Name) and n.func.value.id=='struct' and n.func.attr=='unpack':
                fmt=self.literal(n.args[0]);wire=n.args[1]
                if isinstance(wire,ast.Call) and isinstance(wire.func,ast.Name) and wire.func.id=='bytes':
                    wire=wire.args[0].elts[0]
                packet_access(wire,fmt);return
            if isinstance(n,ast.Subscript) and isinstance(n.value,ast.Name) and n.value.id=='packet':
                packet_access(n);return
            for child in ast.iter_child_nodes(n):visit(child)
        visit(expression)
        unique={(r['offset'],r['length'],r['struct_format']):r for r in reads}
        return sorted(unique.values(),key=lambda r:(r['offset'],r['length'],r['struct_format'])),bindings

    def rows(self):
        result=[]
        for kind in ('downlink','uplink'):
            prefix='PROTOCOL_'+kind.upper();fn=self.functions['parse_'+kind+'_packet']
            assignments={n.targets[0].id:n.value for n in fn.body if isinstance(n,ast.Assign)
                         and len(n.targets)==1 and isinstance(n.targets[0],ast.Name)}
            ret=next(n.value for n in fn.body if isinstance(n,ast.Return));fields=[]
            for kw in ret.keywords:
                if kw.arg not in UNITS:raise ValueError('Reviewed field lacks explicit unit declaration: '+kw.arg)
                reads,bindings=self.dependencies(kw.value,assignments)
                fields.append({'record_kind':'WIRE_FIELD','frame_kind':kind,'field':kw.arg,
                    'codec_declared_unit':UNITS[kw.arg],'decode_expression':self.segment(kw.value),
                    'dependency_expressions':compact(bindings),'wire_accesses':compact(reads),
                    'source_line':kw.value.lineno,'validity_guard':GUARDS.get(kw.arg),
                    'semantic_note':NOTES.get(kw.arg,'Source declaration/codec behavior only; physical meaning, calibration and frame convention require matched firmware evidence.')})
            for row in fields:
                covered={(r['offset']+i) for r in json.loads(row['wire_accesses']) for i in range(r['length'])}
                overlaps=[]
                for other in fields:
                    if other is row:continue
                    if covered.intersection(r['offset']+i for r in json.loads(other['wire_accesses']) for i in range(r['length'])):
                        overlaps.append(other['field'])
                row['dependency_overlap_fields']=compact(overlaps)
            result.extend(fields)
            size=self.constants[prefix+'_SIZE'];checksum=self.constants[prefix+'_CHECKSUM_INDEX']
            for field,offset,length,rule in [('header',0,5,self.constants[prefix+'_HEADER'].hex()),
                    ('checksum',checksum,1,f'sum(packet[0:{checksum}]) & 255; header included'),
                    ('tail',size-2,2,self.constants['PROTOCOL_FRAME_TAIL'].hex()),
                    ('frame_length',0,size,f'exactly {size} bytes; no prefix/trailing bytes')]:
                result.append({'record_kind':'FRAME_RULE','frame_kind':kind,'field':field,'codec_declared_unit':'byte',
                    'wire_accesses':compact([{'offset':offset,'length':length}]),'decode_expression':rule,
                    'source_line':self.functions['_validate_frame'].lineno})
            for i in range(1,13):
                name=prefix+f'_PARA{i}_OFFSET';offset=self.constants[name];width=4 if i<=4 else 2
                result.append({'record_kind':'PARAMETER_SLOT','frame_kind':kind,'field':f'Para{i}',
                    'codec_declared_unit':'native_integer_slot_unit_UNVERIFIED','wire_accesses':compact([{
                        'offset':offset,'length':width,'struct_format':'>i' if width==4 else '>h','byte_order':'BIG_ENDIAN'}]),
                    'semantic_note':'Raw parameter slot may alias named extensions; source-pinned widths, physical use not inferred.'})
            covered={0,1,2,3,4,checksum,size-2,size-1}
            covered.update(r['offset']+i for row in fields for r in json.loads(row['wire_accesses']) for i in range(r['length']))
            missing=[i for i in range(size) if i not in covered]
            while missing:
                start=missing.pop(0);end=start+1
                while missing and missing[0]==end:missing.pop(0);end+=1
                result.append({'record_kind':'RAW_ONLY','frame_kind':kind,'field':f'unread_bytes_{start}_{end}',
                    'codec_declared_unit':'byte','wire_accesses':compact([{'offset':start,'length':end-start}]),
                    'semantic_note':'Not read by this parser; preserve raw, do not label as zero/reserved or invent a sensor.'})
        for n in self.tree.body:
            if not isinstance(n,ast.Assign) or not isinstance(n.targets[0],ast.Name):continue
            name=n.targets[0].id
            if name not in self.constants or not (name.startswith('PC104_SYS_ABNORM_') or name.endswith('_MARKER') or name=='DEFAULT_MAIN_MOTOR_RPM_SCALE'):continue
            result.append({'record_kind':'CONSTANT','frame_kind':'source_declaration','field':name,
                'codec_declared_unit':'source_constant_not_firmware_certificate','decode_expression':self.segment(n.value),
                'declared_value':self.constants[name],'source_line':n.lineno,
                'semantic_note':'Python declaration only; does not prove deployed firmware semantics or permission state.'})
        for name,meaning in [('source_stamp_ns','No general sensor sampling timestamp is encoded by this wire contract.'),
                ('source_seq','Frame byte is not a verified per-sensor sequence/sender count.'),
                ('boot_id','No boot identity encoded; reset/wrap cannot be disambiguated from the frame byte alone.'),
                ('clock_id','No globally comparable source clock identity encoded.'),
                ('receive_monotonic_ns','Recorder metadata outside wire; capture time cannot substitute for this field.'),
                ('receive_utc_ns','Recorder metadata outside wire; UTC does not imply source/monotonic synchronization.'),
                ('capture_timestamp','Capture-interface observation coordinate outside the native AUV payload.'),
                ('independent_action_feedback','Echo, command RPM, status bits and reception are not independent measured motion.')]:
            result.append({'record_kind':'EXTERNAL_CLOCK_OR_EVIDENCE','frame_kind':'outside_wire','field':name,
                           'codec_declared_unit':'UNVERIFIED_OR_EXTERNAL','semantic_note':meaning})
        for row in result:
            row.update(source_path='common/protocol.py',source_sha256=self.sha256,
                       evidence_kind='REVIEWED_PYTHON_SOURCE_NOT_DEVICE_PROOF',firmware_match='UNVERIFIED',physical_unit_verified=False)
        return result


def write_table(run,revision,observations,*,sources,effective_kwargs,interface_rows=()):
    """Write a new derived T01 from pinned bytes and existing decode observations.

    Observations have record_id/frame_kind/valid/decoded; neither source clocks
    nor physical capabilities are inferred from their presence or numeric zero.
    """
    frozen={}
    for name,path in sources.items():
        data=Path(path).read_bytes();dest=revision/'protocol_sources'/name
        dest.parent.mkdir(parents=True,exist_ok=True)
        with dest.open('xb') as stream:stream.write(data)
        frozen[name]=hashlib.sha256(data).hexdigest()
    audit=SourceAudit((revision/'protocol_sources/common/protocol.py').read_bytes());table=audit.rows()
    table.extend(enum_rows((revision/'protocol_sources/common/enums.py').read_bytes(),table))
    manifest=core.read_json(run/'manifest.initial.yaml');total=len(observations)
    for row in table:
        selected=[r for r in observations if r['frame_kind']==row['frame_kind']]
        valid=[r for r in selected if r['valid'] is True]
        name=row['field'];guard=row.get('validity_guard')
        row.update(observed_records=len(selected),decoded_records=len(valid),all_observation_records=total,
                   recorded_value_records=sum((r.get('decoded') or {}).get(name) is not None for r in valid),
                   guarded_value_records=sum((r.get('decoded') or {}).get(guard) is True and (r.get('decoded') or {}).get(name) is not None for r in valid) if guard else None,
                   effective_decoder_kwargs=compact(effective_kwargs),
                   observation_scope='Frame class/decoded file records only; not authenticated sender direction, physical repeats or clock synchronization.')
    for row in interface_rows:table.append({'record_kind':'CAPTURE_INTERFACE','frame_kind':'outside_wire','field':row['interface_key'],**row})
    fid='AE-S0-02-T01';core.write_csv(revision/(fid+'.csv'),table)
    core.write_json(revision/'protocol_field_contract.json',{'contract':CONTRACT,'reviewed_protocol_sha256':audit.sha256,
        'source_hashes':frozen,'public_fields':sum(r['record_kind']=='WIRE_FIELD' for r in table),
        'records_by_kind':dict(Counter(r['record_kind'] for r in table)),'effective_decoder_kwargs':effective_kwargs,
        'observed_records':total,'decoded_records':sum(r['valid'] is True for r in observations),
        'source_clock_identity':'NOT_ESTABLISHED','device_firmware_match':'UNVERIFIED','field_release_authorized':False})
    core.write_json(revision/'protocol_decode_observations.json',observations)
    title=next(a['title'] for a in core.experiment('AE-S0-02')['assets'] if a['id']==fid)
    core.write_json(revision/(fid+'.json'),{'asset_id':fid,'title':title,
        'run_id':run.name,'session_id':manifest['session_id'],'source_kind':manifest['source_kind'],
        'contract':CONTRACT,'source_hashes':frozen,'columns':list(dict.fromkeys(k for row in table for k in row)),
        'table_evidence_kind':'LEGACY_WIRE_SOURCE_FIELDS_AND_CLOCK_ROLES','artifact_status':'GENERATED',
        'raw_hashes':core.read_json(run/'manifest.final.yaml')['raw_hashes'],
        'limitation':'Reviewed source/retained file observations only. No inferred physical units, firmware match, boot, sample clock, exact loss or independent actuator feedback.',
        'field_release_authorized':False})
    if any(core.digest(path)!=frozen[name] for name,path in sources.items()):raise ValueError('Protocol source changed during table generation')
    return table


def from_generic(run,revision,rows):
    SourceAudit((core.ROOT/'common/protocol.py').read_bytes())
    from .pcap import protocol
    decoder,hashes=protocol();observations=[]
    for r in rows:
        try:
            value=decoder.parse_downlink_packet(bytes.fromhex(r['packet_hex']))
            decoded=dataclasses.asdict(value);valid=True;reason=None
        except (ValueError,TypeError,KeyError,OverflowError) as exc:
            decoded=None;valid=False;reason=type(exc).__name__+': '+str(exc)
        if r.get('parse_valid') is not None and valid is not r['parse_valid']:
            raise ValueError('Legacy analysis decoder and field-table decoder disagree')
        observations.append({'record_id':r.get('record_id'),'source_file':r.get('source_file'),'source_offset':r.get('source_offset'),
            'frame_kind':'downlink','declared_direction':r.get('direction'),'valid':valid,'decoded':decoded,'reason':reason})
    sources={name:core.ROOT/name for name in SOURCE_NAMES}
    if any(core.digest(p)!=hashes[n] for n,p in sources.items()):raise ValueError('Protocol source changed since decoder load')
    return write_table(run,revision,observations,sources=sources,
                       effective_kwargs={'downlink_main_motor_rpm_scale':decoder.DEFAULT_MAIN_MOTOR_RPM_SCALE})


def from_pcap(run,revision,rows,interfaces):
    config=core.read_json(run/'config_snapshot/config.json');profile=config['profile']
    sources={name:run/'raw/protocol_sources'/name for name in SOURCE_NAMES}
    if any(core.digest(p)!=profile['protocol_source_hashes'][n] for n,p in sources.items()):raise ValueError('Frozen PCAP protocol source changed')
    observations=[{'record_id':r['record_id'],'source_file':'raw/original.capture','source_offset':r['source_offset'],
        'frame_kind':r['frame_kind'] if r['selected'] is True else None,'selected':r['selected'],
        'valid':r['selected'] is True and r['frame_parse_valid'] is True,'decoded':r['decoded'] if r['selected'] is True else None,
        'frame_status':r['frame_status'],'decode_issues':r['decode_issues'],
        'network_issues':r['issues'],'capture_truncated':r['capture_truncated']} for r in rows]
    core.write_csv(revision/'capture_interfaces.csv',interfaces)
    return write_table(run,revision,observations,sources=sources,
        effective_kwargs={'downlink_main_motor_rpm_scale':profile['nominal_main_motor_rpm_scale']},interface_rows=interfaces)


def report_lines(analysis):
    """Describe only tables actually generated in this analysis revision."""
    path=analysis/'protocol_field_contract.json'
    if not path.is_file():return []
    contract=core.read_json(path)
    return ['', '## Protocol field and clock roles', '',
        f"T01 describes {contract['public_fields']} public Python parser fields under `{contract['contract']}`. "
        f"Retained file observations: {contract['observed_records']}; decoded native frames: {contract['decoded_records']}.",
        f"Full source spans, types, expressions, guards, overlapping dependencies and declared units: `derived/{analysis.name}/AE-S0-02-T01.csv`; "
        'exact parser/enum/physics sources: protocol_sources/. Per-record values and all decode failures: protocol_decode_observations.json.',
        'Source declarations and file decode counts do not establish matched firmware, calibrated physical units, independent repeats or physical execution. '
        'Zero and False values remain recorded; guarded_value_records separately counts values qualified by their native validity flag.',
        'PC104/DVL counters, marked reception echo, capture timestamps and recorder clocks retain separate roles. '
        'No native boot identity, global source clock or general sensor sampling time is inferred. Frame wrap is not exact loss. '
        'Overlapping pressure/orientation and alarm/word fields are dependent aliases; current uplink/downlink fin scaling differs in source.',
        'Generic normalized-packet analysis retains its original downlink decoder scope; PCAP uses its frozen source and explicit selection profile. '
        'Bag topic/schema/log-time tables remain a separate adapter scope. field_release_authorized=false.']
