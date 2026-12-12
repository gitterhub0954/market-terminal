import unittest
from datetime import date, timedelta
from statistics import stdev
from math import sqrt

from build import aligned, point, rate_basket
from positioning import SP, VIX, INDICES, SECTORS, calculate, rank, rank_history

START = date(2018, 1, 2)
TODAY = date(2026, 1, 1)


def report(i, code=SP):
    return dict(cftc_contract_market_code=code,
                report_date_as_yyyy_mm_dd=(START + timedelta(weeks=i)).isoformat()+'T00:00:00.000',
                open_interest_all='1000', asset_mgr_positions_long=str(200+i),
                asset_mgr_positions_short='100', nonrept_positions_long_all='300',
                nonrept_positions_short_all=str(100+i), lev_money_positions_long='220',
                lev_money_positions_short='240')


class Positioning(unittest.TestCase):
    def test_paired_ranks_no_future_or_ties_bias(self):
        self.assertEqual(rank(1, [0, 1, 1, 2]), 50)
        rows = [report(i) for i in range(251)]
        self.assertNotIn('cotGap', calculate(rows[:-1], TODAY))
        result = calculate(rows[::-1], TODAY)
        self.assertEqual(result['cotGap'][0]['value'], 100)
        self.assertEqual(result['cotManagers'][0]['value'], 10)
        self.assertEqual(result['cotSmall'][0]['value'], 20)
        self.assertEqual(calculate(rows+[report(251)], TODAY)['cotGap'][0], result['cotGap'][0])
        del rows[5]['nonrept_positions_long_all']
        self.assertNotIn('cotGap', calculate(rows, TODAY))

    def test_secondary_funds_do_not_change_pair(self):
        rows = [report(i) for i in range(251)]
        last, = calculate(rows, TODAY)['cotGap']
        self.assertEqual((last['managers'], last['small'], last['funds']), (100, 0, 50))
        for index in (0, -1):
            partial = rows.copy()
            partial[index] = dict(rows[index], lev_money_positions_long='')
            self.assertEqual(calculate(partial, TODAY)['cotGap'], [dict(last, funds=None)])

    def test_calendar_window_excludes_old_and_current(self):
        end = date(2024, 2, 29)
        previous = {end - timedelta(weeks=n): 1 for n in range(1,251)}
        recent = {**previous, end: 2, date(2019, 2, 27): 3}
        row = rank_history(recent, {d:1 for d in recent}, {})[-1]
        self.assertEqual((row['managers'],row['small'],row['value']), (100,50,50))

    def test_missing_and_invalid(self):
        rows = [report(0, VIX), dict(report(1), open_interest_all='0'),
                dict(report(2), asset_mgr_positions_long='1001'), report(600)]
        result = calculate(rows, TODAY)
        self.assertEqual(result['vixFunds'][0]['value'], -2)
        self.assertNotIn('cotManagers', result)
        for invalid in [[], {}, [report(1),report(1)]]:
            with self.assertRaises(ValueError):
                calculate(invalid, TODAY)

    def test_complete_universe(self):
        rows = [report(i, code) for code in INDICES for i in range(53)]
        data = calculate(rows, TODAY)
        for key, expected in [('posExtremes',4),('posAbove10',100),('posAbove40',100),('posNet',4)]:
            self.assertEqual(data[key][-1]['value'], expected)
        del rows[38]
        data = calculate(rows, TODAY)
        self.assertNotIn('posExtremes', data)
        self.assertNotIn('posAbove40', data)
        self.assertEqual(data['posAbove10'][-1]['value'], 100)

    def test_rotation_requires_contiguous_weeks(self):
        rows = [report(i, SECTORS['energy']) for i in range(5)]
        self.assertAlmostEqual(calculate(rows, TODAY)['energy'][0]['value'], .4)
        del rows[1]
        self.assertNotIn('energy', calculate(rows, TODAY))

    def test_credit_and_rates(self):
        a = [point(START, 5),point(START+timedelta(days=1), 8)]
        self.assertEqual(aligned([a, [point(START, 4.75)]],lambda x,y:(x-y)*100),[point(START,25)])
        rates = [[point(START+timedelta(days=i), 4+.01*k*(i%2)) for i in range(21)]
                 for k in (1,2,3,4)]
        self.assertAlmostEqual(rate_basket(rates)[0]['value'], 2.5*stdev([1,-1]*10)*sqrt(252))
        rates[0].pop(7)
        self.assertFalse(rate_basket(rates))
