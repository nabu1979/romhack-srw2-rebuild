"""Exact original gates, actual native branch/color/fade execution; no game run."""
import importlib.util, struct, json, sys
from pathlib import Path
from collections import defaultdict
import title_exit_plan as p
R = Path(__file__).resolve().parents[2]
b = Path(sys.argv[1]).read_bytes()
e = Path(sys.argv[2]).read_bytes()
s = importlib.util.spec_from_file_location('model', R / 'implementation/loader/mips_model.py')
m = importlib.util.module_from_spec(s)
s.loader.exec_module(m)

class CPU(m.Machine):

    def step(self):
        w = self.code[self.pc]
        fn = w & 63
        if w >> 26 == 0 and fn in (24, 18):
            if fn == 24:
                self.lo = m.signed(self.r[w >> 21 & 31]) * m.signed(self.r[w >> 16 & 31]) & 4294967295
            else:
                self.r[w >> 11 & 31] = self.lo
            self.pc, self.next_pc = (self.next_pc, self.next_pc + 4)
            return
        super().step()

def code(lo, hi):
    return {a: struct.unpack_from('<I', b, a - 2147547136)[0] for a in range(lo, hi, 4)}

def require(condition, message='Native/model invariant failed'):
    if not condition:
        raise AssertionError(message)
END = 2415919088
c = CPU(code(2147873672, 2147874148) | code(2148372712, 2148373652) | code(2147915444, 2147915500), 0, [0] * 32)
c.memory = defaultdict(int)

def run(pc):
    c.pc = pc
    c.next_pc = pc + 4
    c.r[29] = 2149576704
    c.r[31] = END
    c.pending_load = None
    for _ in range(500000):
        if c.pc == END:
            break
        c.step()
    else:
        raise AssertionError('budget')
    require(not c.load_hazards)
    return c.r[2]
for colour in (0, 1, 31, 992, 31744, 32767):
    for amount in (0, 256):
        c.r[4] = colour
        c.r[5] = amount
        require(run(2147874016) == (colour if amount == 0 else 0))
for command in (2147552399, 2149324846):
    c.put(2148774376, command + 1)
    c.put(command + 1, 2, 2)
    before = len(c.writes)
    require(run(2147915444) == 61440 and c.get(2148774376) == command + 3)
    require(all((a == 2148774376 for a, _, _ in c.writes[before:])))
for i in range(4096):
    c.put(2149171200 + 2 * i, 65535, 2)

def fade(kind, step):
    c.put(2148774416, 0)
    c.put(2148774376, 2149449728)
    c.put(2149449728, kind, 1)
    c.put(2149449729, step, 1)
    calls = 0
    states = []
    while True:
        v = run(2148372712 if kind == 70 else 2148373212)
        calls += 1
        states.append({'flags': c.get(2148878960) & 65535, 'amount': c.get(2148878962, 2), 'shadow': c.get(2149179394, 2)})
        if v == 24578:
            break
        require(v == 0 and calls < 100)
    return (calls, states)
rows = []
for step in (16, 64):
    c.put(2148878960, 1)
    c.put(2148878962, 0, 2)
    down, trace = fade(71, step)
    require(c.get(2148878960) & 1 == 0 and c.get(2148878962, 2) == 256)
    up, trace2 = fade(70, step)
    require(c.get(2148878960) & 1 and c.get(2148878962, 2) == 0)
    before = [c.get(2149179392 + 2 * i, 2) for i in range(4096)]
    n, _ = fade(70, step)
    require(n == 1 and before == [c.get(2149179392 + 2 * i, 2) for i in range(4096)])
    rows.append({'step': step, 'original_darken_calls': down, 'original_brighten_calls': up, 'later_brighten_when_pair_omitted_calls': n})
x, y, report = p.transformed_copy(b, e)
require(x[2147552381 - 2147547136:2147552384 - 2147547136] == b[2147552381 - 2147547136:2147552384 - 2147547136])
require(x[2147552449 - 2147547136:2147552452 - 2147547136] == b[2147552449 - 2147547136:2147552452 - 2147547136])
require(y[6194:] == e[6194:])
for badb, bade in [(b[:-1], e), (b, e[:-1]), (x, e), (b, y)]:
    try:
        p.plan(badb, bade)
    except ValueError:
        pass
    else:
        raise AssertionError('wrong original accepted')
print(json.dumps({'pass': True, 'native_colour_cases': 12, 'native_branch_cases': 2, 'native_fade_sequences': rows, 'negative_original_cases': 4, 'scope': report, 'runtime_verified': False}, indent=2))
