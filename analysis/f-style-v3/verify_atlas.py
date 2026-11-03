"""Read-only, hash-pinned SRW2 atlas/source comparison. No game bytes embedded."""
import hashlib,struct,json,sys
from pathlib import Path
ROOT=Path(__file__).resolve().parents[2]
sys.path.insert(0,str(ROOT/'analysis/presentation'))
from visual_decode import decode
P=Path(__file__).resolve().parent
sha=lambda b:hashlib.sha256(b).hexdigest()
effect=Path(sys.argv[1]).read_bytes();i=179;t=i*8
start=t+struct.unpack_from('<I',effect,t)[0];end=t+4+struct.unpack_from('<I',effect,t+4)[0]
assert (start,end)==(2263351,2287938)
raw,n=decode(effect[start+2:end]);assert n==end-start-2
data=effect[start:start+2]+raw
assert len(data)==81108
count=struct.unpack_from('>H',data,2)[0];assert count==199
ph=4+count*16;assert struct.unpack_from('>HH',data,ph)==(0,272)
meta=bytearray();sprites=[]
for index in range(181,198):
 off,uv,yp,w,h,ax,ay=struct.unpack_from('>I6H',data,4+index*16)
 assert 0<w<=16 and 0<h<=16
 stride=((w+7)//8)*4;assert off+stride*h<=len(data)
 pixels=data[off:off+stride*h]
 sprites.append(dict(index=index,width=w,height=h,anchor=[ax,ay],palette=yp&255,uv=[uv>>4,yp>>8],pixels_sha256=sha(pixels)))
 meta+=struct.pack('<HH4BhhH',5,yp&255,(uv>>4)&255,yp>>8,w,h,ax,ay,0)
for row in range(17):
 colors=struct.unpack_from('>16H',data,ph+4+row*32)
 meta+=struct.pack('<16H',0,*(c|0x8000 for c in colors[1:]))
assert sha(meta)=='35108aea52ca9ae99c2370d015049d341ebd58cd51b4329d6feca28071b01296'
normalized=bytearray(meta)
for off in range(2,157,14):assert normalized[off]==16;normalized[off]=13
for off in [658,690,722]:assert normalized[off:off+2]==bytes.fromhex('bdff');normalized[off]=255
assert sha(normalized)=='97cf3ed6c712958f6ec3ed1126f54d04b218e93f7cbd5b5baa8b285b8893ab7b'
off,uv,yp,w,h,ax,ay=struct.unpack_from('>I6H',data,4+184*16)
miss=[]
for y in [230,231]:
 row=[]
 for x in [99,100,101]:
  xx=x-(uv>>4);yy=y-(yp>>8);v=data[off+yy*4+xx//2];row.append(v>>4 if xx%2==0 else v&15)
 miss.append(row)
assert miss==[[2,2,2],[1,1,1]]
bank=Path(sys.argv[2]).read_bytes()
roots=[]
for name,lo,hi,pin in [('digits',0x133a,0x13f0,'de096450d4467bb669992d15ae884f8b008d98e9751c42544691252d2bb19913'),('gauge',0x15b1,0x1653,'8724db8ce41f47cf97bdfb8339c569a99958178cbca5ca972e9e15c05f2d3604')]:
 assert sha(bank[lo:hi])==pin;roots.append(dict(name=name,start=lo,end=hi,sha256=pin))
report=dict(schema='srw2-f-atlas-audit-v1',effect_sha256=sha(effect),resource_sha256=sha(data),entry=179,descriptor_count=count,metadata_sha256=sha(meta),normalized_metadata_sha256=sha(normalized),normalization_offsets=[*range(2,157,14),658,690,722],miss_atlas_runs=miss,sprites=sprites,native_roots=roots,F_reference='nabu1979/romhack-srwf-rebuild driver/skip/f_skip_display.c; romhack-srw-new tools/f_style_assets.py; romhack-srw3-rebuild STATIC_VERIFICATION.json',limits=['F pixel bytes unavailable in this executor: metadata and native script hashes match F; per-glyph pixel hashes recorded but not directly compared to F','native renderer page5 bank registration is existing authenticated display binding','real game screen and asynchronous behavior not executed'])

print(json.dumps(report,indent=2))
