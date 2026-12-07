import tempfile
import os
import threading
import unittest
import json
from pathlib import Path
from urllib.request import urlopen
from urllib.error import HTTPError
from http.server import ThreadingHTTPServer

from vector.engine import Index, ROOT
from vector.server import handler


class VectorTests(unittest.TestCase):
    @classmethod
    def setUpClass(cls):
        cls.corpus = ROOT / 'data/cards.tsv'
        cls.index = Index.build(cls.corpus)

    def test_malformed_corpus(self):
        with tempfile.TemporaryDirectory() as directory:
            path = Path(directory) / 'bad.tsv'
            path.write_text('id\ttitle\ttext\nC01\tTitle\tBody\textra\n')
            with self.assertRaises(ValueError):
                Index.build(path)

    def test_persistence(self):
        with tempfile.TemporaryDirectory() as directory:
            path = Path(directory) / 'test.npz'
            self.index.save(path, self.corpus)
            restored = Index.load(path, self.corpus)
            self.assertEqual(self.index.search('puntadas saltadas'), restored.search('puntadas saltadas'))
            altered = Path(directory) / 'edited.tsv'
            altered.write_bytes(self.corpus.read_bytes() + b'\n')
            with self.assertRaises(ValueError):
                Index.load(path, altered)

    def test_retrieval(self):
        self.assertEqual(self.index.search('puntadas saltadas')[0][0]['id'], 'C03')
        self.assertEqual(self.index.search('zzzzzzzz')[0], [])
        self.assertLessEqual(self.index.search('puntadas saltadas', 'approx')[1], 12)

    def test_evidence(self):
        result = self.index.answer('puntadas saltadas')
        self.assertEqual(result['answer'], result['evidence'][0]['text'])
        self.assertIsNone(self.index.answer('zzzzzzzz')['answer'])

    def test_http(self):
        server = ThreadingHTTPServer(('127.0.0.1', 0), handler(self.index, os.environ.get("VECTOR_BINARY"), self.corpus))
        thread = threading.Thread(target=server.serve_forever, daemon=True)
        thread.start()
        base = f'http://127.0.0.1:{server.server_port}'
        try:
            with urlopen(base + '/api/search?q=puntadas%20saltadas') as response:
                self.assertEqual(json.load(response)['results'][0]['id'], 'C03')
            if os.environ.get('VECTOR_BINARY'):
                with urlopen(base + '/api/search?q=puntadas%20saltadas&mode=lexical') as response:
                    self.assertEqual(json.load(response)['results'][0]['id'], 'C03')
            with urlopen(base + '/stains.json') as response:
                cards = json.load(response)
                self.assertEqual(len(cards), 20)
                self.assertEqual(len({card['id'] for card in cards}), 20)
            with urlopen(base + '/stains.js') as response:
                self.assertIn(b'renderStain', response.read())
            with urlopen(base + '/') as response:
                self.assertIn(b'VECTOR', response.read())
            with self.assertRaises(HTTPError) as error:
                urlopen(base + '/api/search?q=')
            self.assertEqual(error.exception.code, 400)
        finally:
            server.shutdown()
            server.server_close()
            thread.join()


if __name__ == '__main__':
    unittest.main()
