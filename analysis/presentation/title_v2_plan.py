"""Compose the two reviewed SRW2 title-only changes over candidate v1.

Original-only authentication is preserved. Two explicitly overlapping old
fade-step bytes are superseded by local branch commands; no generic merge.
"""
import hashlib
import stage_title_plan,english_title_plan,title_exit_plan

def need(v,m):
 if not v:raise ValueError(m)
def sha(b):return hashlib.sha256(b).hexdigest()

def transformed_copy(boot,eff):
 b1,e1,base=stage_title_plan.transformed_copy(boot,eff,fade=True)
 out={'boot':bytearray(b1),'eff':bytearray(e1)}
 ep,english=english_title_plan.plan(boot,eff)
 xp,exit_report=title_exit_plan.plan(boot,eff)
 expected_overlap={('boot',0x80010c91-0x8000f800),('eff',0x1830)}
 seen_overlap=set();changed={'boot':set(),'eff':set()}
 patches=[('eff',p,b,a)for p,b,a in ep]+xp
 for owner,offset,before,after in patches:
  original=boot if owner=='boot' else eff
  need(original[offset:offset+len(before)]==before,'Original recipe preimage')
  need(len(before)==len(after),'Same-length title patch')
  for i,(prior,orig)in enumerate(zip(out[owner][offset:offset+len(before)],before)):
   key=(owner,offset+i)
   if prior!=orig:
    need(key in expected_overlap and orig==16 and prior==64,'Only known v1 fade-step overlap')
    seen_overlap.add(key)
   need(offset+i not in changed[owner],'Disjoint v2 recipes')
   changed[owner].add(offset+i)
  out[owner][offset:offset+len(after)]=after
 need(seen_overlap==expected_overlap,'Both and only prior fade operands superseded')
 need(changed['boot']==set(range(0x148f,0x1492)),'Only exit return command in BOOT')
 need(changed['eff']==set(english_title_plan.SITES)|set(range(0x182e,0x1831)),'Only two English bytes and exit command in MAP')
 for owner,old in [('boot',b1),('eff',e1)]:
  need(len(old)==len(out[owner]) and {i for i,(a,b)in enumerate(zip(old,out[owner]))if a!=b}==changed[owner],'Exact v1-to-v2 delta')
 return bytes(out['boot']),bytes(out['eff']),{'schema':'srw2-title-v2','base':base,'english':english,'exit':exit_report,'v1_to_v2_bytes':8,'v1_boot_sha256':sha(b1),'v1_map_sha256':sha(e1),'boot_sha256':sha(out['boot']),'map_sha256':sha(out['eff']),'runtime_verified':False}
