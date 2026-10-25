"""Root invalidation composition: index generation remains owned by file loader."""
from lifecycle_component import emit
from mips_model import Machine,words
B=0x80200000;R=0x80216100;S=0x80202000;C=0x80216000;I=0x8021e000
code,_,labels=emit(B,R,S,C,index_state=I)
for phase in (0,1,2,3,4,5,6):
 regs=[0]+[0x100+i for i in range(1,32)];regs[29]=0x801f0000
 q=Machine(words(code,B),labels['root'],regs.copy())
 q.put(R,phase);q.put(I,1);q.put(I+4,371);q.put(I+8,1);q.put(I+12,0x12345678);q.put(0x80010614,0x80010618)
 for _ in range(300):
  if q.pc==0x800691ac:break
  q.step()
 else:raise AssertionError('root did not return')
 assert q.get(I)==q.get(I+8)==0 and q.get(I+4)==371 and q.get(I+12)==0x12345678
 assert q.get(R)==(0 if phase in (0,1,5) else 6)
 regs[2]=0x80010618;assert q.r==regs and not q.load_hazards
print('PASS 7 index root cases: ACT/VALID clear, GEN+adjacent preserved, original load and ABI retained')
