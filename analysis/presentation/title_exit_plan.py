"""SRW2 stage exit only: preserve cleanup, remove its darken/brighten pair.
Pure original-authenticated delta proposal; no ROM writer or repo modification.
"""
import hashlib,struct
BOOT_SHA='da592e34cdfb8e254f2cb5f89aef9063a194cbeab6395c29278ffa21dae84928'
EFF_SHA='1e1a818124aa43742f56e03d700c3f02dc9b7872ba163a09d87a70ac166da383'
GATES={0x8011ce30:0x800696b4,0x800696d8:0x00822021,0x800696e0:0xac24b1e8,0x800696e8:0x3402f000,
0x80122508:0x800d90e8,0x8012250c:0x800d92dc,
0x800d9148:0x30820001,0x800d9154:0x24026002,0x800d9244:0x00641023,
0x800d93c8:0x00431021,0x800d93d4:0x2c420100,0x800d9448:0x0c017ce2,
0x8005f514:0x00e51023,0x8005f544:0x00000000}
SITES=(('eff',0x182e,bytes((0x70,0x47,16))),('boot',0x80010c8f-0x8000f800,bytes((0x70,0x46,16))))
def need(v,s):
 if not v:raise ValueError(s)
def sha(b):return hashlib.sha256(b).hexdigest()
def plan(boot,eff):
 need(sha(boot)==BOOT_SHA and sha(eff)==EFF_SHA,'Exact original SRW2 inputs required')
 for pc,w in GATES.items():need(struct.unpack_from('<I',boot,pc-0x8000f800)[0]==w,'Native gate '+hex(pc))
 need(eff[0x1824:0x1832]==bytes((0x69,0x14,0x81,0x1f,0x62,1,0x6a,0x15,0x69,0,0x70,0x47,16,8)),'Full original cleanup handshake')
 need(boot[0x80010c87-0x8000f800:0x80010c98-0x8000f800]==bytes.fromhex('06 e4 fe ff ff 80 0a 01 70 46 10 80 02 3f 81 0d 00'),'Post-title caller context')
 patches=[]
 for owner,off,pre in SITES:
  need((boot if owner=='boot' else eff)[off:off+3]==pre,'Exact exit command')
  patches.append((owner,off,pre,bytes((3,2,0))))
 return patches,{'schema':'srw2-title-exit-v2-proposal','sites':[{'owner':o,'offset':p,'bytes':3}for o,p,_ in SITES],
 'retained':['signal20/wait21','cleanup4/wait4','signal0/root-end','main wait0','main return08','map draw ON','later resource setup','entry fade46','later fade46 at10CC1','all unrelated fades'],
 'removed':'only title-exit darken47 and immediately following brighten46','runtime_verified':False}
def transformed_copy(boot,eff):
 patches,r=plan(boot,eff);out={'boot':bytearray(boot),'eff':bytearray(eff)}
 for owner,off,pre,post in patches:out[owner][off:off+3]=post
 for owner,src in [('boot',boot),('eff',eff)]:
  allowed={p+i for o,p,_ in SITES if o==owner for i in range(3)}
  need(len(src)==len(out[owner]) and {i for i,(x,y)in enumerate(zip(src,out[owner])) if x!=y}==allowed,'Exact six-byte proposal')
 return bytes(out['boot']),bytes(out['eff']),r
