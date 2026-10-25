"""SRW2 first integrated candidate builder; private new outputs only.

Each component authenticates the original inputs. Presentation deltas are
composed separately and never used to weaken original-code authentication.
"""
import argparse,hashlib,importlib.util,json,struct,sys
from pathlib import Path
sys.dont_write_bytecode=True
ROOT=Path(__file__).resolve().parents[1]
sys.path[:0]=[str(ROOT/'analysis/music-cache'),str(ROOT/'analysis/presentation'),
              str(ROOT/'implementation/loader'),str(ROOT/'implementation'),str(ROOT/'tools')]
import build_component as music
import prologue_callback,prologue_plan,stage_title_plan
import resident_loader,battle_bundle,layout
import verify_hp_closure,audit_hook_targets

def need(value,message):
    if not value:raise ValueError(message)
def sha(blob):return hashlib.sha256(blob).hexdigest()

def build(boot_path,map_path,scenario_path,out,title_revision="v1"):
    paths=[p.absolute() for p in (boot_path,map_path,scenario_path)]
    need(all(p.resolve()==p and p.is_file() for p in paths),'Unaliased original regular files')
    out=out.absolute()
    need(out.resolve()==out and not out.exists() and 'private' in out.parts,'Fresh unaliased private output directory required')
    boot,original_map,scenario=[p.read_bytes() for p in paths]
    original_hashes=[sha(b) for b in (boot,original_map,scenario)]
    layout.validate()
    parts,music_proof,_,_=music.emit(boot)
    prologue_proof=prologue_callback.validate_original(boot)
    prologue_code,_,prologue_labels=prologue_callback.generate(layout.CODE['prologue'][0])
    parts.append(('prologue',layout.fit('prologue',prologue_code),prologue_code))
    patches=list(music_proof['patches'])
    site=prologue_proof['pointer_site']
    patches.append((site,struct.unpack_from('<I',boot,site-0x8000f800)[0],prologue_labels['entry']))
    final_boot,final_map,title_proof=stage_title_plan.transformed_copy(boot,original_map,fade=True)
    need(title_revision in ('v1','v2'),'Known title revision')
    title_revision_proof=None
    if title_revision=='v2':
        import title_v2_plan
        final_boot,final_map,title_revision_proof=title_v2_plan.transformed_copy(boot,original_map)
    final_scenario,narration_proof=prologue_plan.transformed_copy(boot,scenario)
    closure=verify_hp_closure.verify(boot,original_map)
    need(all(original_map[a:b]==final_map[a:b] for a,b in verify_hp_closure.RANGES),'Presentation preserves entire authenticated HP script closure')
    more,more_patches,battle_proof=battle_bundle.emit(boot,final_map,map_index=True,diagnostics=False)
    parts.extend(more);patches.extend(more_patches)
    need(battle_proof['map_index']['root_invalidation_composed'] and battle_proof['map_index']['cold_initialization_composed'],'Index ownership lifecycle composed')
    core=bytearray(65536);regions=[]
    for name,base,data in parts:
        need(0x80200000<=base<base+len(data)<=0x80210000,'Bounded resident code')
        need(all(base+len(data)<=a or b<=base for _,a,b in regions),'Nonoverlapping resident components')
        core[base-0x80200000:base-0x80200000+len(data)]=data
        regions.append((name,base,base+len(data)))
    for name,(lo,hi) in layout.DATA.items():
        need(0x80210000<=lo<hi<=0x80800000,'Reserved runtime RAM')
        need(all(hi<=a or b<=lo for _,a,b in regions),'Nonoverlapping runtime ownership')
        regions.append((name,lo,hi))
    need(len({p[0] for p in patches})==len(patches),'Unique hook ownership')
    changed={0x8000f800+i for i,(old,new) in enumerate(zip(boot,final_boot)) if old!=new}
    need(not any(any(pc<=p<pc+4 for p in changed) for pc,_,_ in patches),'Presentation and resident hooks are disjoint')
    contract=resident_loader.make_contract(final_boot,sha(final_boot),bytes(core),patches,0x80200000,0x80210000,battle_proof['init_entry'])
    wrapper=resident_loader.generate(contract,target_name='SLPS_024.06;1')
    need(resident_loader.word(wrapper['exe'],0x30)==resident_loader.word(boot,0x30),'Original stack retained')
    replacements=[];artifacts={'CORE.bin':bytes(core),'WRAP.EXE':wrapper['exe']}
    for iso,name,old,new in [('SLPS_024.06','TARGET_BOOT.bin',boot,final_boot),('SECOND/MAP_EFF.BIN','TARGET_MAP_EFF.bin',original_map,final_map),('SECOND/2_SCE.BIN','TARGET_SCENARIO.bin',scenario,final_scenario)]:
        artifacts[name]=new
        replacements.append({'iso_path':iso,'artifact':name,'original_sha256':sha(old),'sha256':sha(new)})
    source_hashes={str(p.relative_to(ROOT)):sha(p.read_bytes()) for p in sorted(ROOT.rglob('*.py'))}
    report={'schema':'srw2-integrated-build-v1','boot_sha256':sha(boot),'core_sha256':sha(core),
      'wrapper_sha256':sha(wrapper['exe']),'target_boot_sha256':sha(final_boot),'target_map_sha256':sha(final_map),
      'whole_core_layout_reviewed':True,'regions':regions,'patches':patches,'loader_contract':contract,
      'source_sha256':source_hashes,'replacements':replacements,'music':music_proof,
      'prologue':prologue_proof,'narration':narration_proof,'title':title_proof,'battle':battle_proof,
      'title_revision':title_revision,'title_revision_proof':title_revision_proof,
      'hp_closure':closure,'direct_target_review':audit_hook_targets.audit(boot,patches),
      'included':['opening narration eight clips','guarded R1 six-update opening','map-backed title and voice/fade/hold changes','guarded battle skip with original result commit and HP display','music raw cache back to original lowRAM','bounded invariant map-start index'],
      'not_included':(['English title suppression','title exit without darkening'] if title_revision=='v1' else [])+['conversation window redesign','pilot spirit/balance changes','image caching','APK/PortMaster'],
      'not_applicable':['title character cut-in removal','MAP-weapon character cut-in removal'],
      'runtime_verified':False,'media_written':False}
    need([sha(p.read_bytes()) for p in paths]==original_hashes,'Original inputs unchanged')
    out.mkdir(parents=True)
    artifacts['BUILD.json']=(json.dumps(report,indent=2,sort_keys=True)+'\n').encode()
    for name,blob in artifacts.items():
        with (out/name).open('xb') as f:f.write(blob)
        need((out/name).read_bytes()==blob,'Artifact full readback')
    return report

if __name__=='__main__':
    p=argparse.ArgumentParser(description=__doc__)
    for name in ('boot','map','scenario','out'):p.add_argument('--'+name,type=Path,required=True)
    p.add_argument('--title-revision',choices=('v1','v2'),default='v1')
    x=p.parse_args();r=build(x.boot,x.map,x.scenario,x.out,x.title_revision)
    print(json.dumps({k:r[k] for k in ('core_sha256','wrapper_sha256','target_boot_sha256','runtime_verified','media_written')},indent=2))
