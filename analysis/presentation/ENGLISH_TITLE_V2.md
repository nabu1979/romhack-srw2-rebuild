# SRW2 English title only: two-byte v2 recipe

`english_title_plan.py` is a pure exact-original recipe, not a media writer.
It changes MAP_EFF offsets **1B6C and 1CAC**, C3→C4. Preliminary hand-counted
1B6B/1CAB locations were corrected by byte/preimage and command-boundary tests;
those preliminary locations must never be patched.

All33 original title jobs remain scheduled. The20 English draws (four groups,
each one main plus four trails) are disabled; Japanese and other13 jobs remain
unchanged. No character-cut-in or MAP-weapon change is proposed. User explicitly
confirmed English remained during candidate v1 trial and requested its removal;
user also reported prologue fast-forward and battle skip working.

## Native attribution, not an EX address transplant

Main85/sub1B binds801218A4→80089A38. It reads stage-state+12 and table80121328,
then for nonzero title index computes1+floor((index-1)/20). The title prelude's
relative branch table starts179C. Selector1 reads179E+0E→17AC, whose81/0D loads
archive17 asset164; selector2 reaches17B9, loading165. Table prefix indices
0..26 maps identically. Archive17 filename pointer8011C398 is EFFECT.BIN, not
Z_SMAP.BIN. Loader81/0D native800A4A54 handles archive17 and index operand+2.

Private bounded asset decode follows the actual two-byte header plus compressed
payload at+2 (native table80121BDC starts02). Assets164/165 have big-endian16
sprite count at+2,16-byte records at+4, big-endian pixel offset and width/height,
packed4bpp data. The privately rendered glyph atlas proves164sprite22 is
`Scenario:`,23 is Japanese,24 is `Z-GUNDAM TO THE RESCUE!`; later pairs likewise
alternate Japanese/English.165 continues this layout. Earlier exploratory
classification of164as 'SRW3-derived' was mistaken and is explicitly withdrawn;
the native selector and actual glyph atlas are the evidence, not remembered
chapter-name associations. Unrelated asset166+ classifications are not used.

Task FB handler80064C6C dispatches through8011CCBC. FB08→80065A44 sets sprite
base from8013B034. C1→8005FB94 increments sprite index. F8→80061350 is a bounded
repeat counter. Therefore1B50's FB08,C1,F8(22) selects relative sprite22.
FB11→800667B0 dispatch table8001039C has:

|selector|native body|relative sprite|
|---|---|---|
|3|80066898|24+2*((titleIndex-1)%20), English title|
|4|80066900|12+chapter tens, English digit (zero tens suppressed natively)|
|5|80066968|12+chapter units, English digit|
|default0|800669C0|23+2*((titleIndex-1)%20), Japanese title, retained|

English root spawn groups:

|main child|trail child|role|spawn offsets|
|---|---|---|---|
|1B50|1C7A|Scenario label|1840,1850,185F,1870,187F|
|1B7B|1CBB|English tens|189C,18AC,18BB,18CC,18DB|
|1B8C|1CCC|English units|18EE,18FE,190D,191E,192D|
|1B96|1CD6|English title|1940,1950,195F,1970,197F|

Every spawn descriptor is C011, active but initially draw-disabled; F0's native
augmentation does not set descriptor20. The two English command regions
[1B50,1BA3),[1C7A,1CE3) decode to76 complete command boundaries. All F7/F8/F9
relative destinations stay in those regions. They contain exactly two C3s,
no task initializer/reinitializer, no nested spawn or alternate draw-enable.
FA/BA only changes higher rendering-mode flags, not bit2. Consequently replacing
these C3s cannot later be undone by another draw enable in these jobs.

C3/C4 native table8011C178 binds8005FBC4/8005FBDC: same advancement, only drawbit2
set/clear. Scheduler8005BECC uses activebit1; renderer8005C070 requires flags&3==3.
Original timers, sprite choices, movement, waits, signals, trails' signal6,
palette operations and cleanup continue. Japanese default FB11 path and all
root/late cleanup bytes are unchanged. No gameplay data or code allocation.

## API / verification

`plan(original_boot, original_eff)` returns `(patch_tuples, report)`, where each
patch is `(offset, before_bytes, after_bytes)`. `transformed_copy` returns
`(eff_copy, report)`. Full original SHA gates plus native words and exact command
preimages are mandatory. To compose with v1, authenticate original inputs first,
then apply these two guarded deltas to the independently generated v1 copy.
Do not feed a modified input to an original-only validator.

Run `python3 test_english_title_plan.py BOOT.bin MAP_EFF.bin`. Current result:
76command boundaries,20English jobs,33retained jobs, exact2-byte delta, four
negative identities and exact2-byte v1-composition delta PASS. Test imports the existing v1 plan from this same presentation directory.
Independent native draw/scheduler review lives in english-title-review and
must remain a separate validation source. Full game rendering/runtime has not
been tested for this v2 recipe. Private decoded assets/images must not enter Git.
Title exit no-blackout is owned by a separate recipe/reviewer, not included here.
