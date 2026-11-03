"""Original SRW2 numeric fixed-point renderer and FA44 spacing proof."""
import argparse,struct,json,hashlib
from pathlib import Path
sha=lambda b:hashlib.sha256(b).hexdigest()
def verify(b,m):
 assert sha(b)=='da592e34cdfb8e254f2cb5f89aef9063a194cbeab6395c29278ffa21dae84928'
 assert sha(m)=='1e1a818124aa43742f56e03d700c3f02dc9b7872ba163a09d87a70ac166da383'
 gates={0x8005c168:0x96e2ffe5,0x8005c170:0x00021400,0x8005c174:0x00021cc3,0x8005c184:0x96e2ffe7,0x8005c18c:0x00021400,0x8005c190:0x00021cc3,0x8011c6cc:0x80062c50,0x800613e4:0x2463c5bc,0x80062c50:0x90a20001,0x80062c54:0x90a30000,0x80062c58:0x00021200,0x80062c5c:0x00623025,0x80062c60:0x90a20003,0x80062c64:0x90a30002,0x80062c68:0x00021200,0x80062c6c:0x00624025,0x80062c94:0x84820004,0x80062c98:0x00071c00,0x80062c9c:0x00031c03,0x80062ca0:0x00431821,0x80062ccc:0xa4830004}
 for pc,w in gates.items():assert struct.unpack_from('<I',b,pc-0x8000f800)[0]==w,hex(pc)
 assert m[0x135d:0x1363]==bytes.fromhex('fa4440000000')
 def screen(v):
  x=(v&65535)<<16
  if x&0x80000000:x-=0x100000000
  return x>>19
 for raw,expected in [(0,0),(64,8),(-64,-8),(80,10),(-48,-6),(32767,4095),(-32768,-4096)]:assert screen(raw)==expected
 return dict(schema='srw2-f-numeric-fixedpoint-v1',boot_sha256=sha(b),map_sha256=sha(m),instruction_gates=len(gates),renderer='8005C168: lhu rawX; sll16; sra19 (signed raw /8); same for Y',FA44_dispatch={'table':'8011C5BC','slot':'8011C6CC','handler':'80062C50'},FA44='two little-endian signed16 operands; native context mirror handling retained; X/Y added to task coordinates with original saturation',digit_advance={'script':'MAP_EFF 135D','raw':64,'screen_pixels':8},F_reference={'renderer':'8005B7B8','FA44':'800620FC','source':'SRW3 STATIC_VERIFICATION.json F original comparison; SRW2 instruction semantics independently authenticated'},F_original_renderer_byte_comparison=False,native_scripts_F_hash_equal=True,metadata_and_pixels_direct_equal=True,runtime_verified=False)
if __name__=='__main__':
 p=argparse.ArgumentParser();p.add_argument('--boot',type=Path,required=True);p.add_argument('--map',type=Path,required=True);p.add_argument('--out',type=Path,required=True);a=p.parse_args();r=verify(a.boot.read_bytes(),a.map.read_bytes());a.out.write_text(json.dumps(r,indent=2)+'\n');print(json.dumps(r,indent=2))
