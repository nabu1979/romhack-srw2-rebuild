# SPDX-License-Identifier: MIT
"""SRW2 English title-only draw suppression. Accepts exact original inputs.
Pure recipe: never writes media. All 33 jobs and their effects remain alive.
"""
import hashlib,struct
BOOT_SHA='da592e34cdfb8e254f2cb5f89aef9063a194cbeab6395c29278ffa21dae84928'
EFF_SHA='1e1a818124aa43742f56e03d700c3f02dc9b7872ba163a09d87a70ac166da383'
SITES=(0x1b6c,0x1cac)
SPAWNS=(0x1840,0x1850,0x185f,0x1870,0x187f,0x189c,0x18ac,0x18bb,0x18cc,0x18db,0x18ee,0x18fe,0x190d,0x191e,0x192d,0x1940,0x1950,0x195f,0x1970,0x197f)
CHILDREN=(0x1b50,)+(0x1c7a,)*4+(0x1b7b,)+(0x1cbb,)*4+(0x1b8c,)+(0x1ccc,)*4+(0x1b96,)+(0x1cd6,)*4
RANGES=((0x1b50,0x1ba3),(0x1c7a,0x1ce3))
def sha(b):return hashlib.sha256(b).hexdigest()
def need(v,msg):
 if not v:raise ValueError(msg)
def rows(e):
 out=[]
 for start,end in RANGES:
  p=start
  while p<end:
   op=e[p]
   if op<0xbf:n=1
   elif op in (0xed,0xc1,0xc3,0xec,0xff):n=1
   elif op in (0xbf,0xf5,0xf6):n=2
   elif op in (0xf7,0xf8):n=4
   elif op in (0xf9,0xd8):n=3
   elif op==0xe0:n=7
   elif op==0xfa and e[p+1] in (0xba,0x44):n=4 if e[p+1]==0xba else 6
   elif op==0xfb and e[p+1] in (8,0x11,0x12):n={8:2,0x11:4,0x12:3}[e[p+1]]
   else:raise ValueError('Unknown English job opcode at '+hex(p))
   out.append((p,op,n));p+=n
  need(p==end,'Exact English command region')
 boundaries={p for p,_,_ in out}
 for p,op,n in out:
  if op in (0xf7,0xf8,0xf9):
   a=p+(1 if op==0xf9 else 2);target=a+struct.unpack_from('<h',e,a)[0]
   need(target in boundaries,'English branches stay in English region')
 need(tuple(p for p,op,n in out if op==0xc3)==SITES,'Only two draw enables, no initializer in grammar')
 return out
GATES={0x8011c484:0x8005fbc4,0x8011c488:0x8005fbdc,
0x8005fbe0:0x2403fffd,0x8005fbe4:0x00431024,
0x8005c148:0x8dc40000,0x8005c150:0x30830003,
0x8011ccdc:0x80065a44,0x8011cd00:0x800667b0,
0x800103a4:0x80066898,0x800103a8:0x80066900,0x800103ac:0x80066968,
0x800668fc:0x24840018,0x80066a20:0x24840017,
0x80066930:0x2463000c,0x800669b4:0x2463000c,
0x80061374:0x2442ffff,0x80061378:0xa0820018}
def plan(boot,eff):
 need(sha(boot)==BOOT_SHA and sha(eff)==EFF_SHA,'Exact original SRW2 identities')
 for pc,w in GATES.items():need(struct.unpack_from('<I',boot,pc-0x8000f800)[0]==w,'Native English/draw gate '+hex(pc))
 for p,d in zip(SPAWNS,CHILDREN):
  need(eff[p]==0xf0 and p+9+struct.unpack_from('<h',eff,p+9)[0]==d,'Original English spawn')
  need(eff[p+7:p+9]==bytes((0x11,0xc0)),'Initially active/draw-disabled descriptor')
 need(eff[0x1b53:0x1b5a]==bytes((0xfb,8,0xc1,0xf8,22,0xfd,0xff)),'Scenario image22')
 for p,sub in [(0x1b80,4),(0x1b8f,5),(0x1b9c,3)]:need(eff[p:p+3]==bytes((0xfb,0x11,sub)),'English image selector')
 # Native asset selection for title-index values 1..26. No title-name memory used.
 need(boot[0x80121328-0x8000f800:0x80121343-0x8000f800]==bytes(range(27)), 'Native title-index table prefix')
 for selector,asset in [(1,164),(2,165)]:
  slot=0x179c+selector*2;target=slot+struct.unpack_from('<h',eff,slot)[0]
  need(eff[target:target+4]==bytes((0x81,0x0d,0,asset)), 'Native title asset dispatch')
 r=rows(eff)
 return [(p,b'\xc3',b'\xc4')for p in SITES],{'schema':'srw2-english-title-v2','suppressed_draw_sites':list(SITES),'english_job_count':20,'all_original_jobs_retained':33,'english_command_boundaries':len(r),'japanese_jobs_unchanged':True,'signals_palette_timing_cleanup_unchanged':True,'runtime_verified':False}
def transformed_copy(boot,eff):
 patches,report=plan(boot,eff);out=bytearray(eff)
 for p,before,after in patches:need(out[p:p+1]==before,'Draw preimage');out[p:p+1]=after
 need({p for p,(a,b) in enumerate(zip(eff,out))if a!=b}==set(SITES),'Only two bytes change')
 return bytes(out),report
