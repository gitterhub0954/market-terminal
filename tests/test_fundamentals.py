import io
import unittest
from datetime import date, datetime
from unittest.mock import patch
import openpyxl

from fundamentals import (premium, releases, survey, peg, snapshot, vintages,
                          sector_ranks, profitability, BASKETS)


def person(year, quarter, who, this, following):
    return dict(YEAR=year, QUARTER=quarter, ID=who, CPROFA=this, CPROFB=following,
                **{f'CPROF{n}': this+n for n in range(1,7)})


class Fundamentals(unittest.TestCase):
    def test_survey_roll_same_target_and_release_lag(self):
        dates = releases('2024 Q1 2/1/24 2/12/24\n Q4 11/1/24* 11/12/24**\n2025 Q1 2/1/25 2/15/25')
        rows = [p for i in range(6) for p in (person(2024,1,i,60,80),
                person(2024,4,i,70,100),person(2025,1,i,110 if i<4 else 90,121))]
        rows.append(person(2025,1,7,500,700))
        self.assertEqual(len(survey(rows,dates,date(2025,2,14))),2)
        latest = survey(rows,dates,date(2025,2,15))[-1]
        self.assertEqual(latest['published'],'2025-02-15')
        self.assertAlmostEqual(latest['change3'],10)
        self.assertAlmostEqual(latest['change12'],37.5)
        self.assertAlmostEqual(latest['growth'],10)
        self.assertEqual((latest['up'],latest['down'],latest['count']),(4,2,6))
        self.assertAlmostEqual(latest['breadth'],100/3)
        self.assertNotIn('change3',survey(rows,dict(list(dates.items())[::2]),date(2025,3,1))[-1])
        self.assertFalse(survey(rows,{},date.today()))

    def test_revisions_and_validity(self):
        rows = [dict(date="2024-01-01",realtime_start=a,realtime_end=b,value=v) for a,b,v in [
            ('2024-05-01','2024-06-01',4),('2024-06-02','2024-12-01',5),
            ('2024-12-02','2024-12-30',6),('2023-12-02','2024-01-01',3)]]
        self.assertEqual([r['value'] for r in vintages(rows[::-1],date(2024,7,1))],[4,5])

    def test_peg_and_sector_history_no_current_observation(self):
        for growth in [None,-1,0,.001,101,float('inf')]:
            self.assertIsNone(peg(12,growth))
        self.assertIsNone(peg(-1,10))
        self.assertEqual(peg(12,6),2)
        groups={'X':dict(trailing=25,growth=10)}
        sector_ranks(groups,[{'X':dict(trailing=x)} for x in (10,15,20,25,30,40)])
        self.assertAlmostEqual(groups['X']['percentile'],100*3.5/6)
        self.assertEqual(groups['X']['peg'],2.5)

    def test_real_excel_epoch_and_percent(self):
        book=openpyxl.Workbook()
        book.epoch=openpyxl.utils.datetime.CALENDAR_MAC_1904
        sheet=book.active
        sheet.title='Historical ERP'
        sheet.append(['Start of month','ERP (T12m)'])
        for i in range(61):
            sheet.append([datetime(2019+i//12,1+i%12,1),.04])
        stream=io.BytesIO()
        book.save(stream)
        result=premium(stream.getvalue(),date(2023,12,31))
        self.assertEqual(len(result),60)
        self.assertEqual(result[-1],dict(date='2023-12-01',erp=4))

    def test_margin_and_growth_percent_points(self):
        margins={'Total Market':{'net margin':.1}}
        history={'Total Market':{'cagr in net income':.08,'cagr in revenues':.05,
                                 'expected growth in eps':.12}}
        result=profitability(margins,history,{k:{} for k in BASKETS})
        self.assertEqual((result['difference'],result['epsGrowth'],result['margin']),(3,12,10))

    def test_optional_outages(self):
        def offline(url):
            raise OSError('offline')
        with patch('builtins.print'):
            result=snapshot(date.today(),offline)
        self.assertEqual(set(result['errors']),{'ERP','SPF','PE'})
        self.assertFalse(result['erp'])
        self.assertFalse(result['survey'])

    def test_partial_panel_does_not_invent_revisions(self):
        dates = releases('2025 Q1 2/1/25 2/15/25\n Q2 5/1/25 5/15/25')
        rows = [person(2025,1,i,100,102) for i in range(10)]
        rows += [person(2025,2,i,99,103) for i in range(6,16)]
        result = survey(rows, dates, date(2025,5,15))
        self.assertNotIn('breadth',result[-1])
        self.assertAlmostEqual(result[-1]['change3'],-1)
        self.assertNotIn('change12',result[-1])

    def test_ratio_policy_and_incomplete_coverage(self):
        from fundamentals import annual
        names = BASKETS['Versorger']
        rows = {'Total Market':{'trailing pe':40,'forward pe':20},
                names[0]:{'trailing pe':-2,'forward pe':10,'expected growth - next 5 years':-.04},
                names[1]:{'trailing pe':22,'forward pe':14,'expected growth - next 5 years':-.02}}
        with patch('fundamentals.industry_table',return_value=(date(2026,1,1),rows)):
            _, groups = annual(b'')
        self.assertEqual(groups['Versorger']['forward'],12)
        self.assertNotIn('trailing',groups['Versorger'])
        self.assertEqual(groups['Versorger']['growth'],-3)
