# SPDX-License-Identifier: MIT
"""Self-authored streaming writer primitives reused from EX; no implicit media operation.

A reviewed plan hash and BUILD hash are mandatory. Sector generation is shared
with the readonly planner. Failed output is left for inspection, never reused.
"""
import argparse, hashlib, json, os, re
from contextlib import ExitStack
from pathlib import Path
import plan_media as p
need=p.need

def stable_record(path):
    with p.regular(path) as f:
        before=p.fingerprint(f);digest=p.hashfile(f)
        need(before==p.fingerprint(f),'Artifact changed while hashing')
        return before,digest

def fresh_directory(path):
    path=Path(os.path.abspath(path))
    need(path.parent.resolve()==path.parent,'Unaliased output parent')
    need(not os.path.lexists(path),'Output must not already exist')
    path.mkdir(mode=0o700)
    need(path.resolve()==path,'Unaliased created output')
    return path

def exclusive(path):
    return os.fdopen(os.open(path,os.O_WRONLY|os.O_CREAT|os.O_EXCL|os.O_NOFOLLOW,0o600),'wb')

def normalized(obj):
    return json.loads(json.dumps(obj,sort_keys=True))

def verify_sector_pairs(report,pairs):
    rows=report['changed_sectors'];need(len(rows)==len({r['lba']for r in rows}),'Unique reviewed sectors')
    need(set(pairs)=={r['lba']for r in rows},'Exact reviewed sector set')
    for r in rows:
        before,after=pairs[r['lba']]
        need(len(before)==len(after)==p.RAW and before!=after,'Changed raw sector pair')
        need(p.sha(before)==r['before_sha256'] and p.sha(after)==r['after_sha256'],'Reviewed sector hashes')
    need(report['track1_sectors']-1 not in pairs,'Last data parity exception preserved')

def write_track(source,dest,pairs,sectors,expected_original):
    """Generic streaming primitive also tested against small synthetic fixtures."""
    source.seek(0);original=hashlib.sha256();candidate=hashlib.sha256();inverse=hashlib.sha256();seen=set()
    with exclusive(dest) as out:
        for lba in range(sectors):
            old=source.read(p.RAW);need(len(old)==p.RAW,'Original track length')
            original.update(old)
            if lba in pairs:
                before,new=pairs[lba];need(old==before,'Original changed-sector preimage');seen.add(lba)
            else:new=old
            out.write(new);candidate.update(new);inverse.update(pairs[lba][0] if lba in pairs else new)
        need(not source.read(1),'Original track has trailing bytes')
        out.flush();os.fsync(out.fileno())
    need(seen==set(pairs),'All changed sectors emitted')
    need(original.hexdigest()==inverse.hexdigest()==expected_original,'Original/inverse full SHA')
    return candidate.hexdigest()

def verify_track(source,dest,pairs,sectors,expected_original,expected_output,last_sha):
    source.seek(0);original=hashlib.sha256();actual=hashlib.sha256();inverse=hashlib.sha256();changed=[]
    with p.regular(dest) as output:
        for lba in range(sectors):
            old,new=source.read(p.RAW),output.read(p.RAW)
            need(len(old)==len(new)==p.RAW,'Verification sector length')
            original.update(old);actual.update(new)
            if old!=new:
                need(lba in pairs and (old,new)==pairs[lba],'Unexpected output sector change');changed.append(lba)
                inverse.update(pairs[lba][0])
            else:
                need(lba not in pairs,'Missing output sector change');inverse.update(new)
            if lba==sectors-1:need(p.sha(new)==last_sha,'Final data sector unchanged')
        need(not source.read(1) and not output.read(1),'Verification trailing bytes')
    need(changed==sorted(pairs),'Exact output change set')
    need(original.hexdigest()==inverse.hexdigest()==expected_original,'Reread inverse/original full SHA')
    need(actual.hexdigest()==expected_output,'Reread output full SHA')
    return {'changed_sector_count':len(changed),'inverse_restoration_sha256':inverse.hexdigest(),
            'output_sha256':actual.hexdigest(),'whole_output_reread':True}

def copy_verified(source,dest,expected):
    source.seek(0);h=hashlib.sha256()
    with exclusive(dest) as output:
        for block in iter(lambda:source.read(1048576),b''):output.write(block);h.update(block)
        output.flush();os.fsync(output.fileno())
    need(h.hexdigest()==expected,'Copied original SHA')
    with p.regular(dest) as output:need(p.hashfile(output)==expected,'Copied file reread SHA')
