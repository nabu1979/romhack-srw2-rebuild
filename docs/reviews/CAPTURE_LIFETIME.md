# Independent capture / CPU script lifetime review

Reviewed `candidate/analysis/result-display/capture_component.py` SHA256 `50e2fe55e1b1c5ba0ed26dbeb932ee1f45d287098ad7b4b2186d685a13f4685f`. Native display is under active refinement; test run below emitted 9340 bytes. This is model/source evidence, not native emulator execution.

- The natural handler is the exact SRW2 `800a52f4`: builds rectangle(832,0,86,256), StoreImage destination8018701c for direction0, restores for other direction, returnsD002. Its SDK raw callback801057c8 takes rectangle a0 and buffer a1, no incoming stack args. Capture preserves a0..a3 into original handler and saved callee registers; raw observer preserves native v0/v1. Loader observer preserves all incoming regs and old stack arguments except exact two displaced instructions (sp-40 and t3=a1), and invalidates only low-byte fileID22.
- Capture authenticates dynamic low-RAM base from exactly two native operand offsets, full53893-byte CRC plus critical words; fixed legacy BANK is test-only. No assumption that staging is801c0000.
- Raw receipt requires exactly one matching transfer, zero raw result, successful DrawSync(0), original D002, unchanged VM operand and epoch. Duplicate/missing/failure paths never publish. Source is revalidated before and after script copy.
- Publication records same nonzero epoch for capture and renderer. Descriptor bank3 tables must be present with exact roots, start offsets, counts/capacities. Copies17number/gauge rows (238bytes),4zero rows(56bytes),272palette entries(544bytes). Every one of21 descriptor successor words must be zero; unsupported chains reject rather than using overwritten live metadata.
- Authenticated CPU bank is copied to private80250000..8025d285 (exclusive) before publication. `roots_valid` and `bank_valid` validate this private bank, never original staging. Display enqueues roots using CAPTURE+44 (private base), not CAPTURE+36 (source base). Fullword queue→task transfer was separately authenticated. Original staging can then be reused without retaining an executable pointer into it.
- Display saves all leased task/queue/metadata/CLUT ranges before installation. On normal retirement task pool and queue, metadata, CLUT and leased globals restore before publishing ready; native window restoration is deferred with a four-bit pending mask. Another prepare is blocked until all four exact windows/buffers clear pending. This is full template repair of packet headers/coordinates, not a claim of visual testing.
- Capture invalidation or foreign task streams during active display fail closed; they do not silently continue on stale metadata. This review does not certify the transitive unit-unpack global-write closure (reported separately and under repair).

Re-ran supplied emitted-MIPS tests:

- `test_capture_component.py`: 59 immediate/deferred transfer/ABI cases;6passthrough; real CRC/root mismatch;7loader ABI cases; invalid size;14metadata registry/closure rejection cases PASS.
- `test_script_snapshot.py`: overwritten original staging independence, private fullCRC/root mismatch, epoch/auth/publication/base rejection PASS.
- `test_native_display.py`:58 admission rejection cases; all21 nonzero chain rows rejected; zero-row restoration; queue/pool/metadata/global restore; four window buffers; secondary foreign stream rejection PASS.

Logs: `capture-review-test.log`, `snapshot-review-test.log`, `display-review-test.log`. No modified game media generated.

Subsequent unit-unpack issue resolved by same-ID/already-set-bit admission and source-proven a2ff bypass of other mutating helpers; see `HP_OWNERSHIP_REVIEW.md`. Additional independent20guard-boundary tests PASS. This does not upgrade model tests to native gameplay verification.
