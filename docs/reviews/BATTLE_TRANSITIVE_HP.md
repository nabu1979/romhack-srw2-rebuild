# Independent SRW2 HP unpack transitive review

Original BOOT SHA256 `da592e34cdfb8e254f2cb5f89aef9063a194cbeab6395c29278ffa21dae84928` only. Read-only instruction analysis, not runtime verification.

## Reachability matters

FB0C `80066078` sets a2=255 at `800660CC`, calls unpack `800B5A10` at `800660EC`, delay slot a0=sp+16. Unpack saves a2 into s6 at `800B5A74`. Only other references to s6 in this function are its stack save/restore and `800B65B0` (`s0=s6&255`). The comparison at `800B65B8` branches to epilogue `800B6650` when that value is 255.

Therefore `800B7938` and `800B6830` are NOT reachable from this HP call, even though they are static callees of the general unpacker. The following initially suspicious writes are **not HP lease requirements**:

- `B7938` clears GP+414/3E0/3DC (8013B374/340/33C), may change AFAC-owned bytes, invokes pilot unpack, and may mutate AFA0-owned state.
- Pilot unpack can set another discovery bit and write raw pilot+4.

Do not broadly lease these gameplay structures. They are excluded by the original FF argument.

## Reachable helper closure

Before the FF test, direct calls are only B1978, 69110, B81F0, B8224, B8258, B8290, B82C4, B82FC and B667C.

- 69110 is read-only relative directory lookup.
- B81F0/B8224/B8258/B8290/B82C4/B82FC are leaf add-and-clamp helpers that write only offsets24/22/1A/1C/1E/20 of the supplied output pointer. All these call arguments are the unpack caller's stack output.
- B667C saves a0 in s1, selects only local scalar modifiers using its bounded 23-entry table, directly writes output+24 in one branch, and invokes the same six leaf helpers with a0=s1. No additional global state.
- Unpack direct stores are stack frame or s3-derived output (s3=caller a0); indexed stores at B5C2C, B64EC, B6518, B6580 likewise derive from s3, not raw records.
- The sole reachable non-output mutation is B1978's discovery bit OR. The implementation owner added read-only pointer/table/current-ID/already-set-bit admission and identity guards; this report does not substitute for tests of those guards.

Original battle calculation also calls B5A10 at 93D54 and 93D84 before ordinary-command exclusion. This explains why the discovery bit should already exist, but the explicit guard is still necessary if global owner/ID drifts.
