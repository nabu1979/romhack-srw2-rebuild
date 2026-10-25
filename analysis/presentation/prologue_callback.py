# SPDX-License-Identifier: MIT
"""SRW2 prologue six-update candidate emitter, not installed or runtime verified.
Adapted from self-authored SRW3 callback. Explicit high-RAM placement is supplied
by integration; original callback stays intact until a verified loader changes
its task-table pointer. Mode10 opening normal-input PC only. No game bytes.
"""
import hashlib, struct
START,END=0x80206000,0x80207000
REG='zero at v0 v1 a0 a1 a2 a3 t0 t1 t2 t3 t4 t5 t6 t7 s0 s1 s2 s3 s4 s5 s6 s7 t8 t9 k0 k1 gp sp fp ra'.split()
R={v:k for k,v in enumerate(REG)}
def require(v,m):
 if not v:raise ValueError(m)
def sha(b):return hashlib.sha256(b).hexdigest()
class Assembler:
 def __init__(self):self.rows=[];self.labels={};self.fixups=[]
 def emit(self,w,asm):self.rows.append({'pc':START+len(self.rows)*4,'word':w,'asm':asm})
 def label(self,n):require(n not in self.labels,'Duplicate label');self.labels[n]=START+len(self.rows)*4
 def imm(self,op,t,s,n,name):self.emit(op<<26|R[s]<<21|R[t]<<16|(n&65535),f'{name} {t},{s},{n}')
 def rr(self,fn,d,s,t,name):self.emit(R[s]<<21|R[t]<<16|R[d]<<11|fn,f'{name} {d},{s},{t}')
 def move(self,d,s):self.rr(33,d,s,'zero','addu')
 def shift(self,fn,d,t,n,name):self.emit(R[t]<<16|R[d]<<11|n<<6|fn,f'{name} {d},{t},{n}')
 def lw(self,t,n,s):self.imm(35,t,s,n,'lw')
 def lh(self,t,n,s):self.imm(33,t,s,n,'lh')
 def lhu(self,t,n,s):self.imm(37,t,s,n,'lhu')
 def sw(self,t,n,s):self.imm(43,t,s,n,'sw')
 def lui(self,t,n):self.imm(15,t,'zero',n,'lui')
 def addiu(self,t,s,n):self.imm(9,t,s,n,'addiu')
 def andi(self,t,s,n):self.imm(12,t,s,n,'andi')
 def branch(self,op,s,t,label):self.fixups.append((len(self.rows),label));self.emit(op<<26|R[s]<<21|R[t]<<16,f'branch{op} {s},{t},{label}')
 def jal(self,target):self.emit(3<<26|(target>>2&0x3ffffff),f'jal {target:#x}')
 def nop(self):self.emit(0,'nop')
 def finish(self):
  for i,l in self.fixups:
   row=self.rows[i];d=(self.labels[l]-row['pc']-4)//4;require(-32768<=d<=32767,'Branch range');row['word']|=d&65535;row['target']=self.labels[l]
  return b''.join(struct.pack('<I',r['word'])for r in self.rows),self.rows,self.labels

