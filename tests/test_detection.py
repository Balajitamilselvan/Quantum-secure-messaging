import unittest
from detection.decision_engine import AdaptiveDecisionEngine, SecurityStatus

class TestAdaptiveDecision(unittest.TestCase):
    def test_adaptive_threshold(self):
        engine = AdaptiveDecisionEngine(alpha=1.5, beta=1.0)
        
        # 1. Baseline: Low QBER (Normal)
        r1 = engine.evaluate(0.01)
        self.assertEqual(r1.status, SecurityStatus.SAFE)
        
        r2 = engine.evaluate(0.015)
        self.assertEqual(r2.status, SecurityStatus.SAFE)
        
        # History is now ~0.0125
        # Threshold ~= 1.5 * 0.0125 + 1.0 * 0.01 = 0.018 + 0.01 = 0.028 (approx)
        
        # 2. Attack: Sudden spike
        r3 = engine.evaluate(0.06) # 6% is usually "SAFE" in static 11% world, but here it's a spike
        # 0.06 > 0.028 => Should be SUSPICIOUS or ATTACK
        # And > 0.05 min floor
        self.assertTrue(r3.status in [SecurityStatus.SUSPICIOUS, SecurityStatus.UNDER_ATTACK], 
                        f"Status was {r3.status}, expected alert")

    def test_theoretical_limit(self):
        engine = AdaptiveDecisionEngine()
        r = engine.evaluate(0.12) # 12% > 11%
        self.assertEqual(r.status, SecurityStatus.UNDER_ATTACK)

if __name__ == '__main__':
    unittest.main()
