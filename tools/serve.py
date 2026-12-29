#!/usr/bin/env python3
# SPDX-License-Identifier: GPL-3.0-or-later
# Copyright (c) 2026 its_violet (github.com/ItssViolet)
"""Open the web site from this computer: serve.py [FOLDER]. Leave the window open while you use it."""
import functools
import http.server
import sys
import webbrowser
from pathlib import Path


class Handler(http.server.SimpleHTTPRequestHandler):
	# Windows can call .js files plain text, which the browser then refuses to run
	extensions_map = {**http.server.SimpleHTTPRequestHandler.extensions_map, '.js': 'text/javascript',
	                  '.json': 'application/json', '.css': 'text/css', '.svg': 'image/svg+xml'}


folder = Path(sys.argv[1]) if len(sys.argv) > 1 else Path(__file__).resolve().parents[1] / 'docs'
with http.server.ThreadingHTTPServer(('127.0.0.1', 0), functools.partial(Handler, directory=str(folder))) as server:
	address = 'http://localhost:%d/' % server.server_port
	print('Cyn25:', address, '\nClose this window to stop.', flush=True)
	webbrowser.open(address)
	server.serve_forever()
