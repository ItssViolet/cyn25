#!/usr/bin/env python3
# SPDX-License-Identifier: GPL-3.0-or-later
# Copyright (c) 2026 its_violet (github.com/ItssViolet)
"""Write the Cyn25 web site (docs/): the front page, the flasher, the codeplug editor and the guides.

    make_site.py                    rewrite the pages, after a change to site_config.json or to this file
    make_site.py --upstream DIR     also take the flasher's and the editor's files from a checkout of
                                    github.com/donttellmeimcute/dm32-web-cps-flasher, with the changes in upstream.py.
                                    Look at `git diff` before you commit

site_config.json holds the version and the links. A donation link left empty is left out of the pages.
"""
import argparse
import hashlib
import html
import json
import re
from pathlib import Path

import upstream

ROOT = Path(__file__).resolve().parents[1]
SITE = ROOT / 'docs'
CFG = json.loads((ROOT / 'tools/site_config.json').read_text())
STRINGS = ROOT / 'tools/strings.json'


GUIDES = (('spectrum', 'Spectrum guide', 'How to use the Spectrum on Cyn25: bars, waterfall, keys and settings.'),
          ('compare', 'Cyn25 and RadioFoundry', 'What Cyn25 and RadioFoundry each have on the Baofeng DM-32UV.'))

def drone(name):
	"""The visor with two eyes; static/cyn25.js moves them and writes the line. Decoration, so screen readers skip it."""
	return ('<div class="drone" data-page="%s" data-mood="idle" aria-hidden="true"><div class="visor"><i></i><i></i></div>'
	        '<p class="drone-line"></p></div>' % name)


def heading(text):
	return '<h1 class="glitch" data-text="%s">%s</h1>' % (html.escape(text), html.escape(text))


FLASH = '''<section class="wrap section page-head compact">
''' + heading('Install or update') + '''
<p class="lead">For the Baofeng DM-32UV only. Use Chrome or Edge on a computer, with the programming cable.</p>
</section>
<dialog id="beta-notice" class="confirm beta-notice" aria-labelledby="beta-notice-title">
	<h2 id="beta-notice-title" tabindex="-1" autofocus>Before you start</h2>
	<p>Cyn25 is experimental and runs only on the <strong>Baofeng DM-32UV</strong>. Do not install it on another radio.</p>
	<ul>
		<li>Save a backup when the page offers one, and keep the original Baofeng firmware file.</li>
		<li>An installation can stop partway, for example on a bad cable. You can start it again.</li>
		<li>The installer does not write the part of the radio that starts update mode, so you can install again or go
			back to the original firmware.</li>
	</ul>
	<p class="beta-links"><a href="ISSUES" target="_blank" rel="noopener">Report a problem</a></p>
	<form method="dialog" class="confirm-actions"><button class="btn btn-primary" value="ok">Continue</button></form>
</dialog>
<section class="wrap section">
	<noscript><p class="notice">This page needs JavaScript.</p></noscript>
	''' + drone('flash') + '''
	<div id="flasher" class="flasher" aria-live="polite"><p class="muted">Loading…</p></div>
</section>'''


def inline(text):
	text = html.escape(text, quote=False)
	text = re.sub(r'!\[([^]]*)\]\(\.\./images/([^)]+)\)', r'<img src="../static/img/\2" alt="\1">', text)
	text = re.sub(r'\((\w+)\.md\)', r'(../\1/index.html)', text)
	text = re.sub(r'\[([^]]+)\]\(([^)]+)\)', r'<a href="\2">\1</a>', text)
	text = re.sub(r'`([^`]+)`', r'<code>\1</code>', text)
	return re.sub(r'\*\*([^*]+)\*\*', r'<b>\1</b>', text)


def guide(name):
	"""guides/NAME.md as HTML: headings, paragraphs, lists, tables, bold, links and images, which is all they use."""
	out = []
	for block in re.split(r'\n\s*\n', (ROOT / 'guides' / (name + '.md')).read_text().strip()):
		lines = block.splitlines()
		head = re.match(r'(#+) (.*)', lines[0])
		if head:
			out.append(heading(head[2]) + '\n' + drone(name) if len(head[1]) == 1 else '<h%d>%s</h%d>' % (len(head[1]), inline(head[2]), len(head[1])))
		elif lines[0].startswith('|'):
			rows = [[inline(c.strip()) for c in line.strip('|').split('|')] for line in lines if not re.match(r'\|[-:| ]+$', line)]
			row = lambda cells, tag: '<tr>%s</tr>' % ''.join('<%s>%s</%s>' % (tag, c, tag) for c in cells)
			out.append('<div class="table-wrap"><table><thead>%s</thead><tbody>%s</tbody></table></div>'
			           % (row(rows[0], 'th'), '\n'.join(row(r, 'td') for r in rows[1:])))
		elif re.match(r'(-|1\.) ', lines[0]):
			tag = 'ul' if lines[0].startswith('-') else 'ol'
			items = re.split(r'\n(?:-|\d+\.) ', '\n' + block)[1:]
			out.append('<%s>%s</%s>' % (tag, ''.join('<li>%s</li>' % inline(' '.join(i.split())) for i in items), tag))
		else:
			out.append('<p>%s</p>' % inline(' '.join(lines)))
	return '\n'.join(out)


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
	# GitHub shows 404.html at any address, so its links start at the site's folder
	root = '/%s/' % CFG['repo'].rsplit('/', 1)[1] if path == '404.html' else '../' * depth or './'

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
			{nav('index.html', 'Home')}{nav('flash/index.html', 'Flasher')}{nav('codeplug/index.html', 'Codeplug editor')}
			{nav('spectrum/index.html', 'Spectrum guide')}{nav('compare/index.html', 'Comparison')}<a href="{CFG['repo']}">GitHub</a>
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
		<p>Cyn25 is a fan project. It is not affiliated with Glitch Productions or Murder Drones.</p>
	</div>
