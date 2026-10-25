import unittest
from audit_hook_targets import target

class Targets(unittest.TestCase):
    def test_j(self):
        self.assertEqual(target(0x80010000,0x08016894),0x8005a250)
    def test_branch(self):
        self.assertEqual(target(0x80010000,0x1000ffff),0x80010000)
        self.assertEqual(target(0x80010000,0x10000002),0x8001000c)
    def test_indirect(self):
        self.assertIsNone(target(0x80010000,0x03e00008))
    def test_noncontrol(self):
        self.assertIsNone(target(0x80010000,0x00431021))

if __name__=='__main__':unittest.main()
