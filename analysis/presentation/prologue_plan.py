# SPDX-License-Identifier: MIT
"""SRW2 original-input-only prologue narration suppression, pure transform.
No original game code/data bundled. Leaves text, BGM, control and cleanup intact.
"""
import hashlib,struct
BOOT_SHA='da592e34cdfb8e254f2cb5f89aef9063a194cbeab6395c29278ffa21dae84928'
SCE_SHA='0a1c20426e0096b44112436fa7b881b702d09ef0becdd253487dd5dea6d6981f'
START,POLL,TABLE,END=0x2e7a,0x2e80,0x2e8c,0x2ee0
COUNT,FIRST,GROUP=8,27,377
GATES={0x8011ce30:0x800696b4,0x8011cfac:0x800dc678,
       0x801227d4:0x800dc6bc,
       0x800dc6cc:0x90820002,0x800dc6d0:0x90830001,0x800dc6d4:0x90840003,
       0x800dc6d8:0x00021200,0x800dc6dc:0x00621825,0x800dc6e0:0x00031a00,
       0x800dc6e4:0x3c020d00,0x800dc6e8:0x00822021,0x800dc6ec:0x0c015359,
       0x800dc6f0:0x00642021,0x800dc6f8:0x24026004,
       0x800696d0:0x00021400,0x800696d4:0x00021403,0x800696d8:0x00822021,
       0x800696e8:0x3402f000}
def sha(b):return hashlib.sha256(b).hexdigest()
def need(ok,msg):
 if not ok:raise ValueError(msg)
def plan(boot,sce):
 need(sha(boot)==BOOT_SHA and sha(sce)==SCE_SHA,'Exact original SRW2 inputs required')
 for pc,w in GATES.items():need(struct.unpack_from('<I',boot,pc-0x8000f800)[0]==w,'SRW2 native gate '+hex(pc))
 need(sce[START:START+6]==bytes((0xa2,0,10,1,0xa2,1)),'Mode10 opening setup')
 need(sce[POLL:POLL+5]==bytes((0x0a,1,0,0xa2,3)),'Original signal poll')
 need(sce[END:END+4]==bytes((0x62,4,0xa2,4)),'Original audio/task cleanup')
 targets=[TABLE+2*i+struct.unpack_from('<h',sce,TABLE+2*i)[0] for i in range(COUNT+2)]
 need(targets[0]==targets[-1]==END,'Default/terminal cleanup')
 patches=[]
 for i,t in enumerate(targets[1:-1]):
  need(sce[t:t+5]==bytes((0x62,0,GROUP&255,GROUP>>8,FIRST+i)),'One complete native voice request')
  need(sce[t+5]==3 and t+6+struct.unpack_from('<h',sce,t+6)[0]==POLL,'Original branch to same poll')
  slot=TABLE+2*(i+1);before=struct.unpack_from('<h',sce,slot)[0];after=before+5
  need(0<=before<251 and after<256,'Only low displacement byte changes')
  patches.append({'offset':slot,'before':before,'after':after,'landing':t+5})
 return {'schema':'srw2-prologue-narration-v1','input_sha256':SCE_SHA,'mode':10,'group':GROUP,'clips':list(range(FIRST,FIRST+COUNT)),'patches':patches,'runtime_verified':False}
def transformed_copy(boot,sce):
 report=plan(boot,sce);out=bytearray(sce)
 for p in report['patches']:out[p['offset']]=p['after']
 need({i for i,(a,b) in enumerate(zip(sce,out)) if a!=b}=={p['offset']for p in report['patches']},'Exact eight-byte scope')
 for p in report['patches']:need(p['offset']+struct.unpack_from('<h',out,p['offset'])[0]==p['landing'],'Return target')
 return bytes(out),report
