# SPDX-License-Identifier: MIT
"""SRW2-only conservative stage-title recipe; retains every sprite/job.
No English or character suppression claim: attribution requires separate proof.
"""
import hashlib,struct
BOOT_SHA='da592e34cdfb8e254f2cb5f89aef9063a194cbeab6395c29278ffa21dae84928'
EFF_SHA='1e1a818124aa43742f56e03d700c3f02dc9b7872ba163a09d87a70ac166da383'
ROOT,ROOT_END,HOLD=0x1832,0x1a7b,0x1a63
BACKGROUND,MAP_FLAG,VOICE_CALL=0x80010c77,0x80010c7c,0x800a5458
# 80/0A is independently resolved through native tables, not an EX address.
# It clears/sets only display-state bit 0 at 8014F648; renderer checks that bit.
GATES={0x8011d024:0x80084e60,0x80084e78:0x2463175c,
0x80121784:0x800871ec,0x800871f8:0x90430001,
0x80087200:0x14600006,0x8008720c:0x2404fffe,0x80087210:0x00641824,
0x80087218:0xac43f648,0x80087220:0x14620007,
0x80087234:0x34420001,0x8008723c:0xac62f648,0x80087264:0x24026002,
0x80074884:0x3c108015,0x80074888:0x8e03f648,
0x80074890:0x30620001,0x80074894:0x10400025,0x8007489c:0x0c01d2db,
0x8011ce30:0x800696b4,0x8011d028:0x800a3cfc,0x80121bd8:0x800a542c,
0x800a5444:0x90630012,0x800a5454:0x34a57900,VOICE_CALL:0x0c015359,
VOICE_CALL+4:0x00852025,VOICE_CALL+12:0x24026001,
0x8005f94c:0x2c6200bf,0x8005f954:0x2462ffff,0x8005f958:0xa2020019,
0x80122508:0x800d90e8,0x8012250c:0x800d92dc,
0x800d9234:0x90440001,0x800d9244:0x00641023,0x800d9264:0xa4c20002,
0x800d93bc:0x90430001,0x800d93c8:0x00431021,0x800d93d4:0x2c420100}
def sha(b):return hashlib.sha256(b).hexdigest()
def need(v,m):
 if not v:raise ValueError(m)
def root_rows(e):
 p=ROOT;rows=[]
 while p<ROOT_END:
  op=e[p]
  if op<191:n=1
  elif op in (0xf5,0xf6):n=2
  elif op==0xf7:n=4
  elif op==0xf9:n=3
  elif op==0xf0:n=12
  elif op==0xfa and e[p+1] in (0x29,0x44):n=6
  elif op==0xfb and e[p+1] in (0x11,0x12):n=4 if e[p+1]==0x11 else 3
  elif op in (0xec,0xff):n=1
  else:raise ValueError('Unknown SRW2 title opcode '+hex(p))
  rows.append((p,op,n));p+=n
 need(p==ROOT_END and rows[-1][1]==0xff,'Title end')
 boundaries={p for p,_,_ in rows}
 for p,op,n in rows:
  if op in (0xf7,0xf9):
   a=p+(2 if op==0xf7 else 1);dest=a+struct.unpack_from('<h',e,a)[0]
   need(dest in boundaries,'Title branch alignment')
 need(HOLD in boundaries and e[HOLD]==42,'Original hold42')
 need(e[HOLD+1:HOLD+5]==bytes((0xf5,0x94,0xf6,0x95)),'Native signal20/wait21')
 return rows

def plan(boot,eff,fade=True):
 need(sha(boot)==BOOT_SHA and sha(eff)==EFF_SHA,'Exact original SRW2 inputs')
 for pc,w in GATES.items():need(struct.unpack_from('<I',boot,pc-0x8000f800)[0]==w,'SRW2 native gate '+hex(pc))
 # The exact queued stage effect63 links to the common title prelude.
 for repeat in (0,1):
  slot=0x32+4*0x3f+2*repeat;t=slot+struct.unpack_from('<h',eff,slot)[0]
  need(t==0x751 and eff[t]==6 and t+1+struct.unpack_from('<i',eff,t+1)[0]==0x179a,'Native title effect route')
 need(eff[0x1818:0x181a]==bytes((0x76,0)),'Title main child invocation')
 need(0x1821+struct.unpack_from('<h',eff,0x1821)[0]==ROOT,'Title root relative pointer')
 need(eff[0x1824:0x1832]==bytes((0x69,0x14,0x81,0x1f,0x62,1,0x6a,0x15,0x69,0,0x70,0x47,16,8)),'Native title handshake')
 rows=root_rows(eff)
 off=lambda p:p-0x8000f800
 need(boot[off(BACKGROUND):off(BACKGROUND)+3]==bytes((0x81,0x12,0x96)),'Single SRW2 background selector')
 need(boot[off(MAP_FLAG)-2:off(MAP_FLAG)+1]==bytes((0x80,0x0a,0)),'Original MAP draw off')
 need(boot[off(0x80010c82):off(0x80010c87)]==bytes((0x81,3,0,0x3f,0)),'Stage queued effect63')
 patches=[('boot',off(BACKGROUND),bytes((0x81,0x12,0x96)),bytes((3,2,0))),
 ('boot',off(MAP_FLAG),bytes((0,)),bytes((1,))),
 ('boot',off(VOICE_CALL),struct.pack('<I',GATES[VOICE_CALL]),bytes(4)),
 ('eff',HOLD,bytes((42,)),bytes((180,)))]
 if fade:
  for name,p,kind in [('boot',off(0x80010c7f),0x46),('boot',off(0x80010c91),0x46),('eff',0x1830,0x47)]:
   src=boot if name=='boot' else eff
   need(src[p-2:p+1]==bytes((0x70,kind,16)),'Title fade operand')
   patches.append((name,p,bytes((16,)),bytes((64,))))
 return patches,{'schema':'srw2-stage-title-v1','root_instructions':len(rows),'retained_job_spawns':sum(op==0xf0 for _,op,_ in rows),'hold_before':42,'hold_after':180,'fade_step':64 if fade else 16,'english_or_character_suppression':False,'all_title_jobs_preserved':True,'runtime_verified':False}
def transformed_copy(boot,eff,fade=True):
 patches,r=plan(boot,eff,fade);out={'boot':bytearray(boot),'eff':bytearray(eff)};allowed={'boot':set(),'eff':set()}
 for name,p,b,a in patches:
  need(out[name][p:p+len(b)]==b,'Patch preimage');out[name][p:p+len(b)]=a
  allowed[name].update(p+i for i,(x,y)in enumerate(zip(b,a))if x!=y)
 for name,src in [('boot',boot),('eff',eff)]:need(len(src)==len(out[name]) and {i for i,(a,b)in enumerate(zip(src,out[name]))if a!=b}==allowed[name],'Exact title scope')
 return bytes(out['boot']),bytes(out['eff']),r
