"""SRW2 original-input authentication and index component binding verification."""
import hashlib,json,struct
from pathlib import Path
import native_cache as n
BOOT_SHA='da592e34cdfb8e254f2cb5f89aef9063a194cbeab6395c29278ffa21dae84928'
def verify(boot,header):
 if hashlib.sha256(boot).hexdigest()!=BOOT_SHA:raise ValueError('Exact SRW2 BOOT required')
 if hashlib.sha256(header).hexdigest()!='f9760fd7f08570039812e0b5c528e98964f17148f14c7c0d62893f2f169dc879':raise ValueError('Original EFFECT header required')
 if struct.unpack_from('<6I',header,179*8)!=sum(n.PAIRS,()):raise ValueError('Exact index pairs')
 x=n.emit()
 for pc,old,new in x['patches']:
  if struct.unpack_from('<I',boot,pc-0x80010000+2048)[0]!=old:raise ValueError('Hook preimage')
 if struct.unpack_from('<I',boot,0x614+2048)[0]!=0x80010618:raise ValueError('Root script table')
 # Script topology authentication: first three read/consume pairs, scope boundaries.
 for pc,expected in [(n.START,0x80),(n.END,0x81)]:
  if boot[pc-0x80010000+2048]!=expected:raise ValueError('Scope boundary')
 for i,pc in enumerate([0x80010bfa,0x80010c06,0x80010c12]):
  off=pc-0x80010000+2048
  if boot[off:off+12]!=bytes([0x81,0x0d,i,179+i,0x7a,1,0x81,0x0d,128+i,179+i,0x7b,5+i]):raise ValueError('Exact read consume shape')
 return {'schema':'srw2-index-bindings-v1','boot_sha256':BOOT_SHA,'code_bytes':len(x['code']),'patches':x['patches'],'scope':[n.START,n.END],'root_clear_required':[n.STATE,n.STATE+8],'root_generation_preserved':n.STATE+4,'runtime_verified':False}
if __name__=='__main__':
 root=Path(__import__('os').environ.get('SRW2_WORK_ROOT',str(Path(__file__).resolve().parents[2])));identity=json.loads((root/'private/identity/IDENTITY.json').read_text());e=identity['entries']['EFFECT.BIN']
 if(e['lba'],e['size'])!=(213043,3008393):raise ValueError('Original EFFECT file identity')
 with(root/'private/extracted/original.bin').open('rb')as f:f.seek(e['lba']*2352+24);header=f.read(2048)
 print(json.dumps(verify((root/'private/identity/BOOT.bin').read_bytes(),header),indent=2))
