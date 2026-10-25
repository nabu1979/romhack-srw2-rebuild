# Supplement: bounded HP native side effects

Exact original hashes and three admitted script ranges are those in `battle-analysis/HP_CLOSURE.json`; no whole-bank executable relocation claim.

## Queue-to-task pointer (closed)

Renderer `8005bb14` selects queue base renderer+208; `8005bb40` calls `8005bbdc` with each 16-byte queue entry. Task creator obtains pool pointer renderer+10, computes slot*40, then both branches move queue+4 by full `lw` to task+10 (`8005bc58/60` for nonzero queue byte0; `8005bd04/0c` for ordinary zero byte0). No 21-bit mask or recomputation touches the stream word. Task+14 is zeroed. Existing closure proves F0 emits a full child pointer into queue+4 and interpreter reads task+10. Thus private high-RAM child streams survive this path.

## FA/FB subhandlers

FA table `8011c5bc`; FB table `8011ccbc`. Both dispatcher advances operand +2.

- FA44 → `80062c50`: writes task x/y (+4/+6) only, reads orientation global `801506c0`; no external store.
- FAF2 → `8006447c`: decrements indexed counter `80155f28+82a+2*(operand&f)` when nonzero. Requires actual bounded script operands to remain indices0..2 (leased six bytes).
- FB00 → `80064ca8`: task coordinates; `8013b388/38c`; GP+1c8/1c9 camera bytes. These are covered by task pool and named leases. Actor/grid/camera tables read only.
- FB02 → `800651b4`: branch on counter, no external writes.
- FB04 → `800652ac`: decimal count GP+1c0 and signed value GP+1c4, indexed counter; palette helper copies into `8019c000 + palette_index*2`. Candidate number index1102 falls within live palette backup8019e000..e21f.
- FB05 → `8006536c`: task glyph+8 and delay+19, stack-local formatting; no additional global write.
- FB0C → `80066078`: gauge count GP+1c1 and indexed counter, **plus helper800b5a10 side effect below**.
- FB0D → `800662cc`: gauge palette copies at indices10d8..10ff (candidate mode38 =3x8), and GP+1c1 update. Palette writes lie8019e1b0..e1ff inside backup8019e000..e21f.

## Extra global write requiring admission refinement

FB0C calls unit unpack helper `800b5a10` at `800660ec` with output=sp+10, input raw unit index, third arg ff. Most writes from that routine are to its caller-owned output (including suspicious `800b5c2c`: v1=s3+loopindex, NOT raw record).

But `800b5a6c` loads u16 from pointer `8013af9c` (original value8019a068) and calls `800b1978` with a1=1. That helper uses table entry `80121c7c = 1ff` and performs an unconditional bit-set into:

`idx = (u16[owner] + 0x1ff) & 0xffff; addr = 0x80155630 + (idx >> 3); bit = 1 << (idx & 7)`.

Native store is `800b19bc`. This is not in LEASED. Do not claim all side effects covered without resolving it. Preferred conservative admission: authenticate owner pointer, require the computed bit already set and owner ID stable through display. Then native OR is idempotent, with no new mutable gameplay-state change or broad rollback. Original calculation also calls this helper (e.g.80093d54/80093d84), but that alone does not prove all paths/preexisting bits.

Remaining transitive helper audit in unit unpack is separate; this review is not a blanket no-side-effects certification. Integration was explicitly placed on hold pending resolution. No candidate changes were made here.

## Resolution update

Independent collaborator established original calculation calls unpack before command exclusions; the candidate now uses `unpack_idempotent` at preflight and every identity check, authenticating owner pointer/table, requiring the existing bit and pinning the owner ID in state+4872. This reviewer checked source/encoding and ran existing3prepare+8drift tests PASS. Added `review_unpack_guard.py`:20 emitted boundary cases over IDs0,1,7,8,255,256,fe00,fe01,fffe,ffff and set/unset flags PASS, including unsigned16 overflow and variable-bit encoding; gameplay bytes unchanged.

Other suspected transitive writes in B7938/B6830 are unreachable for HP: FB0C passes a2=ff, B5A10 saves s6, and `800b65b0..65b8` branches directly to epilogue6650. Independently checked these words. Collaborator audited reachable B667C arithmetic helpers as output-buffer-only. Therefore no speculative new global lease is required for those unreachable routines.
