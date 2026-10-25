# SPDX-License-Identifier: MIT
"""SRW2 exact-original, read-only media planner. No media written by this module.

BUILD authentication is caller supplied; its gameplay semantics need independent
review. Replacement allowlist and whole input hashes prevent cross-title use.
"""
import hashlib,json,os,stat,struct
from pathlib import Path
import sector_math as s
RAW, DATA = 2352,2048
TRACK1_SHA='010e981ab2a1df3e44dce47d22193431035fffb6cb9a4f70e337f856f4569ba9'
TRACK2_SHA='2fbf5a94ffc8b475741529c4a95d580c937ca37db31db227e0d6c7a917a1e95f'
BOOT_SHA='da592e34cdfb8e254f2cb5f89aef9063a194cbeab6395c29278ffa21dae84928'
DATA_SECTORS=232520
VOLUME=246170
FREE_BEGIN,FREE_END=232370,232519
LAST_SHA='d65abce546d93880bdcaf65e42e2b4f68bb5f66e886ece1e93b06efcab0c470c'
BOOT_NAME='SRW2MOD.EXE'
CUE=b'FILE "track1.bin" BINARY\n  TRACK 01 MODE2/2352\n    INDEX 01 00:00:00\nFILE "track2.bin" BINARY\n  TRACK 02 AUDIO\n    INDEX 00 00:00:00\n    INDEX 01 00:02:00\n'
CUE_SHA=hashlib.sha256(CUE).hexdigest()
ALLOWED=('SLPS_024.06','SECOND/2_SCE.BIN','SECOND/MAP_EFF.BIN')
need=s.need

def sha(b):return hashlib.sha256(b).hexdigest()
def regular(path):
 p=Path(os.path.abspath(path));need(p.resolve()==p,'Unaliased input')
 fd=os.open(p,os.O_RDONLY|os.O_NOFOLLOW)
 if not stat.S_ISREG(os.fstat(fd).st_mode):os.close(fd);raise ValueError('Regular input required')
 return os.fdopen(fd,'rb')
def fingerprint(f):
 x=os.fstat(f.fileno());return x.st_dev,x.st_ino,x.st_size,x.st_mtime_ns,x.st_ctime_ns

def hashfile(f):
 f.seek(0);h=hashlib.sha256()
 for b in iter(lambda:f.read(1048576),b''):h.update(b)
 return h.hexdigest()
def read_regular_bytes(p):
 with regular(p)as f:
  before=fingerprint(f);b=f.read();need(before==fingerprint(f),'Input changed');return b

def readsector(f,lba):
 need(0<=lba<DATA_SECTORS,'Data-only sector');f.seek(lba*RAW);b=f.read(RAW);need(len(b)==RAW,'Complete sector');return b

