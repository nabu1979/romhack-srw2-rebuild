"""Independent original-vs-generated ordinary callback flow comparison.
Private original BOOT required; no game-derived output or game execution.
"""
import sys,json,struct,importlib.util
from pathlib import Path
ROOT=Path(__file__).resolve().parents[2]
sys.path.insert(0,str(ROOT/'analysis/presentation'))
import prologue_callback as c
s=importlib.util.spec_from_file_location('delay',ROOT/'implementation/loader/mips_model.py');m=importlib.util.module_from_spec(s);s.loader.exec_module(m)
ARGS={0x801041d4:2,0x800690ac:2,0x800e956c:0,0x800e8f48:0,0x800e8cec:0,0x800e9068:0,0x8010896c:2,0x800ed450:1,0x801089ac:2}
def run(code,entry,held,pressed,pc,count,palette,buffer):
 regs=list(range(32));regs[28]=0x8013af60;regs[29]=0x801f0000;regs[31]=0x80000100;gp=regs[28];visual=0x801670e8;render=0x80167b28
 x=m.Machine(code,entry,regs)
 init=[(0x8013b2d0,buffer,4),(gp+0x314,render,4),(gp+0x374,visual,4),(visual,count,2),(visual+0xf4,pc,4),(visual+0xa24,palette,2),(visual+0xa28,0,4),(render+12+4*buffer,0x80180000,4),(render+20+4*buffer,99,4),(render+28+4*buffer,100,4),(visual+0xa38+4*buffer,0x80190000,4),(0x80154a54,held,2),(0x80154a52,pressed,2)]
 for a,v,w in init:x.put(a,v,w)
 calls=[]
 for _ in range(20000):
  if x.pc==regs[31]:break
  if x.pc in ARGS:
   addr=x.pc;n=ARGS[addr];row=[addr,list(x.r[4:4+n])]
   if addr==0x800e956c:row.append(x.get(gp+0x368))
   calls.append(row);ra=x.r[31]
   for r in [1,*range(2,16),24,25]:x.r[r]=0xcafe0000+r
   x.r[2]=0;x.pc=ra;x.next_pc=ra+4
  else:x.step()
 else:raise AssertionError('Unbounded callback')
 assert all(x.r[r]==regs[r]for r in [16,17,18,28,29,31]),'callee preserved'
 assert not x.load_hazards
 # Only compare stable scene outputs, not stack temporary/caller-save garbage.
 outputs=[x.get(render+i)for i in (0,4,8)]
 return calls,outputs

def review(boot):
 c.validate_original(boot);lo,hi=c.ORIGINAL_CALLBACK_START,c.ORIGINAL_CALLBACK_END
 original=m.words(boot[lo-0x8000f800:hi-0x8000f800],lo);blob,rows,labels=c.generate();candidate=m.words(blob,labels['entry']);cases=[]
 for count in (0,1,15,16):
  for palette in (0,1):
   for buffer in (0,1):
    for held,pressed,pc in [(0,0,c.NORMAL_INPUT_PC),(8,0,c.NORMAL_INPUT_PC+2),(8,0x800,c.NORMAL_INPUT_PC),(0x90f,0,c.NORMAL_INPUT_PC)]:
     a=run(original,lo,held,pressed,pc,count,palette,buffer);b=run(candidate,labels['entry'],held,pressed,pc,count,palette,buffer)
     assert a==b,(count,palette,buffer,held,pressed,a,b)
     cases.append([count,palette,buffer,held,pressed])
 return {'status':'PASS','ordinary_flow_cases':len(cases),'native_helpers_adversarial_caller_clobber':True,'runtime_verified':False}
if __name__=='__main__':print(json.dumps(review(Path(sys.argv[1]).read_bytes()),indent=2))
