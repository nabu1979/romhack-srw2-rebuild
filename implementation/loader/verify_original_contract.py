"""Read-only SRW2 loader contract checks against private original BOOT.

No wrapper/media is written and no gameplay patch is authorized by this test.
"""
import argparse
import hashlib
import json
import struct
from pathlib import Path
import resident_loader as loader

EXPECTED = 'da592e34cdfb8e254f2cb5f89aef9063a194cbeab6395c29278ffa21dae84928'

def verify(blob):
    if hashlib.sha256(blob).hexdigest() != EXPECTED:
        raise ValueError('Exact original SRW2 required')
    entry = 0x80053bc8
    before = struct.unpack_from('<I', blob, 2048 + entry - 0x80010000)[0]
    aux = bytes(65536)
    # Identical preimage/new value exercises the contract without a game change.
    args = (EXPECTED, aux, [(entry, before, before)], 0x80200000, 0x80210000)
    contract = loader.make_contract(blob, *args)
    rejected = []
    for name, bad in [('truncated', blob[:-1]), ('wrong_header', b'X'+blob[1:]),
                      ('changed_body', blob[:4096]+bytes([blob[4096]^1])+blob[4097:])]:
        try:
            loader.make_contract(bad, *args)
        except ValueError:
            rejected.append(name)
        else:
            raise AssertionError('Malformed input accepted: '+name)
    try:
        loader.make_contract(blob, EXPECTED, aux, [(entry, before ^ 1, before)], 0x80200000, 0x80210000)
    except ValueError:
        rejected.append('wrong_preimage')
    else:
        raise AssertionError('Wrong patch preimage accepted')
    return {'schema':'srw2-loader-contract-v1', 'original_sha256':EXPECTED,
            'entry':hex(contract['entry']), 'load':hex(contract['load']),
            'load_size':contract['size'], 'rejected':rejected,
            'runtime_verified':False, 'media_written':False}

if __name__ == '__main__':
    parser=argparse.ArgumentParser(description=__doc__)
    parser.add_argument('boot', type=Path)
    args=parser.parse_args()
    print(json.dumps(verify(args.boot.read_bytes()), indent=2))
