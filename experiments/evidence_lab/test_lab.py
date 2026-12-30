import unittest
import lab

class LabTests(unittest.TestCase):
    @classmethod
    def setUpClass(cls):
        cls.rows=lab.run()
    def test_pairing(self):
        self.assertEqual(len(self.rows),240)
        for j in range(0,240,3):
            batch=self.rows[j:j+3]
            self.assertEqual([r['policy'] for r in batch],lab.POLICIES)
            self.assertEqual(len({(r['seed'],r['scenario'],r['reference_hot_s']) for r in batch}),1)
    def test_reproducible(self):
        self.assertEqual(self.rows,lab.run())
    def test_blind_spot(self):
        for r in self.rows[-30:]:
            self.assertGreater(r['reference_hot_s'],0)
            self.assertIsNone(r['stop_s'])
            self.assertIsNone(r['latency_s'])
    def test_lost_signal(self):
        for r in self.rows[-60:-30]:
            self.assertEqual(r['latency_s'],lab.TIMEOUT)
    def test_stress(self):
        rows=lab.run(100,True)
        self.assertEqual(len(rows),2400)
        self.assertTrue(all(0<=r['hot_s']<=900 for r in rows))
        self.assertTrue(all(r['seed']>=2000 for r in rows))
    def test_passive_reference(self):
        for r in self.rows:
            if r['stop_s'] is None:
                self.assertEqual(r['hot_s'],r['reference_hot_s'])
