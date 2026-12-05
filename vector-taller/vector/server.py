"""Local single-user demo. Serve static assets and a read-only search endpoint."""
import argparse
import json
import subprocess
from http.server import BaseHTTPRequestHandler, ThreadingHTTPServer
from pathlib import Path
from urllib.parse import parse_qs, urlsplit

from vector.engine import Index, ROOT


def handler(index, lexical_binary=None, corpus=None):
    class Handler(BaseHTTPRequestHandler):
        def respond(self, status, body, content_type):
            self.send_response(status)
            self.send_header('Content-Type', content_type)
            self.send_header('Content-Length', str(len(body)))
            self.send_header('X-Content-Type-Options', 'nosniff')
            self.send_header('Cache-Control', 'no-store')
            self.end_headers()
            self.wfile.write(body)

        def do_GET(self):
            url = urlsplit(self.path)
            if url.path == '/api/search':
                args = parse_qs(url.query)
                query = args.get('q', [''])[0].strip()
                mode = args.get('mode', ['exact'])[0]
                if not query or len(query) > 300 or mode not in ('exact', 'approx', 'lexical') or (mode == 'lexical' and lexical_binary is None):
                    return self.respond(400, b'{"error":"Invalid query or mode"}', 'application/json')
                if mode == 'lexical':
                    try:
                        raw = subprocess.check_output(
                            [str(lexical_binary), str(corpus), str(ROOT / 'data/glossary.tsv'), query],
                            text=True, timeout=5)
                    except (OSError, subprocess.SubprocessError):
                        return self.respond(503, b'{"error":"Lexical engine unavailable"}', 'application/json')
                    by_id = {card['id']: card for card in index.cards}
                    hits = []
                    for line in raw.splitlines():
                        card_id, score = line.split('\t')
                        hits.append(dict(by_id[card_id], score=float(score)))
                    evidence = hits[:1] if hits and hits[0]['score'] >= .45 else []
                    result = {'results': hits, 'candidates': len(index.cards), 'evidence': evidence,
                              'answer': evidence[0]['text'] if evidence else None}
                else:
                    result = index.answer(query, mode)
                body = json.dumps(result, ensure_ascii=False).encode()
                return self.respond(200, body, 'application/json; charset=utf-8')
            if url.path == '/stains.json':
                return self.respond(200, (ROOT / 'data/stains.json').read_bytes(), 'application/json; charset=utf-8')
            files = {'/stains.js': ('stains.js', 'text/javascript'), '/': ('index.html', 'text/html'), '/app.js': ('app.js', 'text/javascript'),
                     '/style.css': ('style.css', 'text/css')}
            if url.path not in files:
                return self.respond(404, b'Not found', 'text/plain')
            name, kind = files[url.path]
            self.respond(200, (ROOT / 'web' / name).read_bytes(), kind + '; charset=utf-8')

        def log_message(self, *_):
            pass  # Do not retain query text in access logs.
    return Handler


if __name__ == '__main__':
    parser = argparse.ArgumentParser()
    parser.add_argument('--port', type=int, default=8000)
    parser.add_argument('--index', type=Path, default=ROOT / 'index.npz')
    parser.add_argument('--corpus', type=Path, default=ROOT / 'data/cards.tsv')
    parser.add_argument('--lexical-binary', type=Path, required=True)
    args = parser.parse_args()
    model = Index.load(args.index, args.corpus)
    ThreadingHTTPServer(('127.0.0.1', args.port), handler(model, args.lexical_binary.resolve(), args.corpus.resolve())).serve_forever()
