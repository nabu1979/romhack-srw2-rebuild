"""Source/gates, full command-boundary closure, exact two-byte scope, v1 composition."""
import sys,json
from pathlib import Path
import english_title_plan as p
b=Path(sys.argv[1]).read_bytes();e=Path(sys.argv[2]).read_bytes()
a,r=p.transformed_copy(b,e)
assert len(a)==len(e) and all(a[i]==e[i]for i in range(len(e))if i not in p.SITES)
assert all(a[i]==0xc4 for i in p.SITES)
assert len(p.rows(e))==76 and len(p.SPAWNS)==20
# Every branch stays in the two English-only regions; no initializer or secondary enable.
for off,op,n in p.rows(e):
 assert op not in (0xf0,0xc0,0xc2)
 if op==0xfa:assert e[off+1] in (0x44,0xba)
# v1's title hold/fades are disjoint and remain byte-exact after composition.
sys.path.insert(0,str(Path(__file__).resolve().parent))
import stage_title_plan as v1
vb,ve,vr=v1.transformed_copy(b,e);composed=bytearray(ve)
for off,old,new in p.plan(b,e)[0]:
 assert composed[off:off+1]==old;composed[off:off+1]=new
assert {i for i,(x,y)in enumerate(zip(ve,composed))if x!=y}==set(p.SITES)
assert composed[0x1a63]==180 and composed[0x1830]==64
for badb,bade in [(b[:-1],e),(b,e[:-1]),(b,a),(bytes(len(b)),e)]:
 try:p.plan(badb,bade)
 except ValueError:pass
 else:raise AssertionError('bad/double input accepted')
print(json.dumps({'passed':True,'english_boundaries':76,'english_jobs':20,'retained_total_jobs':33,'negative_cases':4,'exact_original_diff_bytes':2,'v1_composition_diff_bytes':2,'standalone_eff_sha256':p.sha(a),'v1_plus_english_eff_sha256':p.sha(composed),'game_runtime':False},indent=2))
