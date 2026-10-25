#!/usr/bin/env python3
"""SRW2 read-only battle source proof. No patching; no game bytes in report.
Bindings were decoded from the original SRW2 BOOT, not EX address deltas.
This establishes only the listed static facts, not gameplay admission.
"""
import hashlib,json,struct
from pathlib import Path
BOOT_SHA='da592e34cdfb8e254f2cb5f89aef9063a194cbeab6395c29278ffa21dae84928'
MAP_SHA='1e1a818124aa43742f56e03d700c3f02dc9b7872ba163a09d87a70ac166da383'
BASE=0x80010000
HANDLERS={3:0x800696b4,5:0x80069734,6:0x80069794,8:0x8006986c,0x51:0x80069f20,0x52:0x8006af5c,0x81:0x800a3cfc,0x89:0x80092e48,0xd0:0x800b95bc}
def need(v,m):
 if not v:raise ValueError(m)
def verify(boot,bank):
 need(hashlib.sha256(boot).hexdigest()==BOOT_SHA,'Exact SRW2 original BOOT required')
 need(hashlib.sha256(bank).hexdigest()==MAP_SHA,'Exact SRW2 original MAP effect required')
 need(boot[:8]==b'PS-X EXE' and struct.unpack_from('<I',boot,24)[0]==BASE,'PS-X executable contract')
 def read(a,n):
  o=a-BASE+2048;need(2048<=o<=len(boot)-n,'Bounded read');return boot[o:o+n]
 def w(a):return int.from_bytes(read(a,4),'little')
 def eq(a,v):need(w(a)==v,'Reviewed preimage '+hex(a))
 def pair(a):
  hi,lo=w(a),w(a+4);need(hi>>26==15,'LUI required');need(lo>>26 in (9,13),'ADDiu/ORI required')
  need((hi>>16&31)==(lo>>21&31),'Matching address registers');v=lo&65535
  return ((hi&65535)<<16)+(v-65536 if lo>>26==9 and v&32768 else v)
 def branch(a):return (a+4+struct.unpack('<h',read(a,2))[0]*4)&0xffffffff
 def jtarget(a):return ((a+4)&0xf0000000)|((w(a)&0x3ffffff)<<2)
 # Dispatcher computes main-table + opcode*4 and invokes it; zero leaves to epilogue.
 eq(0x8006940c,0x3c028012);eq(0x80069414,0x2451ce24)
 eq(0x80069430,0x00021080);eq(0x80069440,0x0040f809)
 eq(0x8006944c,0x10600093);need(branch(0x8006944c)==0x8006969c,'Cooperative yield destination')
 for op,handler in HANDLERS.items():eq(0x8011ce24+4*op,handler)
 need(pair(0x80053c48)==0x8013af60,'Original GP')
 need(pair(0x80069734)==0x8014ff78 and pair(0x80069794)==0x8014ff78,'Call-prefix address')
 eq(0x80069740,0x8ca5b208);eq(0x80069748,0x8c84b1e8)
 eq(0x80069758,0x24820002);eq(0x80069780,0x00822021)
 eq(0x800697a0,0x8c84b208);eq(0x800697a8,0x8ca5b1e8)
 eq(0x800697b8,0x24a20004);eq(0x800697f0,0x00a22821)
 # Script call targets follow the proved operand-relative conventions.
 calls=[]
 for ret,width,target in [(0x8001128d,2,0x80011ba5),(0x80011375,2,0x80011ba5),(0x80017390,4,0x80011ba5),(0x80011e8a,2,0x80011ee9)]:
  site=ret-width-1;need(read(site,1)[0]==(5 if width==2 else 6),'Call opcode')
  disp=int.from_bytes(read(site+1,width),'little',signed=True);need(site+1+disp==target,'Relative target')
  calls.append({'return':hex(ret),'target':hex(target),'operand_width':width})
 eq(0x80092e54,0x3c038012);eq(0x80092e60,0x246319d0)
 eq(0x801219d0+4*4,0x80093bc0);eq(0x801219d0+5*4,0x800950fc)
 need(read(0x80011e4f,8)==bytes.fromhex('8904d0020100f000'),'Calculation/D0 sequence')
 need(read(0x80011eee,2)==bytes.fromhex('8905'),'Commit command')
 need(read(0x80011d55,3)==bytes.fromhex('510100'),'Enemy prompt')
 need(read(0x80011dca,4)==bytes.fromhex('52000010'),'Player prompt')
 # Source-specific input provenance and original bit20 confirmation.
 eq(0x8006b000,0x3c028015);eq(0x8006b004,0x94444a64)
 eq(0x8006b008,0x3c028014);eq(0x8006b00c,0x8c42b1e8)
 eq(0x8006b06c,0x30820020)
 eq(0x8006a0dc,0x3c028015);eq(0x8006a0e0,0x94534a62)
 eq(0x8006a0f0,0x9442b2dc);eq(0x8006a0fc,0x02628025);eq(0x8006a100,0x32020020)
 eq(0x800b9690,0x10400005);need(branch(0x800b9690)==0x800b96a8,'D0 original false branch')
 # Read-only table owner bindings, not proof every actor is admissible.
 for a,v in {0x8013af98:0x8019a218,0x8013afa4:0x8019ac28,0x8013afa8:0x8019a6b8,0x8013afac:0x8019b9c0}.items():eq(a,v)
 # Original filename lookup selects MAP_EFF by low-byte file ID 22.
 eq(0x80058964,0x308700ff)
 need(pair(0x80058d0c)==0x8011c354,'Filename pointer table')
 eq(0x8011c354+22*4,0x80010188)
 need(read(0x80010188,20)==b'\\SECOND\\MAP_EFF.BIN\x00','Original MAP_EFF file 22')
 # Natural effect transfer calls are identified by independent SDK string references.
 eq(0x80121b5c+0x1d*4,0x800a52f4)
 need(jtarget(0x800a5334)==0x80103ff4,'Natural StoreImage call')
 need(pair(0x80104008)==0x80053828 and read(0x80053828,10)==b'StoreImage','StoreImage identity')
 need(pair(0x80103d08)==0x800537cc and read(0x800537cc,8)==b'DrawSync','DrawSync identity')
 eq(0x80129ab8,0x80129a78);eq(0x80129a94,0x801057c8);eq(0x80129ab4,0x801061bc)
 for a in (0xe,0x533):need(bank[a:a+3]==bytes.fromhex('811d00'),'Natural transfer script context')
 return {'schema':'srw2-battle-static-discovery-v1','boot_sha256':BOOT_SHA,'map_sha256':MAP_SHA,
 'vm':{'dispatcher':hex(0x80069400),'main_table':hex(0x8011ce24),'gp':hex(0x8013af60),'operand':hex(0x8013b1e8),'depth':hex(0x8013b208),'prefix':hex(0x8014ff78),'root':hex(0x800691a4),'return_zero_yields':True},
 'handlers':{hex(k):hex(v) for k,v in HANDLERS.items()},'calls':calls,
 'battle':{'subtable':hex(0x801219d0),'calculate':hex(0x80093bc0),'commit':hex(0x800950fc),'calc_operand':hex(0x80011e50),'d0_operand':hex(0x80011e52),'commit_operand':hex(0x80011eef),'d0_gate':hex(0x800b9690),'player_operand':hex(0x80011dcb),'enemy_operand':hex(0x80011d56),'player_sample':hex(0x8006b008),'enemy_sample':hex(0x8006a0fc),'mapped_current':hex(0x80154a64),'mapped_repeat':hex(0x80154a62),'synthetic':hex(0x8013b2dc),'menu':hex(0x8013b39c),'selection':hex(0x801553d8),'remap':hex(0x801518d0),'commands':hex(0x8013b31c),'actors':hex(0x8013b26c),'result0':hex(0x8013b380),'result1':hex(0x8013b378)},
 'capture':{'handler':hex(0x800a52f4),'store_image':hex(0x80103ff4),'draw_sync':hex(0x80103ce8),'sdk_table':hex(0x80129a78),'raw_callback':hex(0x801057c8),'raw_slot':hex(0x80129a94),'renderer':hex(0x801525c0),'pool':hex(0x8018661c),'descriptors':hex(0x8018e41c),'palettes':hex(0x8018d41c),'natural_script_offsets':[14,1331]},
 'limits':['Bindings are investigation output, not permission to install hooks','Actor/skill result admission and all shared postlude effects not yet proven','Metadata installed banks/counts/closure and display ownership not yet proven','CPU script relocation semantics and map invalidation not yet proven','No emulator execution or gameplay success demonstrated'],
 'runtime_verified':False,'media_modified':False}
if __name__=='__main__':
 import argparse
 p=argparse.ArgumentParser();p.add_argument('boot',type=Path);p.add_argument('map',type=Path);a=p.parse_args();print(json.dumps(verify(a.boot.read_bytes(),a.map.read_bytes()),indent=2))
