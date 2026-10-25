# Independent SRW2 title-exit preservation review

## Conclusion

Approve the narrowly bounded proposal for integration/model testing: replace only MAP_EFF182E..1830 (70/47) and BOOT80010C8F..10C91 (70/46) with native03-relative-next branches. Do not change entry fade80010C7D or later80010CC1. No original/candidate/source files were modified in this review. Full visual/emulator verification is still pending.

## Independent native evidence

Exact original BOOT SHA da592e34cdfb8e254f2cb5f89aef9063a194cbeab6395c29278ffa21dae84928 authenticated. `test_native_fades.py` executes original instruction words with the existing load/branch-delay model, extended locally only for MULT/MFLO/MFHI. 144 colour/amount cases cover5F4E0 RGB subtraction and5F388 packed-channel interpolation. Both actual handlers were run over complete palette loops; already-target-state paths were checked for zero palette stores.

- Native46 (800D90E8) enters when flag80154A70 bit0 is clear: sets busy2000, amount256, initializes shadow palette black, sets bit0, then decrements amount to0, restoring brightness. With bit0 already1 it returns6002 immediately, clears busy2000 and sets amount0; no palette store.
- Native47 (800D92DC) acts when bit0 is1: starts amount0, increases to256, interpolating source colours toward black; clears bit0 and busy2000 on completion. With bit0 already0 it returns6002, sets amount256, without palette stores.
- Therefore46 is black→bright,47 bright→black. Earlier opposite interpretations were withdrawn before adoption.
- Native03 at696B4 computes operand+signed16 displacement and returnsF000. Dispatcher F000 entry6967C resets the phase word GP+2B0 (8013B210) before fetching the new opcode, so a branch-to-next cannot leak fade phase state.

## Cleanup precedes the proposed skip

Root1A63 hold is preserved. At1A64 root sets renderer signal20, waits21, clears4, spawns original cleanup child1A7B, waits4, sets0, and terminatesFF. Cleanup child sets palette blend amount0 (FA03), processes palette ranges1000/1020/1030 through nativeFA02, increments amount32 (FA04) and loops8 times, then signals4 and terminates. NativeFA02 writes only the specified live palette spans via5F2A8; FA03/04 own blend scalar801529D0. This is the original title-specific disappearance process, not the global full-map fade.

Main1824 waits20, retains voice/voice-idle and signal21, then182C waits-and-consumes0. Only after this original root/cleanup handshake is complete does the removed47 run. Original1831 return08 remains. All title sprites, child cleanup, timing/hold, original wait/helper call and existing input/skip paths remain byte-identical in this proposal.

## Resource replacement is not newly exposed by the pair removal

In v1 the first exit46 at10C8F already completes to brightbit1/amount0 **before** resource sequence10C92 onward. Pair removal preserves that same state at the same resource boundary:80/02/3F, B3/B4/B5 loads with7A/01 fences,7B5/6/7,81/1D restore,80/05 window initialization remain in original order. Thus this change does not expose a previously black-protected resource section. Native80/02 updates unit-render flags only; original81/0D loads/decodes assets;7A/01 polls load state. No resource command is skipped or moved.

Later10CC1 native46 remains on its same already-bright fast path, independently verified palette-write-free. Resource/helper transitive behavior and frame visibility are not claimed fully emulated here; preserved operations and identical entry state bound the change.

## Integration gates

Two explicit overlaps with v1's16→64 operands must be replaced by full three-byte branch recipes; do not allow arbitrary last-writer-wins edits. Authenticate original inputs, exact six-byte patch scope, unchanged root/cleanup and entry/later fades. Recompute finalBOOT loader allowlist/CRC, MAP capture CRC/critical specification, wrapper and manifest. Keep v1 reproducible. Retest loader/model/media integrity after integration; user-visible stage transition, title removal and no-blackout appearance remain a runtime check.
