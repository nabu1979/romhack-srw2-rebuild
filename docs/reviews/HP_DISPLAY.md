# Independent SRW2 display binding review

Read-only comparison of candidate `battle-analysis/candidate/analysis/result-display/native_display.py` to the exact original BOOT (SHA checked by `review_display_bindings.py`). This is source provenance, not emulator verification or proof that every gameplay situation is admitted. No original code/pixels are emitted.

## Assigned fields

- `80155cd8`: signed number delta read at `800652c4`; absolute decimal conversion stores original signed value at GP+1c4 (`8013b124`) and digit count at GP+1c0 (`8013b120`). `800652ac..65368` establishes this directly.
- `80155cdc`: gauge actor index, native `80066078` routine reads at `80066088..660e8` and uses unit stride 16. `80155cde` is the paired display parameter; native gauge mode is independently read from `8013b240`, with masks 80/70/0f in `800660c8..661dc` and `800662d0..66354`. The lease preserves all 8 parameter bytes, not just values written.
- `8013b21c`: number sign-count selector; `80065310..65328` includes an extra glyph when nonzero. `8013b2a0`: two-halfword number palette parameters consumed at `8006532c..65348`.
- `8013b2d8`: gauge palette parameters consumed by native gauge path `800662d0..66354`.
- `8013b120` 12-byte lease includes digit count, gauge position at +1, signed value at +4, camera offsets at +8/+9. Native coordinate routine `80064eb4..64f3c` writes `8013b388/38c` world-to-screen results and reads GP+1c8/+1c9 (`8013b128/129`). The second 8-byte lease covers the two derived coordinates.
- `80156752`: script counters = `80155f28 + 82a + index*2`. Native number setup at `80065300..65328`, gauge setup at `800661cc..661e0`, and wait/branch handlers at `800651b4..652a8` establish layout. Six-byte lease covers indices 0..2; admitted script closure remains the sibling review's responsibility.
- `80155f28` bit 200 is an original renderer pass prerequisite, not an invented completion flag: `8005bb70..5bb80` gates calls beginning with `8005c070`. Preflight requires it, without modifying it.
- Original setup `8005aa84` installs callback `8005b7cc` into `8015afac`; candidate requires empty callback before ownership and this exact callback during ownership. Renderer/pool/descriptor/queue exact extents were independently reviewed by the battle reviewer; this review does not replace that closure proof.

## Window hook

`800869b4..869d0` selects table `8012179c + window*8 + buffer*4`. Four pointers are `80182f1c`, `8017e91c`, `8018ce1c`, `8018881c`. Renderer `80070ba8` retains window in s6; `80070e28` initializes row s5=0. Native current-buffer global is `8013b2d0`; selected packet pointer is s2 before hook `80070e80`. Row loop at `80070f40..70f48` returns to hook and terminates after 28 rows. Candidate guards first row, two windows, two buffers, and exact pointer.

Native initializer `800869f8..86a58` sets 40 columns x 28 rows with 16-byte packet stride, x=column*8, y=row*8. SDK `80108aac` writes packet byte3=3 and byte7=74; original `80086a34/38` OR1/ANDfd yields 75. These agree with candidate template restoration. Displaced instructions at hook are s3=0 and v0=fp<<2; candidate must retain them and original callee state.

## Result and limits

No binding mismatch found in this assigned subset. Reproducible source gate checks 28 key original words and four window pointers, with whole-BOOT identity: `python media-analysis/review_display_bindings.py private/identity/BOOT.bin` → PASS.

The pointer checks do not prove rendered appearance. Async ownership, same-epoch capture, metadata restoration, fault routing, and actor/skill admission require the sibling's integrated emitted-MIPS model and source-closure tests. No modified media was created by this review.
