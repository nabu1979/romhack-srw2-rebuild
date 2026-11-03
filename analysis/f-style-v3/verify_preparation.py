"""Read-only original SRW2 preparation checks; synthetic native-instruction model."""
from pathlib import Path
import sys,struct,hashlib,json
ROOT=Path(__file__).resolve().parents[2]
sys.path.insert(0,str(ROOT/'analysis/music-cache'))
from mips_model import Machine
b=Path(sys.argv[1]).read_bytes()
sha=hashlib.sha256(b).hexdigest()
assert sha=='da592e34cdfb8e254f2cb5f89aef9063a194cbeab6395c29278ffa21dae84928'
def data(a,n):return b[a-0x8000f800:a-0x8000f800+n]
def word(a):return struct.unpack('<I',data(a,4))[0]
def ck(a,h):assert data(a,len(bytes.fromhex(h)))==bytes.fromhex(h),(hex(a),h)
for a,h in [(0x80011cdd,'60066005'),(0x80011d16,'53000a'),(0x80011d48,'53000b'),(0x80011d55,'510100'),(0x80011dca,'52000010'),(0x80011ddd,'600f6005'),(0x80011d80,'53000a'),(0x80011e4f,'8904d0020100f0000d00'),(0x80018114,'500100500110600570080070047019')]:ck(a,h)
assert word(0x8011ce24+0x60*4)==0x800db4e4
assert word(0x801226a4+5*4)==0x800db698 and word(0x801226a4+6*4)==0x800db6b8
assert word(0x8006944c)==0x10600093
assert 0x80069450+0x93*4==0x8006969c
code={a:word(a)for a in range(0x800db698,0x800db6b8,4)}
for n in range(256):
 r=[0]*32;r[31]=0xdead0000
 m=Machine(code,0x800db698,r);m.put(0x80155869,n,1)
 while m.pc!=0xdead0000:m.step()
 assert m.r[2]==(0 if n else 0x6001)
 assert not m.writes and not m.load_hazards
code={a:word(a)for a in range(0x800db978,0x800db998,4)}
for current,want,status,same in [(7,7,0x81,True),(7,8,0x81,False),(7,7,0x80,False),(7,7,0,False)]:
 r=[0]*32;r[3]=0x80155720;r[16]=want
 m=Machine(code,0x800db978,r);m.put(0x80155868,current,1);m.put(0x8015586b,status,1)
 while m.pc in code:m.step()
 assert m.pc==(0x800db9e0 if same else 0x800db998)
 assert not m.writes and not m.load_hazards
out={'schema':'srw2-f-preparation-audit-v1','original_boot_sha256':sha,'source_revision':'f24a5b130d9b2c3268012328ad1bc5c77d1992e3','sequence':{'common_subtree':'80011BA5','music_request':'80011CDD','music_queue_wait':'80011CDF','numeric_confirmation_ui':'80011D16','enemy_menu':'80011D48','enemy_input':'80011D55','player_input':'80011DCA','native_calculation':'80011E4F','normal_presentation_scene':'80018114','native_short_path_merge':'80011E64'},'sound':{'handler60':'800DB4E4','subtable':'801226A4','wait':'800DB698','queue':'80155869','request':'800DB6B8','same_song_guard':'800DB978..800DB990','same_song_id':'80155868','ready_state':'8015586B == 81','native_requests':'800DB9AC..800DB9D8'},'cancel':{'return_music':'80011DDD (60/0F)','wait':'80011DDF (60/05)','return_to_selection':'80011DF5 relative03 -> 80011BCF','enemy_reselection_ui':'80011D80','enemy_menu_loop':'80011D45'},'checks':{'native_wait_queue_values':256,'native_same_song_guard_cases':4,'native_model_load_hazards':0,'game_execution':False},'F_reference':{'evidence':'Previously verified original F sequence, read from SRW3 PREPARATION_VERIFICATION.json in this audit; not independently rerun against F binary this audit','original_exe_sha256':'8b02aae34321c7f4286d9ad9ca995d7ccddec49e6b4c842b8da56c5655d10d9d','music_request':'800119D5','wait':'800119D7','numeric_confirmation_ui':'80011A0E','source_url':'https://github.com/nabu1979/romhack-srw3-rebuild/blob/main/analysis/ps1-ui/battle-skip/f-style-unification/PREPARATION_VERIFICATION.json'},'decision':'Preserve SRW2 original preparation order and same-song/cancel/reselection paths. No new preparation loop, relocation, input reservation or NEW-specific raster repair is justified.','limits':['Static script/instruction and bounded synthetic native-instruction model, not frame or actual game runtime validation.','Native scene18114 starts after original D0/F0 decision and is excluded by short path; every nested animation load was not independently classified here.','F source reference verified previously; this audit directly reverified SRW2 binary only.']}

print(json.dumps(out,indent=2))
