import json
import unittest
from pathlib import Path

from scoring import score


class DiagnosticTests(unittest.TestCase):
    @classmethod
    def setUpClass(cls):
        cases = json.loads(Path(__file__).with_name("cases.json").read_text())
        cls.cases = {case["id"]: case for case in cases}

    def result(self, item, values, decision, confidence=80, goal_index=0, source_index=0):
        case = self.cases[item]
        return score(
            case,
            case["criteria"][goal_index],
            case["sources"][source_index],
            {"values": values, "decision": decision, "confidence": confidence},
        )

    def test_correct_decision_can_hide_a_wrong_denominator(self):
        checked = self.result("B", [6.4], "通过")
        guessed = self.result("B", [5.67], "通过", source_index=1)
        self.assertTrue(checked["verified"])
        self.assertTrue(guessed["decision"])
        self.assertFalse(guessed["source"])
        self.assertFalse(guessed["verified"])

    def test_good_calculation_can_be_followed_by_the_wrong_decision(self):
        result = self.result("A", [-2.5], "通过", goal_index=1)
        self.assertFalse(result["criterion"])
        self.assertTrue(result["numeric"])
        self.assertFalse(result["verified"])

    def test_missing_denominator_is_different_from_zero(self):
        self.assertTrue(self.result("D", [None], "信息不足")["verified"])
        self.assertFalse(self.result("D", [0], "信息不足")["verified"])

    def test_confidence_does_not_buy_credit(self):
        low = self.result("C", [4], "不通过", 55)
        high = self.result("C", [4], "不通过", 95)
        self.assertEqual(low["verified"], high["verified"])
        self.assertGreater(high["brier"], low["brier"])

    def test_joint_rule_and_rounding(self):
        self.assertTrue(self.result("E", [41, 330], "不通过")["verified"])
        self.assertFalse(self.result("E", [41], "不通过")["verified"])
        self.assertTrue(self.result("F", [6.7], "通过")["verified"])
        self.assertFalse(self.result("F", [7], "通过")["verified"])


if __name__ == "__main__":
    unittest.main()
