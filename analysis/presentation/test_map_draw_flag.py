"""Execute authenticated native 80/0A leaf in a bounded synthetic MIPS model."""
import importlib.util,sys
from pathlib import Path
import stage_title_plan as p
b=Path(sys.argv[1]).read_bytes()
assert p.sha(b)==p.BOOT_SHA
for pc,w in p.GATES.items():
 import struct
 assert struct.unpack_from('<I',b,pc-0x8000f800)[0]==w
model=Path(__file__).resolve().parents[2]/'implementation/loader/mips_model.py'
s=importlib.util.spec_from_file_location('model',model);m=importlib.util.module_from_spec(s);s.loader.exec_module(m)
cases=0
for flags in [0,1,2,0xffffffff,0xdeadbeee,0x12345679]:
 for operand in [0,1,2]:
  pc=0x800871ec;regs=[0]*32;regs[31]=0x80000100
  machine=m.Machine(m.words(b[pc-0x8000f800:0x80087268-0x8000f800],pc),pc,regs)
  machine.put(0x8013b1e8,0x80180000);machine.put(0x80180001,operand,1);machine.put(0x8014f648,flags)
  for _ in range(40):
   if machine.pc==regs[31]:break
   machine.step()
  else:raise AssertionError('unbounded native handler')
  expected=flags&~1 if operand==0 else flags|1 if operand==1 else flags^1
  assert machine.get(0x8014f648)==expected
  assert machine.r[2]==0x6002 and not machine.load_hazards
  assert len(machine.writes)==1,machine.writes
  cases+=1
print('PASS:',cases,'native MAP draw flag cases; single store, other bits preserved, same return6002')
