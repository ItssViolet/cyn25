#!/usr/bin/env python3
# SPDX-License-Identifier: GPL-3.0-or-later
# Copyright (c) 2026 its_violet (github.com/ItssViolet)
"""Write the Cyn25 web site (docs/): the front page and the codeplug editor.

    make_site.py                    rewrite the pages, after a change to site_config.json or to this file
    make_site.py --editor DIR       also take the editor's scripts and styles from a checkout of
                                    github.com/donttellmeimcute/dm32-web-cps-flasher. This overwrites our own changes
                                    under docs/static: look at `git diff` before you commit

site_config.json holds the version and the links. A donation link left empty is left out of the pages.
"""
import argparse
import html
import json
import re
import shutil
import subprocess
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
SITE = ROOT / 'docs'
CFG = json.loads((ROOT / 'tools/site_config.json').read_text())
STRINGS = ROOT / 'tools/editor_strings.json'


def take_editor(src):
	js, seen = src / 'static/js', set()

	def follow(path):
		path = path.resolve()
		if path in seen:
			return
		seen.add(path)
		for m in re.findall(r'''(?:from|import)\s*\(?\s*["'](\.[^"'?]+)''', path.read_text()):
			follow(path.parent / m)
	follow(js / 'site.js')
	follow(js / 'editor/app.js')
	shutil.rmtree(SITE / 'static/js', ignore_errors=True)
	for path in seen:
		out = SITE / 'static/js' / path.relative_to(js.resolve())
		out.parent.mkdir(parents=True, exist_ok=True)
		out.write_text(re.sub(r'(\.js)\?v=[0-9a-z]+', r'\1', path.read_text()))
	(SITE / 'static/css').mkdir(parents=True, exist_ok=True)
	for name in ('tokens.css', 'site.css'):
		shutil.copyfile(src / 'static/css' / name, SITE / 'static/css' / name)
	page = (src / 'en/codeplug/index.html').read_text()
	strings = json.loads(re.search(r'id="i18n">(.*?)</script>', page, re.S)[1])
	strings['editor.update.text'] = strings['editor.update.text'].replace('RadioFoundry {version}', 'Cyn25 {version}')
	STRINGS.write_text(json.dumps(strings, indent=1, ensure_ascii=False, sort_keys=True) + '\n')
	data = SITE / 'data'
	data.mkdir(exist_ok=True)
	radios = json.loads((src / 'data/radios.json').read_text())
	radios['radios'] = [r for r in radios['radios'] if r['id'] == 'dm32']
	(data / 'radios.json').write_text(json.dumps(radios, indent=1, ensure_ascii=False) + '\n')
	commit = subprocess.run(['git', 'rev-parse', 'HEAD'], cwd=src, capture_output=True, text=True, check=True).stdout
	(SITE / 'UPSTREAM.txt').write_text('Codeplug editor from https://github.com/donttellmeimcute/dm32-web-cps-flasher\n'
	                                   'commit ' + commit)


def support(root):
	links = [(CFG['kofi'], 'Ko-fi', 'support-primary'), (CFG['throne'], 'Throne wishlist', 'support-secondary')]
	links = ['<a class="btn %s" href="%s" target="_blank" rel="noopener" data-thanks="Support Cyn25">%s</a>'
	         % (cls, html.escape(url), name) for url, name, cls in links if url]
	if not links:
		return ''
	return ('<section class="wrap section creator-card" id="support"><h2>Support Cyn25</h2>\n'
	        '<p>Cyn25 is free. A donation helps me keep working on it and test it on real radios.</p>\n'
	        '<p class="page-actions">%s</p></section>' % ' '.join(links))


