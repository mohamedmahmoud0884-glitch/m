from http.server import SimpleHTTPRequestHandler, ThreadingHTTPServer
from pathlib import Path
import json
import sqlite3
import os
import build_data

ROOT = Path(__file__).resolve().parent
DB = ROOT / 'data' / 'study.sqlite3'
PAGES_STATIC = ROOT.parent / 'static' / 'discrete-math'
STATIC_DIR = PAGES_STATIC if PAGES_STATIC.is_dir() else ROOT / 'static'


class Handler(SimpleHTTPRequestHandler):
    def do_POST(self):
        if self.path not in ('/api/done', '/api/reset'):
            self.send_error(404)
            return
        try:
            length = int(self.headers.get('Content-Length', '0'))
            payload = json.loads(self.rfile.read(length) or b'{}')
        except (ValueError, json.JSONDecodeError):
            self.send_error(400)
            return
        with sqlite3.connect(DB) as db:
            if self.path == '/api/done':
                if not isinstance(payload.get('id'), int) or not isinstance(payload.get('done'), bool):
                    self.send_error(400)
                    return
                db.execute('UPDATE videos SET done=? WHERE id=?', (int(payload['done']), payload['id']))
            else:
                db.execute('UPDATE videos SET done=0')
            db.commit()
        self.send_response(204)
        self.end_headers()


if __name__ == '__main__':
    build_data.build()
    os.chdir(STATIC_DIR)
    print('Discrete Mathematics Study Desk: http://127.0.0.1:8000')
    ThreadingHTTPServer(('127.0.0.1', 8000), Handler).serve_forever()
