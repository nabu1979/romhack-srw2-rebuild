# SRW2 title exit: remove the exit blackout, not global fades

## Exact proposal

Authenticate the original SRW2 BOOT and MAP_EFF independently. Replace only:

- MAP_EFF offset `0x182E..0x1830`: title-exit `70/47` → native branch03 to next command.
- BOOT script address `0x80010C8F..0x80010C91`: immediately subsequent `70/46` → same branch.

Both replacements are three bytes `03 02 00`; branch displacement is relative to
the first operand, independently verified in native handler `0x800696B4`.
No code hook, extra RAM, allocation, resource edit or timer manipulation is needed.
`plan(original_boot, original_eff)` returns pure diff tuples plus a report.
Candidate v1 remains unchanged. This original-authenticated recipe is composed only when v2 is explicitly selected.

## Why this pair

The native colour helper `0x8005F4E0` subtracts the scalar from RGB: scalar256 is
black; scalar0 is original colour. Thus **47 darkens; 46 brightens**. This is based
on native instructions, not inferred from the increasing/decreasing scalar.
The title main script first completes original signal/cleanup coordination, then
47 darkens the palette. After effect completion, the BOOT caller enables map draw
and46 brightens it again. Removing both preserves the already-bright map instead
of briefly blacking it out after the title disappears.

The initial title46 at `0x80010C7D` stays unchanged. The later46 at
`0x80010CC1` also stays unchanged: with the bright-state bit already set, the
original handler returns immediately without palette writes. It must not be
removed as an unrelated broad fade suppression.

## Preserved boundaries

- Title root, children and hold (the separate English-only job suppression is not
  part of this proposal).
- Signal20/wait21, signal4/cleanup child/wait4, signal0/root end.
- Main wait0 before the removed47; original return08 after it.
- Original effect wait/helper call, map draw enable80/0A/1, resource loads,
  renderer state restoration and subsequent event setup.
- All native fade code and all other script call sites.

## Evidence and verification

`test_title_exit.py` reads the original inputs and executes their actual native
branch/colour/fade instructions in the repository's small MIPS component model.
It includes12 colour-direction cases, both replacement branch sites, native47→46
sequences at original step16 and v1 step64, and the later46 bright-state fast path.
Original fade call counts were17/18 and5/6 respectively; the later bright-state46
returns in one call and leaves the shadow palette unchanged. Four wrong-original
inputs are rejected. Exact six-byte scope and unchanged root/entry/later commands
are checked. These are component tests, not full emulator gameplay observations.

Initial analysis mislabeled46/47 by scalar direction. Independent review and
native colour execution corrected that before a patch was adopted. The earlier
suggestion to alter10CC1 is explicitly withdrawn.

## Integration

The existing v1 stage recipe changes the step operand at both proposed sites16→64.
The composer must explicitly account for these two overlaps and let the entire
three-byte v2 branch replace them; no implicit arbitrary last-writer-wins merge.
Keep v1 selectable/reproducible. Japanese-only English removal is owned by the
separate presentation component and must preserve the same root/cleanup contract.

SRW3 primary reports establish the intended map-overlay/cleanup behavior and
bounded native title implementation, but its addresses, byte sizes and prior
runtime observations are not SRW2 validation. SRW2 visual appearance, all-stage
coverage and original-game asynchronous interaction remain runtime-unverified.