def page(path, title, about, cls, body, scripts=''):
	depth = len(Path(path).parts) - 1
	root = '../' * depth or './'

	def nav(href, name):
		here = ' aria-current="page"' if href == path else ''
		return '<a href="%s%s"%s>%s</a>' % (root, href, here, name)
	text = f'''<!doctype html>
<!-- SPDX-License-Identifier: MIT -->
<!-- Copyright (c) 2026 The RadioFoundry Authors; changes by lyra XE1POC and its_violet -->
<html lang="en" dir="ltr">
<head>
<meta charset="utf-8">
<meta name="viewport" content="width=device-width, initial-scale=1">
<title>{title}</title>
<meta name="description" content="{about}">
<link rel="icon" href="{root}static/img/icon.svg" type="image/svg+xml">
<link rel="stylesheet" href="{root}static/css/tokens.css">
<link rel="stylesheet" href="{root}static/css/site.css">
<link rel="stylesheet" href="{root}static/css/cyn25.css">
<script>try{{var t=localStorage.getItem("rfoundry-theme");document.documentElement.dataset.theme=t||"dark"}}catch(e){{}}</script>
</head>
<body class="{cls}" data-root="{root}" data-home="{root}">
<a class="skip" href="#main">Skip to content</a>
<header class="site-header">
	<div class="wrap header-row">
		<a class="brand" href="{root}index.html"><span><b>Cyn</b>25</span></a>
		<div class="header-tools">
			<button class="theme-toggle" type="button" aria-label="Switch light and dark" title="Switch light and dark">◐</button>
			<button class="nav-toggle" type="button" aria-expanded="false" aria-controls="site-nav">Menu</button>
		</div>
		<nav id="site-nav" class="site-nav" aria-label="Main">
			{nav('index.html', 'Home')}{nav('codeplug/index.html', 'Codeplug editor')}<a href="{CFG['repo']}">GitHub</a>
		</nav>
	</div>
</header>
<main id="main">
{body}
{support(root)}
</main>
<footer class="site-footer">
	<div class="wrap footer-row">
		<p>Cyn25 {CFG['version']} by its_violet · firmware GPL-3.0-or-later · <a href="{CFG['repo']}">Source code</a></p>
		<p>Site MIT, (c) 2026 The RadioFoundry Authors, with changes by lyra XE1POC
		(<a href="https://github.com/donttellmeimcute/dm32-web-cps-flasher">donttellmeimcute</a>) and its_violet.</p>
	</div>
</footer>
<script type="module" src="{root}static/js/site.js"></script>
{scripts}</body>
</html>
'''
	out = SITE / path
	out.parent.mkdir(parents=True, exist_ok=True)
	out.write_text('\n'.join(line.rstrip() for line in text.splitlines()) + '\n')


def main():
	ap = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
	ap.add_argument('--editor', type=Path)
	args = ap.parse_args()
	if args.editor:
		take_editor(args.editor)
	data = SITE / 'data'
	(data / 'site.json').write_text(json.dumps({
		'format': 'rfoundry-site/1', 'version': CFG['version'], 'git': '', 'repo': CFG['repo'],
		'community': CFG['repo'] + '/issues', 'reports': {'sentry_dsn': ''}}, indent=1) + '\n')
	# No update offers yet: the editor compares the base firmware's date, which would offer the base over Cyn25
	(data / 'releases.json').write_text('{"releases": []}\n')
	page('index.html', 'Cyn25: firmware for the Baofeng DM-32UV',
	     'Cyn25, an open firmware for the Baofeng DM-32UV with a spectrum display, faster scan and new screens.',
	     'page-home', f'''<section class="wrap section page-head">
<p class="station-model">BAOFENG DM-32UV</p>
<h1>Cyn25</h1>
<p class="lead">An open firmware for the Baofeng DM-32UV, with a spectrum display, a faster scan and new screens.
Based on donttellmeimcute, a fork of RadioFoundry.</p>
<p class="page-actions"><a class="btn btn-primary" href="{CFG['repo']}/releases">Download</a>
<a class="btn btn-quiet" href="codeplug/index.html">Codeplug editor</a>
<a class="btn btn-quiet" href="{CFG['repo']}#install">How to install</a></p>
</section>
<section class="wrap section">
<img src="static/img/home-screens.png" alt="The Operator, Instrument and Daylight home screens" width="1144" height="512">
<h2>What it adds</h2>
<ul>
<li><b>Spectrum:</b> bars and a waterfall for airband, CB, 2 m, marine, 70 cm, PMR446, MURS, FRS/GMRS or your own range.</li>
<li><b>Scan:</b> about 100 frequencies a second in the VFO, and you can turn it around with the knob.</li>
<li><b>Home screens:</b> Operator, Instrument and Daylight, with every FM detail and the MDC1200 ID.</li>
<li><b>Call alert:</b> rings until you answer, with six ringtones and a silent setting.</li>
</ul>
<p class="notice">Experimental firmware. Keep a backup of your radio, and transmit only where you are licensed to.</p>
</section>''')
	strings = json.dumps(json.loads(STRINGS.read_text()), ensure_ascii=False).replace('</', '<\\/')
	page('codeplug/index.html', 'Codeplug editor · Cyn25',
	     'Edit channels, zones and contacts, then write them to the radio or save them to a file.', 'page-codeplug',
	     '''<section class="wrap section page-head compact">
<h1>Codeplug editor</h1>
<p class="lead">Edit channels, zones, contacts and the DMR ID database, then write them to the radio or save them to a file.
Your codeplug stays on your computer. Reading the radio needs Chrome or Edge on a computer.</p>
</section>
<section class="wrap section">
	<div id="editor" class="editor"><p class="muted">Loading the codeplug editor…</p></div>
	<noscript><p class="notice">The codeplug editor needs JavaScript.</p></noscript>
</section>''', '<script type="application/json" id="i18n">%s</script>\n'
	               '<script type="module" src="../static/js/editor/app.js"></script>\n' % strings)


if __name__ == '__main__':
	main()
