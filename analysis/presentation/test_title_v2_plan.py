"""Exact v1-to-v2 composition and malformed-original rejection."""
import sys
from pathlib import Path
import title_v2_plan as p
import stage_title_plan as v1
b=Path(sys.argv[1]).read_bytes();e=Path(sys.argv[2]).read_bytes()
x,y,r=p.transformed_copy(b,e);b1,e1,_=v1.transformed_copy(b,e)
assert p.sha(x)=='8c850e35c4dd9fff79cf41a1d9e58f4ac8730a1aa101162698b06423b0421034'
assert p.sha(y)=='6aef909795a4f9203f03dcac75d2047fad19e7f19700dcc82f8dbef8cd628ef0'
assert sum(a!=z for a,z in zip(x,b1))==3
assert sum(a!=z for a,z in zip(y,e1))==5
assert y[0x1832:0x1a7b]==e1[0x1832:0x1a7b]
for bb,ee in [(b1,e1),(x,y),(b[:-1],e),(b,e[:-1])]:
 try:p.transformed_copy(bb,ee)
 except ValueError:pass
 else:raise AssertionError('Wrong original accepted')
print('PASS exact8B v1 delta, both explicit overlaps, original-only gates, entire root unchanged')
