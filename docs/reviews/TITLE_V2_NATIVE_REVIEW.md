# SRW2 English-title drawing-only native review

Scope: native feasibility only. Character cut-ins are out of scope. No changes to repository/candidate v1/media, no selected job list, and no claim that a particular asset is English.

Exact original BOOT SHA256: `da592e34cdfb8e254f2cb5f89aef9063a194cbeab6395c29278ffa21dae84928`.

## Independently bound original routines

- Command table8011C178: C3 →8005FBC4, C4 →8005FBDC. C3 sets flags0x2; C4 clears only0x2. Both return script pointer+1 and leave activebit0x1 intact.
- Task initializer8005EA78, called by creator8005BD14: EABC..EACC clears stale drawbit and derives it from descriptorbit0x20. Initial activebit derives from descriptorbit0x10. F0 adds0x10 at60E4C and0x40 at60EF8; neither itself enables drawing.
- Scheduler8005BECC: BF04..BF10 checks activebit0x1, not drawbit. Original interpreter callBF40 and secondary interpreterBF74 remain reachable for active hidden tasks. Motion updates remain scheduled.
- Renderer8005C070: C148..C154 requires `(flags & 3)==3`; active-but-hidden tasks bypass their draw packet path.

These addresses were read from SRW2 original tables/calls/instructions, not EX address deltas.

## Tests

`verify_native.py`:64 actual-native instruction-model cases cover C3/C4 flag isolation, full initializer (including stale slots and both renderer settings), scheduler admission and renderer rejection.

`test_scheduler_differential.py`: original scheduler and interpreter execute two self-authored fixture jobs over3frames. Replacing only target C3 with C4 changes only its drawbit. The retained companion stays visible. Script PCs, delays, task motion fields, signal set/wait/clear and FA03/FA04 shared palette coefficient writes are equal. Every nonstack write outside the target flagword matches. No original script/asset bytes are embedded in the test.

This is more than a scheduler predicate test, but is NOT whole-game execution or selected English-job simulation. Native pixel-palette copy was not executed; the general claim is that preserving the script/scheduler path retains its operations, not that this fixture exhaustively reproduces every palette routine.

## Required English-only recipe conditions

1. Actual rendered asset/job attribution must prove English-only ownership. Keep Japanese text, stage number and character jobs unchanged.
2. Preserve all33 original jobs and all branches, waits, signals, palette operations, durations and cleanup. Do not replace a root branch or fake a completion signal.
3. Prove chosen task descriptors initially have drawbit source0x20 clear. Otherwise a frame may render before the later C4.
4. Check each bounded job path for later C3 or initializer/flag-changing commands that can reenable drawing; suppressing one unshared site is insufficient if another path reenables it.
5. Ensure altered draw sites are not shared with a retained Japanese/number/character job. Confirm exact byte preimages and only intended changed offsets.

Subject to those conditions, no native synchronization or companion-task blocker was found. Runtime visual confirmation remains outstanding. Results in `NATIVE_RESULT.json` and `SCHEDULER_RESULT.json` are scoped model evidence only.