</footer>
<script type="module" src="{root}static/js/site.js"></script>
<script type="module" src="{root}static/cyn25.js"></script>
{scripts}</body>
</html>
'''
	out = SITE / path
	out.parent.mkdir(parents=True, exist_ok=True)
	out.write_text('\n'.join(line.rstrip() for line in text.splitlines()) + '\n')


def main():
	ap = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
	ap.add_argument('--upstream', type=Path)
	args = ap.parse_args()
	if args.upstream:
		upstream.take(args.upstream, SITE, STRINGS)
	data = SITE / 'data'
	tool = (SITE / 'downloads/rfoundry-tool.zip').read_bytes()
	kit = {'zip': 'downloads/rfoundry-tool.zip', 'sha256': hashlib.sha256(tool).hexdigest(), 'size': len(tool)}
	(data / 'site.json').write_text(json.dumps({
		'format': 'rfoundry-site/1', 'version': CFG['version'], 'git': '', 'repo': CFG['repo'],
		'community': CFG['repo'] + '/issues', 'reports': {'sentry_dsn': ''},
		'tool': kit}, indent=1) + '\n')
	page('index.html', 'Cyn25: firmware for the Baofeng DM-32UV',
	     'Cyn25, an open firmware for the Baofeng DM-32UV with a spectrum display, faster scan and new screens.',
	     'page-home', f'''<section class="wrap section page-head home-top">
<div>
<p class="station-model">BAOFENG DM-32UV</p>
{heading('Cyn25')}
<p class="lead">An open firmware for the Baofeng DM-32UV, with a spectrum display, a faster scan and new screens.
Based on donttellmeimcute, a fork of RadioFoundry.</p>
<p class="notice">Cyn25 runs only on the Baofeng DM-32UV. Do not install it on another radio.</p>
<p class="page-actions"><a class="btn btn-primary" href="flash/index.html">Install or update</a>
<a class="btn btn-quiet" href="codeplug/index.html">Codeplug editor</a>
<a class="btn btn-quiet" href="{CFG['repo']}/releases">All versions</a></p>
</div>
{drone('home').replace('<div class="visor">', '<div class="home-face"><div class="visor">').replace('<p class', '</div><p class')}
</section>
<section class="wrap section">
<img src="static/img/cyndrone.png" alt="The startup screen, and the Cyndrone home screen in the Standard, White/yellow and Light themes" width="1520" height="539">
<h2>What it adds</h2>
<ul>
<li><b><a href="spectrum/index.html">Spectrum</a>:</b> bars and a waterfall for airband, CB, 2 m, marine, 70 cm, PMR446, MURS, FRS/GMRS or your own range.</li>
<li><b>Scan:</b> about 100 frequencies a second in the VFO, and you can turn it around with the knob.</li>
<li><b>Home screens:</b> Cyndrone in five color themes, Operator, Instrument and Daylight, with every FM detail and the MDC1200 ID.</li>
<li><b>Call alert:</b> rings until you answer, with six ringtones and a silent setting.</li>
</ul>
<p><a href="compare/index.html">Compare Cyn25 with RadioFoundry</a></p>
<p class="notice">Experimental firmware. Keep a backup of your radio, and transmit only where you are licensed to.</p>
</section>''')
	page('404.html', 'Not here · Cyn25', 'This page does not exist.', 'page-lost', f'''<section class="wrap section lost">
{heading('404')}
{drone('lost')}
<p>This page does not exist.</p>
<p><a class="btn btn-primary" href="/{CFG['repo'].rsplit('/', 1)[1]}/index.html">Go home</a></p>
</section>''')
	strings = json.dumps(json.loads(STRINGS.read_text()), ensure_ascii=False).replace('</', '<\\/')
	for name, title, about in GUIDES:
		page(name + '/index.html', title + ' · Cyn25', about, 'page-guide',
		     '<section class="wrap section guide">\n%s\n</section>' % guide(name))
	page('flash/index.html', 'Install or update · Cyn25', 'Install or update Cyn25 on a Baofeng DM-32UV from the browser.',
	     'page-flash', FLASH.replace('ISSUES', CFG['repo'] + '/issues'),
	     '<script type="application/json" id="i18n">%s</script>\n'
	     '<script type="module" src="../static/js/flasher/app.js"></script>\n' % strings)
	page('codeplug/index.html', 'Codeplug editor · Cyn25',
	     'Edit channels, zones and contacts, then write them to the radio or save them to a file.', 'page-codeplug',
	     '''<section class="wrap section page-head compact">
''' + heading('Codeplug editor') + '''
<p class="lead">Edit channels, zones, contacts and the DMR ID database, then write them to the radio or save them to a file.
Your codeplug stays on your computer. Reading the radio needs Chrome or Edge on a computer.</p>
</section>
<section class="wrap section">
	''' + drone('codeplug') + '''
	<div id="editor" class="editor"><p class="muted">Loading the codeplug editor…</p></div>
	<noscript><p class="notice">The codeplug editor needs JavaScript.</p></noscript>
</section>''', '<script type="application/json" id="i18n">%s</script>\n'
	               '<script type="module" src="../static/js/editor/app.js"></script>\n' % strings)


if __name__ == '__main__':
	main()
