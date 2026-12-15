# Static file server for the web version of astrogui.
#
# All body positions are computed in the browser (static/astronomy.browser.min.js),
# so there is no API, no credentials and nothing to pip install.
# Run locally:  python app.py   (then open http://localhost:8080)

import functools
import http.server
import os

STATIC_DIR = os.path.join(os.path.dirname(os.path.abspath(__file__)), "static")


class Handler(http.server.SimpleHTTPRequestHandler):
    # Windows' registry can map .js to text/plain; force a script MIME type
    extensions_map = {**http.server.SimpleHTTPRequestHandler.extensions_map, ".js": "text/javascript"}


if __name__ == "__main__":
    host = os.environ.get("HOST", "0.0.0.0")
    port = int(os.environ.get("PORT", "8080"))
    handler = functools.partial(Handler, directory=STATIC_DIR)
    with http.server.ThreadingHTTPServer((host, port), handler) as server:
        print(f"Serving {STATIC_DIR} on http://{host}:{port}")
        server.serve_forever()
