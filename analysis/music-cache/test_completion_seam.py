"""Regression for SRW2's shared status-store entry; actual original instructions."""
from pathlib import Path
import struct,hashlib,json
from collections import defaultdict
import build_component as b,mips_model as m
root=Path(__import__('os').environ.get('SRW2_WORK_ROOT',str(Path(__file__).resolve().parents[2])));raw=(root/'private/identity/BOOT.bin').read_bytes();parts,report,_,_=b.emit(raw)
words=m.words(raw[2048:],0x80010000)
# Scan all direct jumps/calls/conditional branches in pinned BOOT for middle entry.
incoming={pc:[] for pc in (0x8005a248,0x8005a24c,0x8005a250)}
for pc,w in words.items():
 op=w>>26;t=None
 if op in (2,3):t=((pc+4)&0xf0000000)|((w&0x3ffffff)<<2)
 elif op in (1,4,5,6,7):im=w&65535;t=pc+4+(im if im<32768 else im-65536)*4
 if t in incoming:incoming[t].append(pc)
assert incoming=={0x8005a248:[],0x8005a24c:[],0x8005a250:[0x80059ad4]},incoming
assert words[0x8005a250]==0xac430000
patches={pc:new for pc,old,new in report['patches']}
assert 0x8005a250 not in patches and patches[0x8005a24c]==words[0x8005a248]
assert words[0x80059ad8]==0x24030080

def run(patched,job):
 code=dict(words)
 if patched:
  for _,base,blob in parts:code.update(m.words(blob,base))
  code.update(patches)
 c=m.Machine(code,0x80059ab0,[i*0x10101 for i in range(32)]);c.memory=defaultdict(int);c.r[29]=0x801ff000
 c.put(0x8014ffc8,job);c.put(0x8014ffc4,4);c.put(0x80155510+job*36,0x84)
 # An unrelated pending capture must survive this non-success route unchanged.
 for i in range(80):c.put(b.STATE+i,(i*17+1)&255,1)
 n=100
 while c.pc!=0x8005a474 and n:c.step();n-=1
 assert n and not c.load_hazards
 assert c.get(0x80155510+job*36)==0x80 and c.get(0x8014ffc4)==3
 assert all(pc<0x80200000 for pc in c.executed)
 return c.r,dict(c.memory),c.writes
for job in range(8):assert run(False,job)==run(True,job)
print(json.dumps({'status':'PASS','shared_store_preserved':True,'all_eight_job_slots_differential':True,'middle_direct_entry_scan':{hex(k):[hex(v)for v in a]for k,a in incoming.items()},'native_game_execution':False},indent=2))
# Execute actual SDK ReadSync return predicate (after CdSync call): auxiliary
# pending flag forces busy1 even when the remaining count held in s0 is zero.
for aux,remaining,expected in [(0,0,0),(1,0,1),(1,3,3),(0,3,3)]:
 c=m.Machine(words,0x80100090,[0]*32);c.memory=defaultdict(int);c.r[18]=0x80124c04;c.r[16]=remaining;c.put(0x80124c04,aux)
 while c.pc!=0x801000ac:c.step()
 assert c.r[2]==expected and not c.load_hazards
print('PASS actual SDK ReadSync auxiliary pending predicate (4 cases)')
