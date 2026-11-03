"""Direct original F vs SRW2 glyph pixel comparison. No game payload in source."""
import argparse,sys,struct,json,hashlib
from pathlib import Path
ROOT=Path(__file__).resolve().parents[2]
sys.path.insert(0,str(ROOT/'analysis/presentation'))
from visual_decode import decode
sha=lambda b:hashlib.sha256(b).hexdigest()
def resource(effect):
 t=179*8;a=t+struct.unpack_from('<I',effect,t)[0];z=t+4+struct.unpack_from('<I',effect,t+4)[0]
 stream,n=decode(effect[a+2:z]);assert n==z-a-2
 return effect[a:a+2]+stream

def sprites(raw):
 assert len(raw)==81108 and struct.unpack_from('>H',raw,2)[0]==199
 out={}
 for i in range(181,198):
  off,uv,yp,w,h,ax,ay=struct.unpack_from('>I6H',raw,4+i*16);stride=((w+7)//8)*4
  assert 0<w<=16 and 0<h<=16 and off+stride*h<=len(raw)
  out[i]={'geometry':[w,h,ax,ay],'pixels':raw[off:off+stride*h],'palette':yp&255}
 return out

def metadata(raw):
 out=bytearray()
 for i in range(181,198):
  off,uv,yp,w,h,ax,ay=struct.unpack_from('>I6H',raw,4+i*16)
  out+=struct.pack('<HH4BhhH',5,yp&255,(uv>>4)&255,yp>>8,w,h,ax,ay,0)
 ph=4+199*16;assert struct.unpack_from('>HH',raw,ph)==(0,272)
 for row in range(17):
  c=struct.unpack_from('>16H',raw,ph+4+row*32)
  out+=struct.pack('<16H',0,*(v|0x8000 for v in c[1:]))
 return bytes(out)

def verify(f,s):
 assert sha(f)=='251e15bc09df6782a14e838ce631a404af2741b711cbacae58bd33a2e6390da9'
 assert sha(s)=='d67c30b389dbc973228695671b8bcd1cdbd17c12327a9866458bfa75236affeb'
 fr,sr=resource(f),resource(s)
 assert sha(fr)=='46a75372d5025cb721fb48f08049f96567b13c55145fa453fe1bb496fdb90630'
 fm,sm=metadata(fr),metadata(sr)
 assert sha(fm)=='97cf3ed6c712958f6ec3ed1126f54d04b218e93f7cbd5b5baa8b285b8893ab7b'
 nm=bytearray(sm)
 for off in range(2,157,14):assert nm[off]==16;nm[off]=13
 for off in [658,690,722]:assert nm[off:off+2]==bytes.fromhex('bdff');nm[off]=255
 assert bytes(nm)==fm
 fs,ss=sprites(fr),sprites(sr);out=[]
 for i in range(181,198):
  a,b=fs[i],ss[i];assert a['geometry']==b['geometry'] and a['pixels']==b['pixels'],i
  out.append({'index':i,'geometry':a['geometry'],'pixels_sha256':sha(a['pixels']),'all_pixel_bytes_equal':True,'F_palette':a['palette'],'SRW2_palette':b['palette']})
 return {'schema':'srw2-f-original-pixels-direct-v1','F_effect_sha256':sha(f),'SRW2_effect_sha256':sha(s),'F_resource_sha256':sha(fr),'SRW2_resource_sha256':sha(sr),'sprites':out,'metadata_direct_equal_after_15_byte_normalization':True,'F_metadata_sha256':sha(fm),'all_17_pixel_payloads_and_geometry_equal':True,'runtime_verified':False}
if __name__=='__main__':
 p=argparse.ArgumentParser();p.add_argument('--f-effect',type=Path,required=True);p.add_argument('--srw2-effect',type=Path,required=True);p.add_argument('--out',type=Path,required=True);a=p.parse_args()
 r=verify(a.f_effect.read_bytes(),a.srw2_effect.read_bytes());a.out.write_text(json.dumps(r,indent=2)+'\n');print(json.dumps({'direct_pixel_comparison':'PASS','sprites':len(r['sprites']),'runtime_verified':False}))
