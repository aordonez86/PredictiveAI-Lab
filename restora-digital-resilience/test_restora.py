import unittest
from tempfile import TemporaryDirectory
from pathlib import Path
from restora import build_case,restore,Entry,checked_content

class RestoraTests(unittest.TestCase):
    def test_redundancy_recovers_single_corruption(self):
        with TemporaryDirectory() as tmp:
            root=Path(tmp);e,a,b=build_case(root,1,'mixed')
            r=restore(e,a,b,root/'out','verified_redundant');self.assertTrue(r['complete']);self.assertEqual(r['invalid_written'],0)
    def test_corruption_detected_despite_presence(self):
        with TemporaryDirectory() as tmp:
            root=Path(tmp);e,a,b=build_case(root,1,'corrupt')
            self.assertEqual(restore(e,a,b,root/'out','presence_only')['invalid_written'],6)
    def test_both_degraded_abstains(self):
        with TemporaryDirectory() as tmp:
            root=Path(tmp);e,a,b=build_case(root,1,'both_degraded')
            r=restore(e,a,b,root/'out','verified_redundant');self.assertEqual(r['verified'],22);self.assertEqual(r['invalid_written'],0)
    def test_invalid_path(self):
        with TemporaryDirectory() as tmp:
            with self.assertRaises(ValueError):checked_content(Entry('../unsafe',1,'x'),Path(tmp))
    def test_existing_destination_rejected(self):
        with TemporaryDirectory() as tmp:
            root=Path(tmp);e,a,b=build_case(root,1,'intact')
            with self.assertRaises(FileExistsError):restore(e,a,b,a,'verified_primary')

if __name__=='__main__':unittest.main()
