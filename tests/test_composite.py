import unittest
from datetime import timedelta

from positioning import VIX, calculate, composite, composite_history
from tests.test_positioning import START, TODAY, report


class Composite(unittest.TestCase):
    def test_formula_components_and_extremes(self):
        for a,b,v,expected in [(100,0,0,100), (0,100,100,-100), (50,50,50,0),
                               (75,25,100,20), (25,75,0,-20), (100,0,100,60),
                               (0,100,0,-60), (50,50,0,20), (60,30,75,14)]:
            with self.subTest(a=a, b=b, v=v):
                row = composite(a,b,v)
                self.assertEqual(row['value'], expected)
                self.assertEqual(row['value'], sum(row['parts']))
                self.assertEqual(row['parts'], [.8*(a-50), .8*(50-b), .2*(100-2*v)])
        for bad in (None, True, -1, 101, float('nan')):
            with self.assertRaises(ValueError):
                composite(70, 40, bad)

    def test_common_history_ties_gaps_and_future(self):
        days = [START + timedelta(weeks=i) for i in range(253)]
        a = dict.fromkeys(days, 3)
        b = dict.fromkeys(days, 0)
        v = dict.fromkeys(days, -2)
        del v[days[0]]
        a[days[0]] = 10  # Must not influence the rank on the shared window.
        b[days[251]] = 1
        v[days[251]] = -3
        first, second = composite_history(a, b, v)
        self.assertEqual(first, dict(date=days[251].isoformat(), **composite(50,100,0)))
        self.assertEqual(second['value'], sum(second['parts']))
        del v[days[252]]
        self.assertEqual(composite_history(a,b,v), [first])
        del a[days[15]]
        self.assertFalse(composite_history(a,b,v))

    def test_vix_contract_and_missing_week(self):
        rows = [report(i) for i in range(254)] + [report(i,VIX) for i in range(254)]
        rows[-1]['lev_money_positions_long'] = '300'
        rows[-2]['open_interest_all'] = '0'
        result = calculate(rows,TODAY)
        self.assertEqual(len(result['cotGap']),4)
        self.assertEqual(len(result['positioning']),3)
        self.assertEqual(result['cotGap'][-1]['funds'],50)
        self.assertEqual(result['positioning'][-1]['vix'],100)
        self.assertEqual(result['positioning'][-1]['value'],60)
        self.assertNotIn('positioning',calculate(rows[:254],TODAY))
