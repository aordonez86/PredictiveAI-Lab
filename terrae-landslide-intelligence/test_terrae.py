import unittest
from copy import deepcopy
from terrae import load_snapshot,evaluate,validate,aggregate,normalize_trigger

class TerraeTests(unittest.TestCase):
    def test_totals(self):
        d=load_snapshot();self.assertEqual(sum(d['sgc_types'].values()),d['sgc_total']);self.assertEqual(evaluate(d)['nasa_all']['records'],d['nasa_total'])
    def test_aggregation_excludes_geometry(self):
        with self.assertRaises(ValueError):aggregate({'features':[{'geometry':{}}]},{'features':[]},1,0)
    def test_wrong_count_rejected(self):
        with self.assertRaises(ValueError):aggregate({'features':[]},{'features':[]},1,0)
    def test_inconsistent_margins(self):
        d=deepcopy(load_snapshot());d['nasa_by_import_source'][next(iter(d['nasa_by_import_source']))]['years']['unknown']=100
        with self.assertRaises(ValueError):validate(d)
    def test_missing_not_rain(self):self.assertEqual(normalize_trigger(None),'unknown')
    def test_leave_one_source_out(self):
        r=evaluate(load_snapshot());n=r['nasa_all']['records']
        for s,v in r['leave_one_source_out'].items():self.assertEqual(v['records']+r['nasa_by_source'][s]['records'],n)

if __name__=='__main__':unittest.main()
