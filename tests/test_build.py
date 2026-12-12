import json
import math
import unittest
from datetime import date, timedelta
from unittest.mock import patch
from urllib.parse import parse_qs, urlparse
import build


def sample(i, value):
    return build.point(date(2015, 1, 4) + timedelta(days=i), value)


class Calculations(unittest.TestCase):
    def test_api_units(self):
        def fake(url):
            params = parse_qs(urlparse(url).query)
            if params["series_id"] == ["CP"]:
                start=date.fromisoformat(params["observation_start"][0])
                self.assertGreater((build.TODAY - start).days, 8*365)
            yoy = params['series_id'][0] in ('PCEPILFE', 'CP')
            self.assertEqual(params['units'], ['pc1' if yoy else 'lin'])
            return json.dumps({'observations': [sample(i, '1000000') for i in range(31)]
                               + [sample(33, '.'), sample(32, 'NaN'), {'date': 'bad', 'value': '1'}]})
        with patch.object(build, 'fetch', fake):
            for name in build.FRED:
                rows = build.fred(name, 'test')
                self.assertEqual(len(rows), 31)
                self.assertEqual(rows[0]['value'], {'fedassets': 1, 'tga': 1000}.get(name, 1000000))

    def test_bad_api(self):
        for response in ['<html>', '{"observations":[]}', '{}']:
            with patch.object(build, 'fetch', return_value=response):
                with self.assertRaises((KeyError, ValueError)):
                    build.fred('real', 'test')

    def test_backward_only(self):
        tga = [sample(2, 600), sample(4, 800)]
        repo = [sample(3, 100)]
        result = build.liquidity([sample(i, 7) for i in (1, 3, 4, 15)], tga, repo)
        self.assertEqual(result, [sample(3, 6.3), sample(4, 6.1)])

    def test_rate_vol(self):
        rows = [sample(i, 4 + .01 * (i % 2)) for i in range(21)]
        self.assertAlmostEqual(build.rate_vol(rows)[0]['value'], math.sqrt(20 / 19 * 252))
        self.assertEqual(build.rate_vol(rows[:20] + [sample(40, 4)]), [])

    def test_bitcoin(self):
        rows = [dict(time=sample(i, 0)['date'], PriceUSD=2000-i, CapMVRVCur=2, CapMrktCurUSD=i+1)
                for i in range(1401)]
        out = build.bitcoin(rows)
        self.assertAlmostEqual(out['drawdown'][100]['value'], -5)
        self.assertEqual(out['realized'][0]['value'], 1000)
        self.assertEqual(out['ma200'][0], sample(1393, (2000+607)/2))
        self.assertAlmostEqual(out['mvrv'][0]['value'], 182.5 / math.sqrt((365**2-1)/12))
        self.assertEqual(build.bitcoin(rows[:700])['mvrv'], out['mvrv'][:336])
        rows.pop(7)
        self.assertFalse(build.bitcoin(rows)['ma200'])
        self.assertFalse(build.bitcoin([{'time': '2020-01-01', 'PriceUSD': 'nan'}])['btc'])
