# SRW2 MAP-start EFFECT index reuse

Component authored from accepted EX e6d8a371 design; every SRW2 binding below is independently decoded. Integrated in v1 and preserved through v3. The evidence below is component/native-model evidence, not an independent game/runtime result. See [validation](../../docs/VALIDATION.md).

## Proven scope

Original SRW2 BOOT SHA256 da592e34cdfb8e254f2cb5f89aef9063a194cbeab6395c29278ffa21dae84928. EFFECT.BIN at LBA213043, length3008393. Its first2048B SHA256 f9760fd7f08570039812e0b5c528e98964f17148f14c7c0d62893f2f169dc879. Six words for index179..181 are independently read and match the retained 24B pairs. BCD disc origin including150 lead-in is47:22:43.

START80010BE9, END80010C1E, before81/1D/01. Initial189 request operand80010BF8; subsequent179..181 read commands at80010BFA/10C06/10C12 and paired consume commands remain original. Other similar scripts at10C95/10FB1/137EC/13898 are deliberately out of scope. Not a global EFFECT cache and not image payload caching.

- Async local index pointer seam80058750 / continuation80058758.
- Sync seam80058998 / continuation800589A0, within sync loader8005893C.
- Original synchronous header result branch80058310, delay80058314, success80058318, failure800581E8. Original SDK read-sync800FFFC8 precedes branch.
- Generic VM fetch80069684 / increment80069688 / continuation8006968C. Native adapter replays both instructions; existing gp-relative store afterward remains original.
- VM pointer8013B1E8 and depth8013B208 correspond to gp8013AF60 +288/+2A8. Prefix array8014FF78 is independently read in original context save80069200..22C. Root script table slot80010614 must contain80010618. This title uses gp-relative accesses in dispatcher; it is not EX's absolute-layout assumption.
- File17 index pointer slot8011C318 derives original table8011C2D4 +4*17. Directory origin80150046 and length801500C8 derive original loader base8014FFC0 +42/C4 +4*17. Original file17/index189 call80085250 goes to8005893C.

Receipt requires exact file identity, success0, format3, old missing pointer, original staging801C0000, matching script operand/prefix/depth/generation, exact immutable pairs. Other requests preserve original pointers/read path. No global index slot or payload/GPU decoder modifications.

## Integration contract

Code8020E000..80210000 (2912B), state8021E000..8021E100, pairs8021E100..8021E118 match parent reservations. Parent root adapter must clear state+0 ACT and+8 VALID on **every** root reset, preserving generation+4. Cold init clears all once. Generation wrap refuses reuse. No second competing root hook should be installed. Existing capture observer at sync-loader entry must restore incoming ABI before prologue; this seam is later in same frame and must return through original epilogue. File17 must not act like MAP_EFF's file22 invalidation.

Potential saving: three repeated2048B header reads and setup/sync sequences in an authenticated scope. Original first header read, three payload reads and consumers all remain. No measured speed claim.

## Tests

- `python analysis/map-start-index/verify_bindings.py`: pinned BOOT/header hash, actual directory identity, hook preimages, root table, exact bounded read/consume topology.
- `python analysis/map-start-index/test_contract.py`: 52 ownership checks.
- `python analysis/map-start-index/test_native.py`: emitted ABI/load delay/success+failure replay,18 differential cases against actual SRW2 sync/async payload dispatch (indices179..181 at depth0/2/15),8 additional unsupported/owned-data rejection cases, generation/end/root invalidation.

All passed locally. Original BOOT is private test input, synthetic metadata supplies mutable test state. CD/SDK/game execution and timing are not tested. Caller must include cold init and root invalidation and authenticate bindings when building final media.

For private-input tests, set `SRW2_WORK_ROOT` to a workspace containing `private/identity/BOOT.bin` and the verified private extraction. The default is the repository root. No private inputs are stored in Git.