def generate(base=0x80206000):
 global START
 START=base
 require(base%4==0 and 0x80200000<=base<0x807ff000,"Explicit reviewed expanded-RAM address required")
 a=Assembler()
 a.label('entry')
 a.lui('v0',0x8014);a.lw('v0',-0x4d30,'v0');a.lw('a2',0x314,'gp')
 a.addiu('sp','sp',-32);a.sw('ra',24,'sp');a.sw('s1',20,'sp');a.sw('s0',16,'sp');a.sw('s2',28,'sp')
 a.shift(0,'v0','v0',2,'sll');a.rr(33,'v0','v0','a2','addu')
 a.lw('a0',12,'v0');a.lw('v1',20,'v0');a.sw('a0',0,'a2');a.sw('v1',4,'a2')
 a.lw('v0',28,'v0');a.addiu('a1','zero',64);a.sw('v0',8,'a2');a.jal(0x801041d4);a.addiu('s2','zero',6)
 a.label('update_begin')
 a.lw('a0',0x374,'gp');a.lui('v0',0x8015);a.sw('zero',0xa28,'a0');a.lhu('v0',0x4a54,'v0')
 a.addiu('v1','zero',0x90f);a.andi('v0','v0',0x90f);a.branch(5,'v0','v1','vm_begin');a.lh('v0',0,'a0')
 a.addiu('a0','zero',15);a.jal(0x800690ac);a.move('a1','zero');a.branch(4,'zero','zero','epilogue');a.nop()
 a.label('vm_begin');a.move('s0','zero');a.branch(6,'v0','zero','vm_end');a.addiu('s1','zero',4)
 a.rr(33,'v0','a0','s1','addu');a.label('vm_loop');a.sw('v0',0x368,'gp');a.jal(0x800e956c);a.addiu('s0','s0',1);a.lw('a0',0x374,'gp');a.addiu('s1','s1',16);a.lh('v0',0,'a0');a.nop();a.rr(42,'v0','s0','v0','slt');a.branch(5,'v0','zero','vm_loop');a.rr(33,'v0','a0','s1','addu')
 a.label('vm_end');a.jal(0x800e8f48);a.imm(14,'s0','s0',16,'xori');a.jal(0x800e8cec);a.addiu('s2','s2',-1);a.jal(0x800e9068);a.imm(11,'s1','s2',1,'sltiu')
 a.label('update_end')
 a.lw('v1',0x374,'gp');a.lui('t0',0x8015);a.lw('v0',0xa28,'v1');a.lhu('t1',0x4a54,'t0')
 a.rr(37,'t2','s0','s1','or');a.rr(37,'v0','v0','t2','or');a.lhu('t0',0x4a52,'t0');a.branch(5,'v0','zero','post');a.andi('t1','t1',0x828)
 # t1 now holds only R1 and skip bits; OR pressed skip then demand exactly R1.
 a.andi('t0','t0',0x820);a.rr(37,'t0','t0','t1','or');a.addiu('t1','zero',8);a.branch(5,'t0','t1','post');a.lui('t0',0x8017)
 a.lw('t1',0xf4,'v1');a.addiu('t0','t0',-0x4948);a.branch(4,'t0','t1','update_begin');a.nop()
 a.label('post');a.lh('t0',0xa24,'v1');a.lui('v0',0x8014);a.lw('v0',-0x4d30,'v0');a.branch(4,'t0','zero','render');a.shift(0,'v0','v0',2,'sll')
 a.rr(33,'v0','v0','v1','addu');a.lw('s1',0xa38,'v0');a.lui('s0',0x1414);a.imm(13,'s0','s0',0xc0c,'ori')
 a.label('palette_loop');a.lw('v0',0x314,'gp');a.move('a1','s1');a.lw('v0',0,'v0');a.andi('a0','s0',255);a.jal(0x8010896c);a.rr(33,'a0','v0','a0','addu');a.shift(2,'s0','s0',8,'srl');a.branch(5,'s0','zero','palette_loop');a.addiu('s1','s1',24)
 a.label('render');a.lw('a0',0x314,'gp');a.jal(0x800ed450);a.nop();a.lui('a0',0x8015);a.addiu('a0','a0',0x4a80);a.lui('v0',0x8014);a.lw('v0',-0x4d30,'v0');a.lw('v1',0x314,'gp');a.shift(0,'v0','v0',10,'sll');a.lw('a2',0,'v1');a.rr(33,'a0','v0','a0','addu');a.jal(0x801089ac);a.addiu('a1','a2',252)
 a.label('epilogue');a.lw('ra',24,'sp');a.lw('s1',20,'sp');a.lw('s0',16,'sp');a.lw('s2',28,'sp');a.emit(R['ra']<<21|8,'jr ra');a.addiu('sp','sp',32)
 return a.finish()
if __name__=='__main__':
 b,rs,ls=generate();print(len(b),END-START,ls)
 for r in rs:print(f"{r['pc']:08x} {r['word']:08x} {r['asm']}")


BOOT_SHA="da592e34cdfb8e254f2cb5f89aef9063a194cbeab6395c29278ffa21dae84928"
ORIGINAL_CALLBACK_START=0x800e89c8
ORIGINAL_CALLBACK_END=0x800e8b68
ORIGINAL_CALLBACK_SHA="f28b24bfd9bb6d901effd75c778bc7040a67ae5bb764cbdb50b48f7194244407"
TASK_POINTER_SITE=0x80122be4
NORMAL_INPUT_PC=0x8016b6b8

def validate_original(boot):
 require(sha(boot)==BOOT_SHA,'Exact SRW2 BOOT required')
 off=lambda pc:pc-0x8000f800
 require(sha(boot[off(ORIGINAL_CALLBACK_START):off(ORIGINAL_CALLBACK_END)])==ORIGINAL_CALLBACK_SHA,'Callback identity')
 gates={TASK_POINTER_SITE:ORIGINAL_CALLBACK_START,0x800eea34:0x8c452be4,0x800eea3c:0x0c01a42b,
 0x800e8a24:0x94424a54,0x800e8a70:0x0c03a55b,0x800e8a94:0x0c03a3d2,
 0x800e8a9c:0x0c03a33b,0x800e8aa4:0x0c03a41a,0x800e8b20:0x0c03b514,
 0x800e7ef4:0x24040024,0x800e7ef8:0x24052000,0x800e7efc:0x24061000,
 0x800e8cbc:0x0c03a4f3,0x800e9448:0x34e7a818}
 for pc,w in gates.items():require(struct.unpack_from('<I',boot,off(pc))[0]==w,'SRW2 native contract '+hex(pc))
 return {'original_callback_sha256':ORIGINAL_CALLBACK_SHA,'pointer_site':TASK_POINTER_SITE,'normal_input_pc':NORMAL_INPUT_PC,'original_callback_retained':True}
