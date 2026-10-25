"""Find direct MIPS control transfers into authored patch words.

The immutable original BOOT is private input. Full loaded bytes contain both
code and data, so results are review candidates, not proof every word executes.
Never clear a candidate solely because a synthetic entry-path test passed.
"""
import argparse,hashlib,json,struct
from pathlib import Path
SHA='da592e34cdfb8e254f2cb5f89aef9063a194cbeab6395c29278ffa21dae84928'

def target(pc,w):
    op=w>>26
    if op in (2,3):return ((pc+4)&0xf0000000)|((w&0x3ffffff)<<2)
    if op in (4,5,6,7) or (op==1 and ((w>>16)&31) in (0,1,16,17)):
        imm=w&65535
        if imm&32768:imm-=65536
        return (pc+4+4*imm)&0xffffffff
    return None

def audit(blob,patches):
    if hashlib.sha256(blob).hexdigest()!=SHA:raise ValueError('Exact original SRW2 required')
    base,size=struct.unpack_from('<II',blob,0x18)
    if len(blob)!=2048+size:raise ValueError('Complete load image required')
    pcs={int(p[0]) for p in patches}
    if len(pcs)!=len(patches):raise ValueError('Duplicate patch address')
    rows=[]
    for off in range(2048,len(blob),4):
        pc=base+off-2048;w=struct.unpack_from('<I',blob,off)[0];dest=target(pc,w)
        if dest in pcs:rows.append({'source':hex(pc),'target':hex(dest),'opcode':w>>26})
    return {'schema':'srw2-hook-direct-target-review-v1','boot_sha256':SHA,
            'candidates':rows,'indirect_targets_not_covered':True,
            'data_may_be_decoded_as_code':True,'automatically_approved':False}

if __name__=='__main__':
    p=argparse.ArgumentParser(description=__doc__);p.add_argument('boot',type=Path);p.add_argument('build',type=Path)
    args=p.parse_args();print(json.dumps(audit(args.boot.read_bytes(),json.loads(args.build.read_text())['patches']),indent=2))