def readfile(f,row):
 need(not row['directory'] and row['size']<=4*1024*1024,'Small regular file')
 return b''.join(s.validate_sector(readsector(f,l),l) for l in range(row['lba'],row['lba']+(row['size']+DATA-1)//DATA))[:row['size']]

def inventory(f):
 p=s.validate_sector(readsector(f,16),16)
 need(p[:7]==b'\x01CD001\x01' and p[40:72].rstrip()==b'SLPS_02406','Original SRW2 PVD')
 need(s.both(p,80,4)==VOLUME and s.both(p,128,2)==DATA,'Original volume geometry')
 root=s.record(p[156:156+p[156]]);need((root['lba'],root['size'])==(22,2048),'Original root')
 need(s.validate_sector(readsector(f,17),17)[:7]==b'\xffCD001\x01','Terminator')
 found={};seen=set()
 def walk(r,prefix):
  key=r['lba'],r['size'];need(key not in seen and len(seen)<32,'Directory cycle');seen.add(key)
  data=b''.join(s.validate_sector(readsector(f,l),l) for l in range(r['lba'],r['lba']+(r['size']+DATA-1)//DATA))[:r['size']]
  for row in s.directory_records(data):
   if row['id'] in (b'\0',b'\1'):continue
   name=prefix+row['id'].decode('ascii').removesuffix(';1');need(name not in found,'Duplicate owner')
   found[name]={k:row[k] for k in ('lba','size','directory')}
   need(row['lba']+(row['size']+DATA-1)//DATA<=VOLUME,'Extent bounds')
   if row['directory']:walk(row,name+'/')
 walk(root,'')
 need(len(found)==25 and all(k in found for k in ALLOWED) and 'NULL.DA' in found,'SRW2 inventory')
 need(sha(readfile(f,found['SLPS_024.06']))==BOOT_SHA,'Original BOOT')
 return found

def bi(n):return n.to_bytes(4,'little')+n.to_bytes(4,'big')
def root_edit(data,extents,system_size):
 s.directory_records(data);rows=[];pos=0
 while data[pos]:n=data[pos];rows.append(data[pos:pos+n]);pos+=n
 need(not any(data[pos:]),'Zero root spare');old={r[33:33+r[32]]:r for r in rows[2:]}
 need(len(old)==len(rows)-2 and list(old)==sorted(old),'Unique sorted root')
 sys=old[b'SYSTEM.CNF;1'];new=dict(old);new[b'SYSTEM.CNF;1']=sys[:10]+bi(system_size)+sys[18:]
 for name,(lba,size) in extents.items():
  ident=(name+';1').encode();need(name in (BOOT_NAME,'SKIP.BIN') and ident not in new,'New unique boot/core')
  n=33+len(ident)+(len(ident)%2==0);r=bytearray(n);r[0]=n;r[2:10]=bi(lba);r[10:18]=bi(size);r[18:25]=sys[18:25];r[28:32]=b'\1\0\0\1';r[32]=len(ident);r[33:33+len(ident)]=ident;new[ident]=bytes(r)
 out=b''.join(rows[:2]+[new[k] for k in sorted(new)])
 need(len(out)<=DATA,'Root capacity')
 for k,v in old.items():need(new[k]==(v[:10]+bi(system_size)+v[18:] if k==b'SYSTEM.CNF;1' else v),'Preserve old root entries')
 return out.ljust(DATA,b'\0'),len(out)

def directory_size_edit(data,ident,lba,old_size,new_size):
 need(new_size>=old_size and (old_size+DATA-1)//DATA==(new_size+DATA-1)//DATA,'Same allocation only')
 s.directory_records(data);out=bytearray(data);pos=0;hits=[]
 while pos<len(data):
  n=data[pos]
  if not n:pos=(pos//DATA+1)*DATA;continue
  r=s.record(data[pos:pos+n])
  if r['id']==ident:
   need(not r['directory'] and r['lba']==lba and r['size']==old_size,'Exact directory target');hits.append(pos);out[pos+10:pos+18]=bi(new_size)
  pos+=n
 need(len(hits)==1,'Unique size edit');at=hits[0]
 need(out[:at+10]==data[:at+10] and out[at+18:]==data[at+18:],'Only size metadata changed')
 return bytes(out)

def file_payloads(f,row,old,new):
 need(len(old)==row['size'] and len(new)>=len(old) and (len(old)+DATA-1)//DATA==(len(new)+DATA-1)//DATA,'Same file allocation')
 out={}
 for i in range((len(old)+DATA-1)//DATA):
  lba=row['lba']+i;payload=s.validate_sector(readsector(f,lba),lba);original=old[i*DATA:(i+1)*DATA];chunk=new[i*DATA:(i+1)*DATA]
  need(payload[:len(original)]==original,'Original payload')
  if len(new)>len(old) and i==(len(old)-1)//DATA:need(not any(payload[len(original):]),'Zero append padding')
  updated=chunk+payload[len(chunk):]
  if updated!=payload:out[lba]=updated
 return out

def artifact(core_dir,filename,expected):
 need(isinstance(filename,str) and Path(filename).name==filename and filename not in ('','.','..'),'Artifact basename only')
 b=read_regular_bytes(core_dir/filename);need(sha(b)==expected,'Artifact SHA');return b

def prepare(track1,track2,core_dir,expected_build_sha):
 core_dir=Path(core_dir);raw=read_regular_bytes(core_dir/'BUILD.json');need(sha(raw)==expected_build_sha,'Reviewed BUILD hash');build=json.loads(raw)
 need(build['schema']=='srw2-integrated-build-v1' and build['boot_sha256']==BOOT_SHA and build['whole_core_layout_reviewed'] is True,'Reviewed SRW2 BUILD')
 core=artifact(core_dir,'CORE.bin',build['core_sha256']);wrapper=artifact(core_dir,'WRAP.EXE',build['wrapper_sha256'])
 need(len(core)==65536 and len(wrapper)==38912,'Bounded core/wrapper')
 need(wrapper[:8]==b'PS-X EXE' and struct.unpack_from('<IIII',wrapper,0x10)==(0x801e8000,0,0x801e0000,36864),'Wrapper load geometry')
 need(b'cdrom:\\SLPS_024.06;1\0' in wrapper and b'cdrom:\\SKIP.BIN;1\0' in wrapper,'SRW2 wrapper names')
 replacements=build.get('replacements',[]);need(len(replacements)<=3 and len({r['iso_path'] for r in replacements})==len(replacements),'Unique replacement list')
 payloads={};sources=[]
 for r in replacements:
  need(r['iso_path'] in ALLOWED,'Approved replacement owner');sources.append((r,artifact(core_dir,r['artifact'],r['sha256'])))
 extents={BOOT_NAME:(FREE_BEGIN,len(wrapper)),'SKIP.BIN':(FREE_BEGIN+19,len(core))};end=FREE_BEGIN+51
 with regular(track1) as f,regular(track2) as a:
  fps=[fingerprint(x)for x in (f,a)];need(fps[0][2]==DATA_SECTORS*RAW and hashfile(f)==TRACK1_SHA,'Original track1');need(fps[1][2]==13650*RAW and hashfile(a)==TRACK2_SHA,'Original audio')
  entries=inventory(f);owners=[(0,23)]+[(r['lba'],r['lba']+(r['size']+DATA-1)//DATA)for r in entries.values()]
  need(end<=FREE_END and all(end<=lo or hi<=FREE_BEGIN for lo,hi in owners),'Unowned new extents')
  system=readfile(f,entries['SYSTEM.CNF']);need(system.count(b'SLPS_024.06')==1 and system.count(b'BOOT=')==1,'Single original BOOT')
  new_sys=system.replace(b'SLPS_024.06',BOOT_NAME.encode());need(len(new_sys)<DATA,'Bounded system')
  root,used=root_edit(s.validate_sector(readsector(f,22),22),extents,len(new_sys));payloads={22:root,entries['SYSTEM.CNF']['lba']:new_sys.ljust(DATA,b'\0')}
  for name,blob in [(BOOT_NAME,wrapper),('SKIP.BIN',core)]:
   start,_=extents[name]
   for i in range((len(blob)+DATA-1)//DATA):payloads[start+i]=blob[i*DATA:(i+1)*DATA].ljust(DATA,b'\0')
  target_sha=BOOT_SHA;replace_report=[]
  for r,new in sources:
   row=entries[r['iso_path']];old=readfile(f,row);need(sha(old)==r['original_sha256'],'Replacement exact original')
   if r['iso_path']=='SLPS_024.06':
    need(len(new)==len(old) and new[:2048]==old[:2048],'BOOT header/extent preserved');target_sha=sha(new)
   if len(new)!=len(old):
    need(r['iso_path']=='SECOND/MAP_EFF.BIN','Only MAP effect may append within allocation')
    dr=entries['SECOND'];d=s.validate_sector(readsector(f,dr['lba']),dr['lba']);newdir=directory_size_edit(d,b'MAP_EFF.BIN;1',row['lba'],len(old),len(new));need(dr['lba'] not in payloads,'Directory collision');payloads[dr['lba']]=newdir
   for l,payload in file_payloads(f,row,old,new).items():need(l not in payloads,'Replacement overlap');payloads[l]=payload
   replace_report.append({'iso_path':r['iso_path'],'original_sha256':sha(old),'sha256':sha(new),'bytes':len(new)})
  need(build['loader_contract']['target_sha256']==target_sha,'Wrapper exact final target contract')
  pairs={};rows=[]
  for lba,payload in sorted(payloads.items()):
   old=readsector(f,lba);new=bytearray(old)
   if FREE_BEGIN<=lba<end:
    need(old[:12]==s.SYNC and old[12:15]==s.address(lba) and old[15]==2 and not any(old[16:2072]) and s.regenerated(old)==old,'Unowned zero sector with parity')
    mode=0x89 if lba in (FREE_BEGIN+18,end-1)else 0x08;new[16:24]=bytes((0,0,mode,0))*2
   else:s.validate_sector(old,lba)
   new[24:2072]=payload;new=s.regenerated(new);need(s.validate_sector(new,lba)==payload,'Valid new sector');need(old!=new,'Nonempty sector change')
   pairs[lba]=(old,new);rows.append({'lba':lba,'before_sha256':sha(old),'after_sha256':sha(new)})
  need(FREE_END not in pairs and sha(readsector(f,FREE_END))==LAST_SHA,'Original final parity exception')
  need([fingerprint(x)for x in (f,a)]==fps,'Original input stability')
 return {'schema':'srw2-media-plan-v1','build_sha256':expected_build_sha,'boot_filename':BOOT_NAME,'duckstation_id':'SRW2MODEXE','track1_sectors':DATA_SECTORS,'track2_sectors':13650,'volume_sectors':VOLUME,'audio_index01_lba':232670,'track1_sha256':TRACK1_SHA,'track2_sha256':TRACK2_SHA,'cue_sha256':CUE_SHA,'new_extents':extents,'root_bytes_used':used,'root_bytes_spare':DATA-used,'preserved_last_data_sector_sha256':LAST_SHA,'target_boot_sha256':target_sha,'replacements':replace_report,'changed_sectors':rows,'runtime_verified':False,'media_written':False},pairs

if __name__=='__main__':
 import argparse
 a=argparse.ArgumentParser(description=__doc__)
 for k in ('track1','track2','core-dir'):a.add_argument('--'+k,type=Path,required=True)
 a.add_argument('--expected-build-sha256',required=True);x=a.parse_args()
 report,_=prepare(x.track1,x.track2,x.core_dir,x.expected_build_sha256)
 print(json.dumps(report,indent=2,sort_keys=True))
