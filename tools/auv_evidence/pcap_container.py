"""Bounded local PCAP/PCAPNG reader. No sockets, reassembly or clock guesses.

Container layouts: draft-ietf-opsawg-pcap-09 and pcapng-06 (work in progress).
Unknown blocks/link types stay observable; malformed framing stops explicitly.
"""
from __future__ import annotations

from collections import Counter
from fractions import Fraction
import hashlib
import ipaddress
from pathlib import Path
import struct

MAX_FILE=64*1024*1024
MAX_PACKET=1024*1024
MAX_RECORDS=100_000
MAX_BLOCKS=200_000
MAGICS={b'\xd4\xc3\xb2\xa1':('<',10**6),b'\xa1\xb2\xc3\xd4':('>',10**6),
        b'\x4d\x3c\xb2\xa1':('<',10**9),b'\xa1\xb2\x3c\x4d':('>',10**9)}


def digest_bytes(data):return hashlib.sha256(data).hexdigest()


def time_fields(ticks,denominator,offset=0):
    if ticks is None:return {'capture_ticks':None,'capture_time_num':None,'capture_time_den':None,'capture_time_ns':None}
    stamp=Fraction(ticks,denominator)+offset;ns=stamp*10**9
    return {'capture_ticks':str(ticks),'capture_time_num':str(stamp.numerator),
            'capture_time_den':str(stamp.denominator),'capture_time_ns':str(ns.numerator) if ns.denominator==1 else None}


def timestamp(record):
    return Fraction(int(record['capture_time_num']),int(record['capture_time_den'])) if record['capture_time_num'] is not None else None


def options(data,endian):
    """Validate TLVs, retain bytes privately for recognized interpretation."""
    out={};pos=0
    while pos<len(data):
        if len(data)-pos<4:raise ValueError('truncated pcapng option header')
        code,size=struct.unpack_from(endian+'HH',data,pos);pos+=4
        if code==0:
            if size or any(data[pos:]):raise ValueError('invalid pcapng end-of-options/padding')
            return out
        padded=(size+3)&~3
        if pos+padded>len(data):raise ValueError('pcapng option exceeds block')
        out.setdefault(code,[]).append(data[pos:pos+size]);pos+=padded
    return out


def one_option(opts,code,size=None,default=None):
    values=opts.get(code,[])
    if len(values)>1:raise ValueError('duplicate singleton pcapng option '+str(code))
    if not values:return default
    if size is not None and len(values[0])!=size:raise ValueError('wrong pcapng option size '+str(code))
    return values[0]


