# SPDX-License-Identifier: MIT
"""New-output-only SRW2 media writer. Never overwrites inputs or invokes chdman."""
import argparse,json,os
from pathlib import Path
from contextlib import ExitStack
import plan_media as p
import writer_primitives as w

def apply(track1,track2,core_dir,plan_path,expected_plan_sha,expected_build_sha,output):
 track1,track2,core_dir,plan_path=map(lambda x:Path(os.path.abspath(x)),(track1,track2,core_dir,plan_path))
 p.need(track1!=track2,'Distinct source tracks')
 plan_bytes=p.read_regular_bytes(plan_path);p.need(p.sha(plan_bytes)==expected_plan_sha,'Reviewed PLAN SHA');reviewed=json.loads(plan_bytes)
 raw=p.read_regular_bytes(core_dir/'BUILD.json');p.need(p.sha(raw)==expected_build_sha,'Reviewed BUILD SHA');build=json.loads(raw)
 protected=[track1,track2,plan_path,core_dir/'BUILD.json',core_dir/'CORE.bin',core_dir/'WRAP.EXE']
 for r in build.get('replacements',[]):
  p.need(Path(r['artifact']).name==r['artifact'] and r['artifact'] not in ('','.','..'),'Artifact basename only');protected.append(core_dir/r['artifact'])
 before={str(x):w.stable_record(x)for x in protected}
 report,pairs=p.prepare(track1,track2,core_dir,expected_build_sha)
 p.need(w.normalized(report)==reviewed,'Current PLAN equals reviewed PLAN');w.verify_sector_pairs(report,pairs)
 p.need(all(w.stable_record(x)==before[str(x)]for x in protected),'Inputs unchanged after preparation')
 out=w.fresh_directory(output)
 with ExitStack()as stack:
  f,a=[stack.enter_context(p.regular(x))for x in (track1,track2)];fps=[p.fingerprint(x)for x in(f,a)]
  p.need([p.hashfile(x)for x in (f,a)]==[p.TRACK1_SHA,p.TRACK2_SHA],'Original SHA immediately before write')
  digest=w.write_track(f,out/'track1.bin',pairs,p.DATA_SECTORS,p.TRACK1_SHA)
  verification=w.verify_track(f,out/'track1.bin',pairs,p.DATA_SECTORS,p.TRACK1_SHA,digest,p.LAST_SHA)
  w.copy_verified(a,out/'track2.bin',p.TRACK2_SHA)
  with w.exclusive(out/'candidate.cue')as c:c.write(p.CUE);c.flush();os.fsync(c.fileno())
  p.need(p.read_regular_bytes(out/'candidate.cue')==p.CUE,'Derived CUE readback')
  p.need([p.fingerprint(x)for x in(f,a)]==fps and [p.hashfile(x)for x in(f,a)]==[p.TRACK1_SHA,p.TRACK2_SHA],'Original inputs preserved')
 p.need(all(w.stable_record(x)==before[str(x)]for x in protected),'Protected inputs/artifacts unchanged')
 manifest={'schema':'srw2-new-media-v1','build_sha256':expected_build_sha,'plan_sha256':expected_plan_sha,'verification':verification,'track2_sha256':p.TRACK2_SHA,'cue_sha256':p.CUE_SHA,'audio_frames':13650,'audio_pregap_frames':150,'derived_cue_preserves_absolute_audio_index01':232670,'changed_sectors':report['changed_sectors'],'originals_unchanged':True,'chd_generated':False,'runtime_verified':False}
 for name,blob in [('PLAN.json',plan_bytes),('MANIFEST.json',(json.dumps(manifest,indent=2,sort_keys=True)+'\n').encode())]:
  with w.exclusive(out/name)as f:f.write(blob);f.flush();os.fsync(f.fileno())
  p.need(p.read_regular_bytes(out/name)==blob,'Metadata readback')
 return manifest

if __name__=='__main__':
 a=argparse.ArgumentParser(description=__doc__)
 for k in ('track1','track2','core-dir','plan','output'):a.add_argument('--'+k,type=Path,required=True)
 a.add_argument('--expected-plan-sha256',required=True);a.add_argument('--expected-build-sha256',required=True);x=a.parse_args()
 print(json.dumps(apply(x.track1,x.track2,x.core_dir,x.plan,x.expected_plan_sha256,x.expected_build_sha256,x.output),indent=2))
