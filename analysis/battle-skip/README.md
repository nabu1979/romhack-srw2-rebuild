# SRW2 conservative battle skip

Self-authored MIPS emitters for the original PS1 SRW2 gameplay path on an 8 MiB
emulator. No game assets or original-ROM payloads are included. The current integration is v3; see [F-style changes](../f-style-v3/README.md).
The tests below provide static/component-model evidence, not independent emulator execution.
[User validation](../../docs/VALIDATION.md) is recorded separately.

## Scope

Mapped native confirmation at the authenticated player/enemy prompts can issue a
single private request. Native calculation runs once; conservative admission can
select the original D0-true short path. Original shared postlude and result commit
remain native. HP presentation uses the original numeric/gauge CPU scripts under
a temporary renderer lease. Unknown context, unsupported special results, changed
owners or unavailable capture take the original animation before lease acquisition;
an ownership violation during an active lease is quarantined, not silently restored
onto foreign state. This deliberate fail-closed behavior is not a claim that every
skill or special interaction has been validated.

## Native evidence versus models

SRW2 BOOT SHA, handler tables, GP globals, operand-relative call prefixes,
calculation/commit hooks, input provenance, native D0/F0 branch behavior, original
SDK capture callback and MAP_EFF filename ID22 were independently inspected.
All six two-word hooks have no direct original control-flow or aligned literal
pointer targeting the second replaced word. That scan does not prove all possible
computed indirect jumps.

Synthetic emitted-MIPS tests verify receipt identity/generation, once-only
calculation/commit handoff, load delays and ABI, root cancellation, index GEN
preservation, rejection/fallback, metadata capture failure modes, CPU snapshot
reuse/corruption and exact renderer/metadata/queue/task/global restoration. Native
renderer tasks are explicit test stubs; these models do not run the complete game.

## Ownership learned from EX and revalidated for SRW2

Natural StoreImage raw completion and DrawSync must both succeed. Same-epoch
registered descriptor/palette metadata is copied while valid. A full-CRC private
CPU script snapshot survives original low-RAM reuse; only our HP task pointers
refer to that snapshot. Queue→task script pointers are native full-width words,
not masked low-RAM offsets. Bounded HP relative command closure is checked; this
is not permission to relocate the entire script bank.

Independent SRW2 transitive analysis found native FB0C unit-unpack also ORs a
scenario discovery flag. Original calculation normally sets it first. The port
adds a read-only guard: exact owner pointer, exact flag table, stable saved ID and
already-set bit are mandatory at preparation and subsequent identity checks. The
native write is therefore admitted only as an idempotent operation; no gameplay
flag is rolled back. Boundary tests include 16-bit wrap. Other scratch-writing
unpack helpers are unreachable in the HP call's native FF mode; no speculative
extra lease was added.

## Integration requirements

Use `implementation/battle_bundle.emit(original_boot, final_map_effect)` only
after authenticating original inputs and the explicit presentation recipe. The
original BOOT SHA gate is not compatible with feeding an already-patched BOOT.
Only the SRW2 53893-byte MAP_EFF size is allowed. Same-length presentation changes
must supply their final CRC/critical words. Do not copy EX appended-size allowances.
The bundle depends on `layout.py`, `runtime_init.py`, original hook verifier,
result-display emitters, assembler/model support and the title-specific index
module when enabled. Root adapter clears index ACT/VALID, retains loader GEN.
Cold initialization remains separate. A future title requires independent native
bindings, file identity, command/skill admission and ownership review—not offsets.

## Remaining limits

No original-game/emulator execution has been performed by these tests. The exact
native short-path scene targets and shared postlude are proven, but all nested
operations of the skipped scene scripts are not exhaustively executed. Runtime
HP glyph appearance/timing, all maps and skills, and asynchronous original-game
interactions still require testing. Preserve ordinary-admission fallback rather
than broadening accepted modes to conceal an unsupported case.

