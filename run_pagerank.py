# proxy.py — run with: python3.13 run_pagerank.py

from http.server import HTTPServer, BaseHTTPRequestHandler
import urllib.request
import urllib.parse
import json

SERPAPI_KEY = "193d72c73c5597c5056ab71160ea974c0b20b70a0065ec8fa6474369935696b6"  # paste your SerpApi key here

class Handler(BaseHTTPRequestHandler):

    def do_GET(self):
        if not self.path.startswith('/search'):
            self.send_error(404)
            return

        # Parse query params from the incoming request
        qs = self.path.split('?', 1)[-1] if '?' in self.path else ''
        params = dict(urllib.parse.parse_qsl(qs))
        params['api_key'] = SERPAPI_KEY
        params.setdefault('engine', 'google')
        params.setdefault('hl', 'en')
        params.setdefault('gl', 'us')

        url = 'https://serpapi.com/search.json?' + urllib.parse.urlencode(params)

        try:
            req = urllib.request.Request(url, headers={'User-Agent': 'Mozilla/5.0'})
            with urllib.request.urlopen(req, timeout=15) as r:
                body = r.read()
            self.send_response(200)
            self.send_header('Content-Type', 'application/json')
            self.send_header('Access-Control-Allow-Origin', '*')
            self.send_header('Content-Length', str(len(body)))
            self.end_headers()
            self.wfile.write(body)

        except Exception as e:
            error = json.dumps({'error': str(e)}).encode()
            self.send_response(500)
            self.send_header('Content-Type', 'application/json')
            self.send_header('Access-Control-Allow-Origin', '*')
            self.send_header('Content-Length', str(len(error)))
            self.end_headers()
            self.wfile.write(error)

    def log_message(self, format, *args):
        print(f"  {args[0]} {args[1]}")  # print requests to terminal so you can see activity


if __name__ == '__main__':
    port = 8765
    print(f"★ PageRank and File proxy running on http://localhost:{port}")
    print(f"  Using SerpApi key: {SERPAPI_KEY[:8]}{'*' * (len(SERPAPI_KEY)-8)}")
    print(f"  Open your HTML file and start searching. Press Ctrl+C to stop.\n")
    HTTPServer(('localhost', port), Handler).serve_forever()