class Capture:
    def __init__(self,path):
        self.path=Path(path).resolve();self.interfaces={};self.sections=[];self.blocks=[];self.records=[]
        self.error=None;self.format=None;self.offset=0
        if not self.path.is_file():raise ValueError('local regular capture file required')
        if self.path.stat().st_size>MAX_FILE:raise ValueError('capture exceeds 64MiB bound; no truncation')
        with self.path.open('rb') as f:self.data=f.read(MAX_FILE+1)
        if len(self.data)>MAX_FILE:raise ValueError('capture grew beyond bound')
        self.sha256=digest_bytes(self.data)
        if self.data.startswith(b'version https://git-lfs.github.com/spec/v1'):raise ValueError('BLOCKED_DATA: capture is an unfetched LFS pointer')

    def _packet(self,key,offset,captured,original,ticks,block_offset,**extra):
        interface=self.interfaces[key]
        if not 0<=captured<=MAX_PACKET or captured>original or offset+captured>len(self.data):raise ValueError('invalid captured/original packet length')
        if interface['snaplen'] and captured>interface['snaplen']:raise ValueError('captured length exceeds declared snaplen')
        if len(self.records)>=MAX_RECORDS:raise ValueError('capture exceeds record bound')
        record={'packet_index':len(self.records),'interface_key':key,'block_offset':block_offset,
            'source_offset':offset,'captured_length':captured,'original_length':original,
            'capture_truncated':captured<original,'packet_sha256':digest_bytes(self.data[offset:offset+captured]),
            **time_fields(ticks,int(interface['ticks_per_second']),int(interface['offset_seconds'])),**extra}
        self.records.append(record)

    def _classic(self):
        if len(self.data)<24:raise ValueError('truncated PCAP file header')
        endian,den=MAGICS[self.data[:4]]
        major,minor,reserved1,reserved2,snaplen,network=struct.unpack_from(endian+'HHIIII',self.data,4)
        if (major,minor)!=(2,4):raise ValueError('only PCAP version 2.4 supported')
        if not snaplen:raise ValueError('zero classic PCAP snaplen')
        if network & 0x0bff0000:raise ValueError('nonzero PCAP reserved link-info bits')
        key='0:0';self.format='PCAP';self.sections=[{'section':0,'endian':endian,'version':[major,minor],'reserved_native':[reserved1,reserved2]}]
        self.interfaces[key]={'section':0,'interface_id':0,'linktype':network&0xffff,'snaplen':snaplen,
            'ticks_per_second':str(den),'offset_seconds':'0','fcs_bits':((network>>28)*16 if network&(1<<26) else None),'options':[]}
        pos=24
        while pos<len(self.data):
            self.offset=pos
            if len(self.data)-pos<16:raise ValueError('truncated PCAP record header')
            seconds,subsec,cap,wire=struct.unpack_from(endian+'IIII',self.data,pos)
            if subsec>=den:raise ValueError('PCAP subsecond field outside declared precision')
            self._packet(key,pos+16,cap,wire,seconds*den+subsec,pos)
            pos+=16+cap
        self.offset=pos

    def _ng(self):
        self.format='PCAPNG';pos=0;section=-1;endian=None;section_end=None;ids=[]
        while pos<len(self.data):
            self.offset=pos
            if len(self.blocks)>=MAX_BLOCKS:raise ValueError('pcapng block count bound exceeded')
            if len(self.data)-pos<12:raise ValueError('truncated pcapng block header')
            is_shb=self.data[pos:pos+4]==b'\x0a\x0d\x0d\x0a'
            if is_shb:
                if section_end is not None and pos!=section_end:raise ValueError('declared section length does not reach next section')
                magic=self.data[pos+8:pos+12]
                if magic==b'\x4d\x3c\x2b\x1a':endian='<'
                elif magic==b'\x1a\x2b\x3c\x4d':endian='>'
                else:raise ValueError('invalid pcapng byte-order magic')
            if endian is None:raise ValueError('pcapng must start with section header')
            kind,size=struct.unpack_from(endian+'II',self.data,pos)
            if size<12 or size%4 or size>MAX_PACKET+65536 or pos+size>len(self.data):raise ValueError('invalid/truncated/oversized pcapng block length')
            if struct.unpack_from(endian+'I',self.data,pos+size-4)[0]!=size:raise ValueError('pcapng repeated block length mismatch')
            if not is_shb and section_end is not None and pos+size>section_end:raise ValueError('block crosses declared section boundary')
            body=self.data[pos+8:pos+size-4]
            self.blocks.append({'offset':pos,'type':kind,'length':size,'sha256':digest_bytes(self.data[pos:pos+size])})
            if is_shb:
                if len(body)<16:raise ValueError('short pcapng section header')
                major,minor,length=struct.unpack_from(endian+'HHq',body,4)
                if (major,minor)!=(1,0):raise ValueError('only pcapng section version 1.0 supported')
                if length < -1 or length>=0 and length%4:raise ValueError('invalid pcapng section length')
                options(body[16:],endian);section+=1;ids=[]
                if section>=64:raise ValueError('section count bound exceeded')
                section_end=None if length==-1 else pos+size+length
                if section_end is not None and section_end>len(self.data):raise ValueError('section length exceeds file')
                self.sections.append({'section':section,'endian':endian,'version':[major,minor],'declared_length':str(length)})
            elif kind==1:
                if len(body)<8 or len(ids)>=64:raise ValueError('short IDB or interface count exceeded')
                link,reserved,snap=struct.unpack_from(endian+'HHI',body)
                if reserved:raise ValueError('nonzero IDB reserved field')
                opts=options(body[8:],endian);res=one_option(opts,9,1,b'\x06')[0]
                base,exponent=(2,res&127) if res&128 else (10,res)
                if exponent>63:raise ValueError('timestamp precision exponent bound exceeded')
                offset=struct.unpack(endian+'q',one_option(opts,14,8,b'\0'*8))[0]
                fcs=one_option(opts,13,1)
                key=f'{section}:{len(ids)}';ids.append(key)
                self.interfaces[key]={'section':section,'interface_id':len(ids)-1,'linktype':link,'snaplen':snap,
                    'ticks_per_second':str(base**exponent),'offset_seconds':str(offset),'tsresol_native':res,
                    'fcs_bits':fcs[0] if fcs else None,
                    'options':[{'code':code,'length':len(v),'sha256':digest_bytes(v)} for code,vs in opts.items() for v in vs]}
            elif kind in (6,2):
                if len(body)<20:raise ValueError('short enhanced/obsolete packet block')
                if kind==6:iid,high,low,cap,wire=struct.unpack_from(endian+'IIIII',body)
                else:iid,drops,high,low,cap,wire=struct.unpack_from(endian+'HHIIII',body)
                if iid>=len(ids):raise ValueError('packet references absent interface')
                padded=(cap+3)&~3
                if cap>MAX_PACKET or 20+padded>len(body):raise ValueError('packet data exceeds block/bound')
                opts=options(body[20+padded:],endian);flags=one_option(opts,2,4)
                flagword=struct.unpack(endian+'I',flags)[0] if flags else None
                self._packet(ids[iid],pos+28,cap,wire,(high<<32)|low,pos,
                    epb_flags_native=flagword,obsolete_drop_count=(drops if kind==2 and drops!=65535 else None))
            elif kind==3:
                if not ids or len(body)<4:raise ValueError('SPB requires interface zero and original length')
                wire=struct.unpack_from(endian+'I',body)[0];snap=self.interfaces[ids[0]]['snaplen'];cap=min(wire,snap) if snap else wire
                if ((cap+3)&~3)!=len(body)-4:raise ValueError('SPB data length inconsistent with snaplen/original')
                self._packet(ids[0],pos+12,cap,wire,None,pos)
            elif kind==5:
                if len(body)<12:raise ValueError('short interface statistics block')
                iid,high,low=struct.unpack_from(endian+'III',body)
                if iid>=len(ids):raise ValueError('statistics reference absent interface')
                opts=options(body[12:],endian);stats={}
                for code in (4,5,6,7,8):
                    value=one_option(opts,code,8)
                    if value is not None:stats[str(code)]=str(struct.unpack(endian+'Q',value)[0])
                self.blocks[-1]['statistics']={'interface_key':ids[iid],'native_counts':stats,**time_fields((high<<32)|low,int(self.interfaces[ids[iid]]['ticks_per_second']),int(self.interfaces[ids[iid]]['offset_seconds']))}
            # Unknown blocks (including secrets) remain in the frozen original;
            # only their type/offset/length/hash are exported.
            pos+=size
        if section_end is not None and pos!=section_end:raise ValueError('final section length mismatch')
        self.offset=pos

    def parse(self):
        try:
            if self.data[:4] in MAGICS:self._classic()
            elif self.data[:4]==b'\x0a\x0d\x0d\x0a':self._ng()
            else:raise ValueError('unsupported capture signature; no extension guessing')
        except (ValueError,struct.error,IndexError) as exc:
            self.error={'offset':self.offset,'type':type(exc).__name__,'message':str(exc)}
        return self

    def inventory(self):
        return {'source_path':str(self.path),'sha256':self.sha256,'bytes':len(self.data),'format':self.format,
                'read_status':'FAIL' if self.error else 'PASS','read_error':self.error,'parsed_through_offset':self.offset,
                'complete_file_parsed':not self.error,'packet_count':len(self.records),'interfaces':self.interfaces,
                'sections':self.sections,'blocks':self.blocks,'source_kind':'UNVERIFIED',
                'unknown_block_types':dict(Counter(str(b['type']) for b in self.blocks if b['type'] not in {0x0a0d0d0a,1,2,3,5,6}))}


