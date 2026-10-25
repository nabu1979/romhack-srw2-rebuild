# SRW2 presentation investigation and conservative components

Original identity: SLPS_024.06, BOOT SHA256
`da592e34cdfb8e254f2cb5f89aef9063a194cbeab6395c29278ffa21dae84928`.
Self-authored sources only; private original bytes remain outside the repo.
No media written and no game runtime success claimed.

## Opening narration

`prologue_plan.py` authenticates original BOOT and 2_SCE plus native dispatch
and signed-relative branch semantics. The single mode10 opening starts at
SCE `2E7A`, polling `2E80`, branch table `2E8C`, cleanup `2EE0`.
Eight clips27..34 use group377. The five bytes `62/00/groupLE16/clip`
are one complete audio command, **not** a separate opcode79. Native handler
`800DC6BC` forms the audio request and returns6004 (four operand bytes).
Eight table low-byte displacements become old+5, landing on the existing03
return-to-poll. BGM, text/controller, full skip, audio stop/task cleanup remain.
Candidate SCE SHA256: `300ad1a70e4affba37d7384baebd45cc00ffd4f637c80c57d9e658f4b9021059`.
Original SCE SHA is gated in the module. Four wrong/partial/double-patch cases
are rejected; the exact eight-byte diff and unchanged returns are tested.

## R1 hold acceleration

The original callback is `800E89C8..800E8B68`, task15 pointer `80122BE4`,
SHA256 `f28b24bfd9bb6d901effd75c778bc7040a67ae5bb764cbdb50b48f7194244407`.
A2/01 registers it at `800EEA2C`. GP is8013AF60; render/visual/thread fields
remain GP+314/+374/+368, but frame index is **absolute8013B2D0**, not EX GP+370.
Held/pressed inputs are80154A54/52. Native helper targets are separately read.

Mode10 dispatch at `80052C88` enters `800E7CB8`. Its controller helper call at
`800E7EF4..800E7F04` uses archive entry36, data offset1000. Archive entry36's
relative offset pair resolves to Z_SMAP `152758..15F7E3`. Native loader
`8005893C` uses8-byte slots and relative offsets. Decoder `80053E8C` is MSB
literal/long/short backreference; `visual_decode.py` reproduces that bounded
format. Independent SRW3 decoder matches all135904 decoded bytes. Decoded
SHA256 `7c3e240adb703f94de858e975865b7bfd77b54ca3618b6c944c34547a7632727`.
Only the private decoded data was stored, not source-controlled.

Controller+1000 begins with16 threads. Thread15 offsetE9C contains wait1,
input test mask0820, signed loop and full-skip cleanup. Native controller
copy `800E93CC` copies8192 bytes to8016A818 and initializes per-thread live
operand pointers. Thus normal input operand PC is **8016B6B8** (base+E9C+4).
Do not accelerate ending modes34/35 or other controllers.

`prologue_callback.py` emits428 bytes at explicit reviewed high-RAM address
(default80206000). It preserves the native callback for fallback. Six updates
maximum require R1 held, no START/circle held or pressed,16 threads, zero
pending signal and exact mode10 normal-input PC. A signal ends repeats; image
rendering happens once. Original palette call order is0C,0C,14,14. Ten synthetic
MIPS delay/ABI cases pass; these are not actual PS1 runtime tests.

## Stage title

`stage_title_plan.py` is intentionally conservative. Native boot stage path
contains **one** background selector150 at80010C77, MAP draw-off at80010C7C,
then effect63 queued at80010C82. Effect63's first/repeat slots both reach751,
call179A, common setup1804, child main1818, root1832. The root has119 decoded
instructions and33 job spawns, unlike EX's13 jobs. Original reading hold is42
at1A63, followed by signal20/wait21 and later palette cleanup/end.

Recipe: bypass only background81/12/150 with main03 relative+2, set existing
MAP draw operand1, suppress native stage-title voice JAL at800A5458, increase
hold42→180, and optionally change title fade steps16→64 at boot80010C7F/
80010C91 and MAP_EFF1830. Native fade70/46 subtracts to0,70/47 adds/clamps256;
flags and completion code stay unchanged. All33 jobs, texture/palette payloads,
coordinates, signals and remaining scripts remain intact.

81/1F voice handler specifically reads stage-state+12, looks up80121AE4,
requests group377 and returns6001. Raw caller search: SCE none; MAP_EFF1826 is
the title command, while5A80/5AB2 are operand bytes inside81/0D texture commands;
BOOT1C78C is integer-table value1F81. This is static scope evidence, not an
all-dynamic-path claim. Independent review should resolve any scope concern
before integration of handler-level suppression.

