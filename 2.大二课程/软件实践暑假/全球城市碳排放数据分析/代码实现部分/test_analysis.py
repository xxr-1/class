"""小型边界测试：验证清洗规则、缺失日与完整年度选择。"""
import unittest
import pandas as pd
from analysis import clean_data, daily_totals, full_year, SECTORS


class AnalysisTests(unittest.TestCase):
    def test_day_first_and_duplicates(self):
        raw = pd.DataFrame([[' Shanghai ', '02/01/2025', 'Power', 2]] * 2,
                           columns=['city', 'date', 'sector', 'value'])
        d, q = clean_data(raw)
        self.assertEqual(str(d.date.iloc[0].date()), '2025-01-02')
        self.assertEqual(q['exact_duplicates_removed'], 1)
        self.assertEqual(d.city.iloc[0], 'Shanghai')

    def test_invalid_and_zero(self):
        raw = pd.DataFrame({'city':['A']*4, 'date':['01/01/2025']*4,
                            'sector':['Power']*4, 'value':[-1,'bad',float('inf'),0]})
        d, q = clean_data(raw)
        self.assertEqual(q['invalid_rows_removed'], 3)
        self.assertEqual(d.value.iloc[0], 0)

    def test_conflict_is_not_summed(self):
        raw=pd.DataFrame({'city':['A','A'],'date':['01/01/2025']*2,
                           'sector':['Power']*2,'value':[1,2]})
        with self.assertRaises(ValueError):
            clean_data(raw)

    def test_missing_sector_and_day_stay_missing(self):
        rows=[['A','01/01/2025',s,1] for s in SECTORS]
        rows += [['A','03/01/2025','Power',1]]
        d,_=clean_data(pd.DataFrame(rows,columns=['city','date','sector','value']))
        totals=daily_totals(d)
        self.assertEqual(totals.value.iloc[0],5)
        self.assertEqual(totals.value.isna().sum(),2)

    def test_partial_year_not_used(self):
        days=pd.date_range('2024-01-01','2025-07-01')
        totals=pd.DataFrame({'city':'A','date':days,'value':1.0})
        self.assertEqual(full_year(totals),2024)


if __name__=='__main__':
    unittest.main()