def checksum(data):
    if len(data)%2:data+=b'\0'
    total=sum(struct.unpack('!'+str(len(data)//2)+'H',data))
    while total>>16:total=(total&65535)+(total>>16)
    return (~total)&65535


def datagram(packet,linktype):
    """Decode bounded Ethernet/VLAN, Linux SLL1/2, RAW and IPv4/IPv6 UDP.

    Fragmented/encrypted/unsupported traffic is inventoried, never reassembled.
    Checksums describe captured bytes; offload/delivery validity is not inferred.
    """
    result={'network_status':'UNSUPPORTED_LINKTYPE','source_ip':None,'destination_ip':None,
            'source_port':None,'destination_port':None,'ip_version':None,'payload':None,
            'ip_checksum':'NOT_APPLICABLE','udp_checksum':'NOT_CHECKED','issues':[]}
    try:
        if linktype==1:
            if len(packet)<14:raise ValueError('short Ethernet header')
            proto=int.from_bytes(packet[12:14],'big');pos=14;tags=[]
            while proto in (0x8100,0x88a8,0x9100):
                if len(tags)>=4 or len(packet)<pos+4:raise ValueError('short/excessive VLAN tags')
                tags.append(int.from_bytes(packet[pos:pos+2],'big'));proto=int.from_bytes(packet[pos+2:pos+4],'big');pos+=4
            result['vlan_tci']=tags
        elif linktype==113:
            if len(packet)<16:raise ValueError('short Linux SLL header')
            proto=int.from_bytes(packet[14:16],'big');pos=16
        elif linktype==276:
            if len(packet)<20:raise ValueError('short Linux SLL2 header')
            proto=int.from_bytes(packet[:2],'big');pos=20;result['sll2_ifindex']=int.from_bytes(packet[4:8],'big')
        elif linktype in (101,228,229):
            pos=0
            if not packet:raise ValueError('empty raw IP packet')
            version=packet[0]>>4;proto=0x800 if version==4 else 0x86dd if version==6 else 0
            if version not in (4,6):raise ValueError('invalid raw IP version')
            if linktype in (228,229) and version!={228:4,229:6}[linktype]:raise ValueError('linktype/IP version mismatch')
        else:return result
        data=packet[pos:]
        if proto not in (0x800,0x86dd):result['network_status']='NON_IP';return result
        if proto==0x800:
            if len(data)<20 or data[0]>>4!=4:raise ValueError('short/invalid IPv4 header')
            ihl=(data[0]&15)*4;total=int.from_bytes(data[2:4],'big')
            if ihl<20 or ihl>len(data) or total<ihl or total>len(data):raise ValueError('invalid/truncated IPv4 lengths')
            result.update(ip_version=4,source_ip=str(ipaddress.ip_address(data[12:16])),destination_ip=str(ipaddress.ip_address(data[16:20])))
            result['ip_checksum']='VALID' if checksum(data[:ihl])==0 else 'INVALID_IN_CAPTURE'
            if result['ip_checksum']!='VALID':result['issues'].append('IP_CHECKSUM_INVALID_IN_CAPTURE_OFFLOAD_NOT_ESTABLISHED')
            opt=20
            while opt<ihl:
                code=data[opt]
                if code==0:break
                if code==1:opt+=1;continue
                if opt+2>ihl or data[opt+1]<2 or opt+data[opt+1]>ihl:raise ValueError('malformed IPv4 options')
                if code in (131,137):result['network_status']='SOURCE_ROUTING_NOT_SUPPORTED';return result
                opt+=data[opt+1]
            frag=int.from_bytes(data[6:8],'big')
            if frag&0x3fff:result['network_status']='FRAGMENTED_IP_NOT_REASSEMBLED';return result
            next_header=data[9];transport=data[ihl:total];pseudo=data[12:20]+b'\0\x11'
        else:
            if len(data)<40 or data[0]>>4!=6:raise ValueError('short/invalid IPv6 header')
            length=int.from_bytes(data[4:6],'big')
            if not length:result['network_status']='IPV6_JUMBOGRAM_NOT_SUPPORTED';return result
            if 40+length>len(data):raise ValueError('truncated IPv6 payload')
            result.update(ip_version=6,source_ip=str(ipaddress.ip_address(data[8:24])),destination_ip=str(ipaddress.ip_address(data[24:40])))
            next_header=data[6];pos=40;limit=40+length;extensions=0
            while next_header in (0,43,60,51):
                if next_header==43:result['network_status']='SOURCE_ROUTING_NOT_SUPPORTED';return result
                if extensions>=8 or pos+2>limit:raise ValueError('short/excessive IPv6 extension chain')
                size=(data[pos+1]+2)*4 if next_header==51 else (data[pos+1]+1)*8
                if pos+size>limit:raise ValueError('IPv6 extension exceeds payload')
                next_header=data[pos];pos+=size;extensions+=1
            if next_header==44:result['network_status']='FRAGMENTED_IP_NOT_REASSEMBLED';return result
            if next_header==50:result['network_status']='ENCRYPTED_IP_NOT_DECODED';return result
            transport=data[pos:limit];pseudo=data[8:40]
        if next_header!=17:result['network_status']='NON_UDP';return result
        if len(transport)<8:raise ValueError('short UDP header')
        src,dst,length,native_check=struct.unpack_from('!HHHH',transport)
        result.update(source_port=src,destination_port=dst,udp_length=length)
        if length<8 or length!=len(transport):raise ValueError('UDP length differs from complete IP payload')
        pseudo+=struct.pack('!H',length) if result['ip_version']==4 else struct.pack('!I',length)+b'\0\0\0\x11'
        result['udp_checksum']=('NOT_PRESENT_IPV4' if result['ip_version']==4 else 'INVALID_ZERO_IPV6') if native_check==0 else 'VALID' if checksum(pseudo+transport)==0 else 'INVALID_IN_CAPTURE'
        if result['udp_checksum'].startswith('INVALID'):result['issues'].append('UDP_CHECKSUM_INVALID_IN_CAPTURE_OFFLOAD_NOT_ESTABLISHED')
        result.update(network_status='UDP',payload=transport[8:])
    except (ValueError,IndexError,struct.error) as exc:
        result.update(network_status='MALFORMED_OR_TRUNCATED_NETWORK',payload=None);result['issues'].append(str(exc))
    return result
