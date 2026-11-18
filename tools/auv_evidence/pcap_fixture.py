"""Small deterministic wire/capture fixtures; no interfaces or transports."""
from __future__ import annotations

import json
from pathlib import Path
import struct

from . import core
from .pcap import protocol
from .pcap_container import checksum,digest_bytes


def udp_packet(payload,*,source_port=12345,destination_port=23456,ipv6=False,fragment=False,vlan=False,linktype=1):
    source=b'\xc0\x00\x02\x01';dest=b'\xc0\x00\x02\x02';udp=struct.pack('!HHHH',source_port,destination_port,len(payload)+8,0)+payload
    if ipv6:
        src6=b'\x20\x01\x0d\xb8'+b'\0'*11+b'\x01';dst6=src6[:-1]+b'\x02'
        check=checksum(src6+dst6+struct.pack('!I',len(udp))+b'\0\0\0\x11'+udp)
        udp=udp[:6]+struct.pack('!H',check or 65535)+udp[8:]
        ip=struct.pack('!IHBB',6<<28,len(udp),17,64)+src6+dst6+udp;kind=0x86dd
    else:
        header=struct.pack('!BBHHHBBH4s4s',0x45,0,len(udp)+20,1,0x2000 if fragment else 0,64,17,0,source,dest)
        ip=header[:10]+struct.pack('!H',checksum(header))+header[12:]+udp;kind=0x800
    if linktype==101:return ip
    if linktype==113:return b'\0'*14+struct.pack('!H',kind)+ip
    if linktype==276:return struct.pack('!HHIHBB8s',kind,0,1,1,0,6,b'\0'*8)+ip
    return b'\0'*12+(struct.pack('!HHH',0x8100,7,kind) if vlan else struct.pack('!H',kind))+ip


def classic(packets,*,endian='<',nanoseconds=False,linktype=1,stamp=1_700_000_000):
    magic=0xa1b23c4d if nanoseconds else 0xa1b2c3d4;data=struct.pack(endian+'IHHIIII',magic,2,4,0,0,262144,linktype)
    for i,packet in enumerate(packets):data+=struct.pack(endian+'IIII',stamp,i*(100_000 if nanoseconds else 100),len(packet),len(packet))+packet
    return data


def block(kind,body,endian='<'):
    body+=b'\0'*((-len(body))%4);length=len(body)+12
    return struct.pack(endian+'II',kind,length)+body+struct.pack(endian+'I',length)


def option(code,value,endian='<'):
    return struct.pack(endian+'HH',code,len(value))+value+b'\0'*((-len(value))%4)


def section(endian='<',length=-1):return block(0x0a0d0d0a,struct.pack(endian+'IHHq',0x1a2b3c4d,1,0,length),endian)


def interface(endian='<',*,linktype=1,resolution=6,offset=0):
    opts=option(9,bytes([resolution]),endian)+option(14,struct.pack(endian+'q',offset),endian)+b'\0'*4
    return block(1,struct.pack(endian+'HHI',linktype,0,262144)+opts,endian)


def enhanced(packet,ticks,endian='<',iid=0):
    return block(6,struct.pack(endian+'IIIII',iid,ticks>>32,ticks&0xffffffff,len(packet),len(packet))+packet,endian)


def make(output,scenario='default'):
    output=Path(output).resolve();output.mkdir(parents=True,exist_ok=False)
    decoder,hashes=protocol();good=decoder.build_downlink_packet([0,0,0,0,0],frame_counter=7,control_mode_byte=1,work_instruction=0)
    up=decoder.build_uplink_packet(frame_counter=8,pc104_uptime_ms=10000,dvl_bi_uptime_ms=9990)
    bad=bytearray(good);bad[69]^=1
    payloads=[good,up,bytes(bad),b'unknown-protocol',good]
    packets=[udp_packet(p) for p in payloads]
    data=classic(packets)
    if scenario=='nanosecond_big_endian':data=classic(packets,endian='>',nanoseconds=True)
    elif scenario=='pcapng':data=section()+interface()+b''.join(enhanced(p,1_700_000_000_000_000+i*100) for i,p in enumerate(packets))
    elif scenario=='multi_clock':data=section()+interface()+interface(resolution=0x8a)+enhanced(packets[0],1700000000000000)+enhanced(packets[1],1700000000*1024+5,iid=1)
    elif scenario=='no_timestamps':data=section()+interface()+block(3,struct.pack('<I',len(packets[0]))+packets[0])
    elif scenario=='fragmented':data=classic([udp_packet(good,fragment=True),packets[1]])
    elif scenario=='unsupported_link':data=classic(packets,linktype=999)
    elif scenario=='empty':data=classic([])
    elif scenario=='backward_time':data=section()+interface()+enhanced(packets[0],2000001)+enhanced(packets[1],2000000)
    elif scenario=='truncated_container':data=data[:-3]
    elif scenario not in {'default','wrong_source_hash','missing_origin','wrong_profile_version','origin_alias'}:raise ValueError('unknown PCAP fixture scenario')
    source=output/'fixture.capture';source.write_bytes(data)
    profile={'schema_version':1,'profile_id':'SYNTHETIC_CURRENT_WIRE_ALL_UDP','protocol_source_hashes':hashes,
             'nominal_main_motor_rpm_scale':15.,'selectors':[{'source_id':'synthetic_wire_stream','interface_key':'*',
             'source_ip':'*','destination_ip':'*','source_port':'*','destination_port':'*','frame_kinds':['uplink','downlink']}]}
    if scenario=='wrong_profile_version':profile['protocol_source_hashes']['common/protocol.py']='0'*64
    profile_path=output/'profile.json';core.write_json(profile_path,profile)
    sid=core.uid('AES');original='SYNTHETIC_WIRE_CAPTURE_'+scenario
    witness={'schema_version':1,'source_kind':'SYNTHETIC','original_run_id':original,'session_id':sid,
             'capture_sha256':digest_bytes(data),'origin_kind':'DETERMINISTIC_CAPTURE_GENERATOR',
             'generator_script':'tools/auv_evidence/pcap_fixture.py','generator_sha256':core.digest(__file__),
             'physical_device_involvement':False,'field_release_authorized':False}
    if scenario=='origin_alias':witness['session_id']='AES__OTHER'
    witness_path=output/'origin.json';core.write_json(witness_path,witness)
    provenance={'source_kind':'SYNTHETIC','original_run_id':original,'session_id':sid,'recording_host_id':'SYNTHETIC_FIXTURE',
        'original_actuation_state':'NONE',
        'source_hashes':{str(source):digest_bytes(data)},'profile_sha256':core.digest(profile_path),
        'origin_evidence':[{'path':str(witness_path),'sha256':core.digest(witness_path)}]}
    if scenario=='wrong_source_hash':provenance['source_hashes'][str(source)]='0'*64
    if scenario=='missing_origin':provenance['origin_evidence']=[]
    provenance_path=output/'provenance.json';core.write_json(provenance_path,provenance)
    return {'source':str(source),'profile':str(profile_path),'provenance':str(provenance_path),'source_kind':'SYNTHETIC','physical_trials':0}
