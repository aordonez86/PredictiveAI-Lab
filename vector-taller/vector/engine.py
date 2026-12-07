"""Offline latent semantic index with deterministic approximate retrieval."""
import csv
import hashlib
import json
import re
import unicodedata
from collections import Counter
from pathlib import Path

import numpy as np

ROOT = Path(__file__).resolve().parents[1]


def features(text):
    text = ''.join(c for c in unicodedata.normalize('NFKD', text.lower())
                   if not unicodedata.combining(c))
    words = re.findall(r'[a-z0-9]{3,}', text)
    return Counter(['w:' + w for w in words] +
                   ['c:' + w[i:i+3] for w in words for i in range(len(w)-2)])


def normalize(matrix):
    norms = np.linalg.norm(matrix, axis=-1, keepdims=True)
    return np.divide(matrix, norms, out=np.zeros_like(matrix), where=norms > 0)


def read_cards(path):
    with Path(path).open(encoding='utf-8', newline='') as file:
        rows = list(csv.DictReader(file, delimiter='\t'))
    if not rows or any(set(r) != {'id', 'title', 'text'} or
                       any(not isinstance(v, str) or not v.strip() for v in r.values()) for r in rows):
        raise ValueError('Invalid corpus')
    if len({r['id'] for r in rows}) != len(rows):
        raise ValueError('Duplicate IDs')
    return rows


class Index:
    def __init__(self, cards, vocabulary, idf, projection, vectors, planes):
        self.cards = cards
        self.vocabulary = vocabulary
        self.idf = idf
        self.projection = projection
        self.vectors = vectors
        self.planes = planes
        self.lookup = {word: i for i, word in enumerate(vocabulary)}
        self.signatures = vectors @ planes >= 0

    @classmethod
    def build(cls, path, dimensions=24):
        cards = read_cards(path)
        counts = [features(r['title'] + ' ' + r['text']) for r in cards]
        vocabulary = sorted(set().union(*counts))
        lookup = {word: i for i, word in enumerate(vocabulary)}
        matrix = np.zeros((len(cards), len(vocabulary)))
        for i, row in enumerate(counts):
            for word, count in row.items():
                matrix[i, lookup[word]] = count
        idf = 1 + np.log((1 + len(cards)) / (1 + (matrix > 0).sum(axis=0)))
        matrix = normalize(np.log1p(matrix) * idf)
        _, _, vt = np.linalg.svd(matrix, full_matrices=False)
        projection = vt[:dimensions].T
        vectors = normalize(matrix @ projection)
        planes = np.random.default_rng(42).normal(size=(projection.shape[1], 12))
        return cls(cards, vocabulary, idf, projection, vectors, planes)

    def save(self, path, corpus):
        metadata = json.dumps({'version': 1, 'cards': self.cards,
                               'vocab': self.vocabulary,
                               'sha256': hashlib.sha256(Path(corpus).read_bytes()).hexdigest()})
        np.savez_compressed(path, metadata=np.array(metadata), idf=self.idf,
                            projection=self.projection, vectors=self.vectors, planes=self.planes)

    @classmethod
    def load(cls, path, corpus):
        with np.load(path, allow_pickle=False) as data:
            meta = json.loads(str(data['metadata']))
            if meta['version'] != 1 or meta['sha256'] != hashlib.sha256(Path(corpus).read_bytes()).hexdigest():
                raise ValueError('Index is outdated; rebuild it')
            return cls(meta['cards'], meta['vocab'], data['idf'], data['projection'],
                       data['vectors'], data['planes'])

    def embed(self, query):
        vector = np.zeros(len(self.vocabulary))
        for word, count in features(query).items():
            if word in self.lookup:
                vector[self.lookup[word]] = np.log1p(count)
        return normalize(normalize(vector * self.idf) @ self.projection)

    def search(self, query, mode='exact', k=3):
        if mode not in {'exact', 'approx'} or not 1 <= k <= 20:
            raise ValueError('Invalid search options')
        vector = self.embed(query)
        if not np.any(vector):
            return [], 0
        candidates = np.arange(len(self.cards))
        if mode == 'approx':
            distance = (self.signatures != (vector @ self.planes >= 0)).sum(axis=1)
            candidates = np.argsort(distance, kind='stable')[:min(len(candidates), max(k, 12))]
        scores = self.vectors[candidates] @ vector
        ranked = sorted(zip(candidates, scores), key=lambda pair: (-pair[1], self.cards[pair[0]]['id']))
        return [dict(self.cards[i], score=float(score)) for i, score in ranked[:k] if score > 0], len(candidates)

    def answer(self, query, mode='exact'):
        hits, candidates = self.search(query, mode)
        # Extractive evidence only: similarity is not calibrated confidence.
        evidence = hits[:1] if hits and hits[0]['score'] >= 0.45 else []
        return {'results': hits, 'candidates': candidates, 'evidence': evidence,
                'answer': evidence[0]['text'] if evidence else None}
