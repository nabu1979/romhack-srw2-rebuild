"""Synthetic guards and reversible streaming; no original game required."""
import hashlib,io,json,tempfile,unittest
from pathlib import Path
import plan_media as p
import writer_primitives as w
class MediaTests(unittest.TestCase):
 def test_stream_inverse(self):
  raw=bytes((i*19+7)%256 for i in range(3*p.RAW));before=raw[p.RAW:2*p.RAW];after=bytes([before[0]^1])+before[1:];pairs={1:(before,after)}
  with tempfile.TemporaryDirectory()as t:
   out=Path(t)/'out.bin';sha=p.sha(raw);newsha=w.write_track(io.BytesIO(raw),out,pairs,3,sha)
   report=w.verify_track(io.BytesIO(raw),out,pairs,3,sha,newsha,p.sha(raw[-p.RAW:]));self.assertEqual(report['inverse_restoration_sha256'],sha)
   with self.assertRaises(FileExistsError):w.write_track(io.BytesIO(raw),out,pairs,3,sha)
 def test_preimage(self):
  raw=bytes(p.RAW*2)
  with tempfile.TemporaryDirectory()as t:
   with self.assertRaises(ValueError):w.write_track(io.BytesIO(raw),Path(t)/'bad', {0:(b'X'*p.RAW,b'Y'*p.RAW)},2,p.sha(raw))
 def test_symlink(self):
  with tempfile.TemporaryDirectory()as t:
   d=Path(t);(d/'input').write_bytes(b'ok');(d/'link').symlink_to(d/'input')
   with self.assertRaises(ValueError):p.read_regular_bytes(d/'link')
   with self.assertRaises(ValueError):w.fresh_directory(d/'link'/'child')
 def test_fresh_directory(self):
  with tempfile.TemporaryDirectory()as t:
   d=Path(t)/'new';w.fresh_directory(d)
   with self.assertRaises(ValueError):w.fresh_directory(d)
 def test_review_pairs(self):
  a=bytes(p.RAW);b=b'x'+a[1:];row={'lba':1,'before_sha256':p.sha(a),'after_sha256':p.sha(b)};report={'track1_sectors':3,'changed_sectors':[row]}
  w.verify_sector_pairs(report,{1:(a,b)})
  with self.assertRaises(ValueError):w.verify_sector_pairs(report,{0:(a,b)})
  with self.assertRaises(ValueError):w.verify_sector_pairs({'track1_sectors':2,'changed_sectors':[row]},{1:(a,b)})
 def test_artifact_traversal(self):
  with self.assertRaises(ValueError):p.artifact(Path('.'),'../escape',p.sha(b''))
 def test_cue_geometry(self):
  self.assertIn(b'INDEX 01 00:02:00',p.CUE);self.assertEqual(p.DATA_SECTORS+150,232670);self.assertEqual(p.DATA_SECTORS+13650,p.VOLUME)
 def test_sector(self):
  for lba in (0,22,232370):
   raw=bytearray(p.RAW);raw[:12]=p.s.SYNC;raw[12:15]=p.s.address(lba);raw[15]=2;raw[16:24]=bytes((0,0,8,0))*2
   raw[24:2072]=bytes((i*7)%256 for i in range(2048));fixed=p.s.regenerated(raw);self.assertEqual(p.s.validate_sector(fixed,lba),raw[24:2072])
if __name__=='__main__':unittest.main()
