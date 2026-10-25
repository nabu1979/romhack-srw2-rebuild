"""SRW2 bounded HP script closure proof; no original payload in output.
Grammar derived from SRW2 native handlers, with EX's authored checker as reference.
"""
import hashlib,json,struct
from pathlib import Path
from verify_srw2_battle import BOOT_SHA,MAP_SHA,need
RANGES=((0x133a,0x13f0),(0x15b1,0x1653),(0x16bf,0x16d1))
def verify(boot,bank):
 need(hashlib.sha256(boot).hexdigest()==BOOT_SHA and hashlib.sha256(bank).hexdigest()==MAP_SHA,'Original identities')
 def w(pc):return struct.unpack_from('<I',boot,pc-0x80010000+2048)[0]
 # Native task interpreter uses 32-bit task+16 stream, table+opcode*4.
 for pc,value in {0x8005f930:0x8e050010,0x8005f940:0x2451c178,0x8005f96c:0x00021080,0x8005f97c:0x0040f809,
 # Relative F0 child: signed16 + stream + 9; passes full word in stack arg.
 0x80060f04:0x00081400,0x80060f08:0x00021403,0x80060f0c:0x02221021,0x80060f14:0x24420009,0x80060f54:0xafa2001c,
 # Original queue stores the full child pointer from that stack arg.
 0x8005ec1c:0x8fae001c,0x8005ec58:0xac6e020c,
 # F7/F8 displacement anchor is opcode+2; F9 opcode+1.
 0x8006132c:0x24420002,0x80061334:0x02021021,0x800613a0:0x24420002,0x800613a4:0x00a21021,
 0x800613c8:0x24420001,0x800613d0:0x00a21021,
 # FB subcommand handler advances two bytes, and FB02 anchors one byte later.
 0x80064c7c:0x2463ccbc,0x80064c94:0x24a50002,0x80065224:0x24420001,0x8006522c:0x00a21021}.items():need(w(pc)==value,'Native closure semantic '+hex(pc))
 handlers={0xf0:0x80060df8,0xf7:0x800612c8,0xf8:0x80061350,0xf9:0x800613b0,0xfa:0x800613d4,0xfb:0x80064c6c}
 for op,pc in handlers.items():need(w(0x8011c178+op*4)==pc,'Native command table')
 need(w(0x8011ccbc+2*4)==0x800651b4,'FB02 table')
 commands={};edges=[];children=[]
 for lo,hi in RANGES:
  p=lo
  while p<hi:
   op=bank[p];n=1;target=None
   if op<0xbf:pass
   elif op in (0xbf,0xc0,0xf5,0xf6):n=2
   elif op in (0xc1,0xc2,0xc3,0xc4,0xc5,0xc7,0xed,0xff):pass
   elif op==0xf0:
    n=12;need(bank[p+1]&0x80,'Relative child required');target=p+9+int.from_bytes(bank[p+9:p+11],'little',signed=True);children.append(target)
   elif op==0xf9:n=3;target=p+1+int.from_bytes(bank[p+1:p+3],'little',signed=True)
   elif op in (0xf7,0xf8):n=4;target=p+2+int.from_bytes(bank[p+2:p+4],'little',signed=True)
   elif op==0xfa:
    sub=bank[p+1];need(sub in (0x44,0xf2),'Reviewed FA only');n=6 if sub==0x44 else 3
   elif op==0xfb:
    sub=bank[p+1];sizes={0:3,2:5,4:3,5:4,12:3,13:2};need(sub in sizes,'Reviewed FB only');n=sizes[sub]
    if sub==2:target=p+3+int.from_bytes(bank[p+3:p+5],'little',signed=True)
   else:raise ValueError('Unreviewed opcode')
   need(p+n<=hi,'Command bound');commands[p]=(op,n)
   if target is not None:edges.append((p,target))
   p+=n
 for source,target in edges:
  need(target in commands,'Command-aligned edge');need(any(lo<=source<hi and lo<=target<hi for lo,hi in RANGES),'Closed root edge')
 need(children==[0x136f,0x15d2,0x1627,0x1632,0x163d,0x1648],'Child closure')
 return {'schema':'srw2-hp-closure-static-v1','boot_sha256':BOOT_SHA,'map_sha256':MAP_SHA,'ranges':RANGES,'command_count':len(commands),'relative_edges':edges,'child_entries':children,'native_handlers':{hex(k):hex(v) for k,v in handlers.items()},'native_interpreter':hex(0x8005f918),'full_word_child_queue_pointer_proven':True,'limitations':['Complete task creation and renderer metadata ownership still need review','FA/FB subhandlers non-pointer side effects not fully audited','No runtime success or whole-bank relocation claim'],'runtime_verified':False}
if __name__=='__main__':
 r=Path(__file__).resolve().parents[1]/'private/identity';print(json.dumps(verify((r/'BOOT.bin').read_bytes(),(r/'MAP_EFF.bin').read_bytes()),indent=2))
