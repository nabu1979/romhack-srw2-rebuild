# SRW2 guarded resident loader foundation

This authored bootstrap is integrated in the current build; its evidence below is limited to loader contracts. See [reproduction](../../docs/REPRODUCING.md). Adapted from the accepted EX self-authored loader at e6d8a371, with independently verified SRW2 BOOT identity and geometry. Exact original SHA256 is required; the independently reviewed initial stage-title/fade target hash 6dfebcfa165ee2d50824381902ee61ee1f92dc060ed1ce32e0ed96427ec761b8 is explicitly allowed alongside the original. The reviewed v2 title target is also explicitly allowed in the source. Unlisted modified hashes are rejected.

Original SLPS_024.06 loads at 80010000, length12B800h, entry80053BC8, stack801FFFF0. Loader staging801E0000 and code801E8000 do not overlap the original load body. Original BSS/stack-size header fields are zero. The bootstrap uses BIOS lowRAM reads only, full header/body CRC, chunk CRC before and after CPU copy, an owned-word 2/8MiB probe with restoration, all preimages before any patch store, flush before init and after patching, and original register/critical-state handoff. CRC protects ordinary corruption, not adversarial authentication.

No gameplay hook is authorized by this loader alone. Integration must prove all code/data reservations, every hook contract, initialization, title-transform identity and media ownership. Core is bounded to80200000..80210000; runtime state starts afterward. A helper failure returns to the already-verified unpatched original; original target identity failure stops.

## Tests

- `python test_loader.py --support .`:11 model fault/success cases plus32768/32772-byte boundaries. BIOS and whole CRC calls are stubbed in these control-flow cases.
- `python test_crc.py`: emitted CRC instructions executed in the delay-aware model against independent zlib for8 lengths0..2048. No load hazards.
- `python verify_original_contract.py /private/BOOT.bin`: private original SHA/geometry accepted; truncated/header/body/preimage mutations rejected. No media written.

Independent review additionally executed CRC to32768 bytes and inspected loader lifetime/non-overlap. These are model/static checks, not BIOS/IRQ/DMA/hardware or game runtime results.

