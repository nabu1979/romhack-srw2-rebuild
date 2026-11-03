# SRW2 music raw-cache component (2026-10-25)

Self-authored component adapted from accepted EX source at e6d8a371f3387f980c18051faa42722708fa0c6d. SRW2 original BOOT is pinned to da592e34cdfb8e254f2cb5f89aef9063a194cbeab6395c29278ffa21dae84928 (SLPS_024.06). No global address delta was used. Integrated in v1 and preserved through v3. Component tests are not independent game/runtime tests; see [validation](../../docs/VALIDATION.md).

## Independently decoded original contracts

- Music first chunk function 80056B50 receives a0=index/a1=original destination/a2=capacity. Its only direct caller 80054F78 supplies a1=801C0000 (80054F64) and a2=30000h (delay at80054F7C). The chunk function bounds logical size by capacity, aligns file offset and tracks leftover in the original sound structure80155720. Subsequent call80055358 derives both raw and decode destinations from that structure, adding live leftover. This supports an intentionally conservative cache admission interval801C0000..801F0000 and max30000h; these are not claims about all game buffers.
- Two mode6006 read calls:80056C60 and80055358. Both call80057FB0 with decode=-1 and equal raw/decode destinations. Mode6007 calls800560AC/80056DE0 and unrelated call800A52BC remain original.
- Read80057FB0 preserves job tuple backend+4, mode16-bit+12, offset+16, decode+20, logical length+24, raw destination+28, decoded destination+32. It returns original slot0..7, or-1. Allocator80057EF4 uses eight36B slots at80155510 and returns only free/done statuses80/8A/81. Exactly five direct allocation calls exist:80057FD4,80058530,8005876C,800588A0,80058AF4.
- No-decode successful completion hooks8005A248/A24C, before queue decrement at8005A254..A264; failure/retry and decoder completion are separate. Earlier8005A168 calls original SDK sync800FFFC8 and only result0 reaches this path; decode=-1 is checked8005A1D8. Original status8A and queue decrement occur once.
- Original queue count is8014FFC4. SDK sync800FFFC8 sets s1=80124BFC and reads remaining count at s1-8=80124BF4, with negative/error retry semantics. Cache hit requires game queue and remaining count zero, plus SDK auxiliary flag80124C04 zero: original80100090..A8 returnsbusy1 if that flag is set while remaining is zero. Original SDK/DVD/CD/SPU consumers remain unpatched; no game audio quality/performance conclusion is drawn from model tests.
- Cache hit sentinel8 is accepted by original poll8005A7C8: any ID>=8 returns0 (done), while the read caller only rejects-1. The original first and subsequent sound-state updates run unchanged after the adapted read.

Only successful immutable sector-rounded bytes are retained, under namespace2/file6/format1. Hit synchronously copies into the exact original lowRAM destination. Unsupported/wrapped/unaligned/out-of-range/busy requests preserve original read. Job slot generation observes all five pinned direct callers; wrap disables cache until cold init. No image, decoder, normalizer, SDK/SPU destination or pointer changes.

## Reservation

Code pool80208000..8020C000, bridge8020C000..8020D000, observer8020D000..8020D100, init8020D100..8020D200. Metadata80210000..80210C20, state80214000..80214050, generations80214100..80214120, payload80300000..80800000. These exactly match parent reference-ex implementation/layout.py authored reservations, not original-game addresses. Whole-core review, cold init and 8MiB probing are part of the integrated builder. Keep these requirements when rebuilding.

## Verification

`python analysis/music-cache/test_component.py` runs emitted allocator/bridge/observer and **actual pinned SRW2** first caller80056B50..56CC4, later caller80055324..553A0, allocator/read80057EF4..58078, completion8005A228..A268, and poll8005A7C8..A834 with synthetic payload. PASS: A-B-A causes2 reads, exact padded copy, independent SDK-busy and queue-busy fallback, same sound-state after original/cached callers, original stack/callee-saved registers, stale/incomplete refusal, generation overflow disabling.

This is not a CPU emulator of the full game; CD DMA, SDK and SPU playback are not executed. Tests require private/identity/BOOT.bin; original data/code is not committed. The authored component sources are the review target.

## Independent-review correction

The first component replaced A24C/A250, but independent review found original jump80059AD4→8005A250 with delay v1=80. That failed design is superseded. Current hook is8005A248 jump /8005A24C replayed originaladdu v0,v0,v1. Bridge sets status8A for successful completion; original sharedstore8005A250 is untouched. `test_completion_seam.py` scans all original direct jump/call/branch targets (no direct entryA248/A24C), and compares original/patched59AB0→59AD4→A250→A474 for all8 slots: allregisters/memory/writes match, status80 and queue decrement preserved, no cache code executes. The SDK auxiliary busy guard was also added after review. Latest bridge is1520B; earlier1496B results are superseded. These regressions strengthen source/model evidence, not game testing.

For private-input tests, set `SRW2_WORK_ROOT` to a workspace containing `private/identity/BOOT.bin` and the verified private extraction. The default is the repository root. No private inputs are stored in Git.

