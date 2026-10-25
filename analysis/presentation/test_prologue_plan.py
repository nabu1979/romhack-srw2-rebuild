"""Private-original integration checks; emits no game-derived files."""
import pathlib,sys
import prologue_plan as p
boot=pathlib.Path(sys.argv[1]).read_bytes();sce=pathlib.Path(sys.argv[2]).read_bytes()
out,r=p.transformed_copy(boot,sce)
assert len(out)==len(sce) and len(r['patches'])==8
assert out[:p.START]==sce[:p.START] and out[p.END:]==sce[p.END:]
# Refuse all partial/unknown inputs; never double-patch.
for a,b in [(boot[:-4],sce),(boot,sce[:-1]),(boot,out),(bytes(len(boot)),sce)]:
 try:p.transformed_copy(a,b)
 except ValueError:pass
 else:raise AssertionError('bad input accepted')
for x in r['patches']:
 assert out[x['landing']]==3
 assert out[x['landing']:x['landing']+3]==sce[x['landing']:x['landing']+3]
print('PASS: 8 exact redirect bytes, preserved returns/cleanup and 4 negative identity cases')
print('candidate scenario SHA256',p.sha(out))
