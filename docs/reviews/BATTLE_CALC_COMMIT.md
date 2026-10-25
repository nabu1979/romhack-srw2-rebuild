# Independent calculation, commit and ordinary admission review

Original SRW2 BOOT SHA256 `da592e34cdfb8e254f2cb5f89aef9063a194cbeab6395c29278ffa21dae84928`. Read-only audit; no original game bytes included. This is source/instruction-model evidence, not emulator or user gameplay verification.

## Preserved original work

- 89 subtable801219D0 entries4/5 resolve to original calculation80093BC0 and commit800950FC. Candidate calculation wrapper calls original once on both admitted and rejected requests; preserves original post-call ABI. Lifecycle commit wrapper tail-enters original once after successful drain or prelease reject; exact consumed transaction tombstone does not call it again. Foreign commits with inactive tombstone fall through. Tests independently rerun:104 control,88 issuer,49 lifecycle,synthetic handoff. Original game callees are stubs in these tests, explicitly not a computation-equivalence claim.
- Original D0 condition reads flag1 through B9CBC. D0true atB9698 clears transient571C bit100 throughC14C8; false sets it throughC14E4. Actual original D0/F0 instructions independently executed in `test_original_shortpath.py`: true reaches script11E64; false reaches11E59.
- Skipped bytes11E59..63 contain91/02/00 (clears bit20 in80151CAC), call18114 and call1385E. Shared11E64 executes89/0A→972B0 (clears bit1 in801506C0), then shared call17005 and later nested11EE9 call. Original commit89/05 at11EEE remains. The candidate never reconstructs the shared postlude.
- Scene18114 contains original70-series presentation commands;1385E enters80/81 renderer/map restoration. Their entire nested command graph has NOT been exhaustively side-effect classified in this audit. Evidence is reuse of the existing original short path, not a claim every skipped native function is intrinsically side-effect-free.
- Original commit still handles lethal helper95604; HP subtraction95398..D0; command resource helper79918 at95400; raw+24 deductions95454..A0; result-conditioned helper7C7F8 and pilot-table+9 increment954E8..9556C; final unitflags20000000 at95588..CC. These are neither copied into the patch nor bypassed by the shared commit seam. Semantic names beyond HP are deliberately not invented.

## Actor/result and special-result boundary

- Original actor indices B26C/B26D map via unit tableAF98, stride16,+2 raw index, raw tableAFA4,stride30,HP+22. Result0 B380 belongs to damage against opposite actor1; result1 B378 against actor0. Candidate uses precisely that reversed target mapping, validates distinct actors/raw pointers, original fixed owners, actor/rawindex<74 and nonzero HP.
- Alternative recipients: original commit uses81140 and unitflags+4 bit4/redirect+6. Candidate excludes unit+8 !=FF and flags10000004, so it does not invent redirected HP targets.
- Native commandsFB/FC/FD bypass ordinary weapon processing. Primary must be<FB. FB/FC/FD counter requires empty complete8-byte record at prepare. FC andFD primary result modes20 and30 are independently located at93EE4..93F34 and removed only under exact corresponding command.
- Unclassified result flags fall back. Ordinary flags0/1 require zero damage;2/3/6/7 require damage<HP;10/11/14/15 require damage==HP. Both original damage fields+2/+4 must agree. Original calc caps atHP and sets lethal8 at9501C..950B0. Primary lethal suppresses counter HP presentation; original commit itself checks dead source HP at9529C..A4 before applying its counter.
- Recovery is not accidentally admitted: weapon+32 bit9 and target unpackflags+1A4 bit20 cause original result400 at95010. Candidate flags exclude400, matching original commit's healing branch95320..95394. Dynamic special defense mode10 and all unknown high flags likewise fall back. This does not claim every named skill is classified; original calculation/commit remain owners of all skills.

## HP native side effects

See `TRANSITIVE_HP.md`: only reachable non-output mutation from the FF-argument unpack path is the discovery-bit OR. Implementation owner added owner/table/already-set/same-ID guards; no gameplay flag lease or restoration is appropriate. Apparent B7938/pilot mutation callees are unreachable because FF branches straight to unpack epilogue.

## Limits

No game launch, full native calculation execution or user runtime test. Callback synthetic tests, native D0/F0 seam execution and static source bindings cover distinct claims. Full renderer/private script lifetime audit belongs to media reviewer. No claim of a universally safe generic skip or arbitrary actor/special-skill support.