**English/character suppression is not implemented or claimed.** SRW2 title
jobs differ substantially from EX and visual attribution remains to be proven.
Retaining them is safer than suppressing Japanese title or shared palette work.
Tests authenticate original source, exact diffs,119 instruction boundaries,
33 preserved spawns, later root cleanup and four negative identities.
Candidate withfade: BOOT `6dfebcfa165ee2d50824381902ee61ee1f92dc060ed1ce32e0ed96427ec761b8`;
MAP_EFF `3976768d83da69787d181961a8fccaca566a0a63ff99cf276eba4cbfc1b818b4`.

## MAP weapon character-cut-in: investigation, not a patch

Native effect4D: table route7BC→main46F8→preludeCAF2.
Native effect4E: table route7C2→main4AC8→preludeCE06.
Both converge on presentation regionCB5A..CB7F; cleanup begins61/03 atCB7F.
Original BOOT has corresponding effect enqueue commands at80012008/80012010.
EX's analogous offsets must not be treated as SRW2 evidence by constant delta.
Weapons/raw-selector provenance, precise visual character attribution and full
61/70 command side-effect boundary need further independent proof. No MAP
cut-in suppression is included in the current components.

## Integration boundaries

Each transform accepts original inputs only. Compose separately authenticated
deltas in the integration builder; do not feed stage-modified BOOT into
original-only validators. R1 requires loader CRC,8 MiB probe, cache flush,
non-overlapping ownership and exact task-table preimage. Original scripts,
original callback and original game state must remain recoverable. No CLI here
writes media. Root project owns packaging, aggregate tests and user trial.

Additional MAP selector provenance: main85 handler800889EC uses subtable80121838.
Sub3 is80088D48; operand2 selects active weapon record from base[8013AF9C]
and command index[8013B31E], stride20, reads u16+32, shifts2/masks3F,
returns5002+2*selector. Stage/MAP boot switch at80011F55 therefore uses
relative16 table80011F58; selectors0/1 land80012008(effect4D), selector2
lands80012010(effect4E). This proves selector/effect reachability but does
not yet establish a list of named weapons or visible asset attribution.


## MAP draw operand: native SRW2 proof

Main opcode80 table entry8011D024 points to80084E60. Its own subtable is
8012175C; sub0A entry80121784 points to800871EC. This leaf reads operand+1.
Zero clears only bit0 of word8014F648 (`AND -2` at80087210), one sets only
bit0 (`OR 1` at80087234); other values toggle bit0. Both chosen paths return
6002 at80087264, perform exactly one store to that display-state word, and
make no calls. No unit/HP/skill/map-terrain field is modified by the handler.
The drawing path loads this word at80074888, masks bit0 at80074890 and skips
to8007492C when clear. When set it calls80074B6C at8007489C; that routine
selects frame-indexed primitives and emits textured tiles (for example the
2x2 UV/CLUT packet loop80074E38..80074EA4 calls8010896C). Thus operand0→1
keeps the existing map drawing path enabled while the title background load
is bypassed. These native dispatch, setter and reader words are now explicit
GATES in stage_title_plan, in addition to the full BOOT identity. This is
static native behavior evidence, not a claim of visual emulator verification.

## Production API and test checklist

- `prologue_plan.plan(original_boot, original_sce)` supplies authenticated
  narration deltas; `transformed_copy` returns the patched SCE and report.
- `stage_title_plan.plan(original_boot, original_map_eff, fade=True)` returns
  `(patches, report)`; patch tuples are `(input_name, offset, before, after)`.
  `transformed_copy` returns `(boot_copy, eff_copy, report)`.
- `prologue_callback.validate_original(original_boot)` checks exact native
  preimages. `generate(base=0x80206000)` returns `(blob, listing, labels)`.
  Parent owns loader installation/task-pointer rewrite/CRC and memory map.
- `visual_decode.decode(compressed_bytes, limit=...)` is read-only analysis;
  no decoded proprietary visual data belongs in the public repository.
- Run `test_prologue_plan.py BOOT.bin 2_SCE.BIN`,
  `test_stage_title_plan.py BOOT.bin MAP_EFF.BIN`, and
  `test_prologue_callback.py`. The production callback tests import the repository-local
  self-authored `implementation/loader/mips_model.py`; no external checkout
  is required.
- Independent reviewer additionally ran64 original/emitted ordinary callback
  cases with caller-save havoc. These and10 synthetic callback cases are
  model tests, not actual game execution. Runtime checks remain pending.
- Initial candidate explicitly omits unproven title English/character removal
  and MAP weapon character-cut-in suppression. No further sprite decode is
  required to integrate this conservative initial scope.
- `test_map_draw_flag.py BOOT.bin` additionally executes the authenticated
  native 80/0A leaf in the same bounded model:18 cases over zero/set/toggle
  operands and diverse initial flags, exactly one store, other bits unchanged,
  no load hazards, common6002 return. This also uses the local model dependency.

Production relocation re-ran all tests, including `test_prologue_equivalence.py BOOT.bin` (64 cases). Parent independently inspected the dedicated voice leaf, relative background bypass, MAP flag native setter/reader, and exact wait/fade/cleanup boundaries. No title job was removed.
