"""Exact-native source identity and pure-copy title checks, not game execution."""
import pathlib,sys
import stage_title_plan as p
b=pathlib.Path(sys.argv[1]).read_bytes();e=pathlib.Path(sys.argv[2]).read_bytes()
a,c,r=p.transformed_copy(b,e)
assert r['root_instructions']==119 and r['retained_job_spawns']==33
assert all(e[x:x+n]==c[x:x+n] for x,op,n in p.root_rows(e) if x!=p.HOLD)
for fade in [False,True]:
 x,y,r=p.transformed_copy(b,e,fade)
 assert x[p.VOICE_CALL-0x8000f800+4:p.VOICE_CALL-0x8000f800+16]==b[p.VOICE_CALL-0x8000f800+4:p.VOICE_CALL-0x8000f800+16]
 assert y[p.HOLD+1:]==e[p.HOLD+1:]
for x,y in [(b[:-4],e),(b,e[:-1]),(a,c),(bytes(len(b)),e)]:
 try:p.transformed_copy(x,y)
 except ValueError:pass
 else:raise AssertionError('Wrong original accepted')
print('PASS: 119 boundaries, 33 spawns retained, exact transforms, 4 negative identity checks')
print('candidate BOOT SHA256',p.sha(a),'MAP_EFF SHA256',p.sha(c))
