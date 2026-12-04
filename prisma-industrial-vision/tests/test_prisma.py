import io
import sys
import unittest
from pathlib import Path
import numpy as np
from PIL import Image
sys.path.insert(0,str(Path(__file__).resolve().parents[1]/"src"))
from prisma import decode,features,confusion,dice,SIZE,dhash
from demo import fixture

def png(a):
    stream=io.BytesIO()
    Image.fromarray(a).save(stream,format="PNG")
    return stream.getvalue()


class PrismaTests(unittest.TestCase):
    def test_confusion_and_dice(self):
        a=np.array([True,True,False,False])
        b=np.array([True,False,True,False])
        np.testing.assert_array_equal(confusion(a,b),[1,1,1,1])
        self.assertEqual(dice(confusion(a,b)),.5)

    def test_empty_mask(self):
        a=np.zeros(4,dtype=bool)
        self.assertEqual(dice(confusion(a,a)),1)

    def test_decode_mismatch(self):
        with self.assertRaises(ValueError):
            decode(png(np.zeros((5,5),dtype=np.uint8)),png(np.zeros((6,6),dtype=np.uint8)),0)

    def test_bad_labels(self):
        with self.assertRaises(ValueError):
            decode(png(np.zeros((5,5),dtype=np.uint8)),png(np.full((5,5),3,dtype=np.uint8)),1)

    def test_fixture(self):
        a,b=fixture(4,True)
        self.assertEqual(features(a).shape,(SIZE,SIZE,6))
        self.assertTrue(b.any())
        np.testing.assert_array_equal(a,fixture(4,True)[0])
        self.assertTrue(np.isfinite(features(a)).all())

    def test_hash(self):
        a=png(np.zeros((8,8),dtype=np.uint8))
        self.assertEqual(dhash(a),dhash(a))
        self.assertEqual(len(dhash(a)),16)

if __name__=="__main__":unittest.main()
