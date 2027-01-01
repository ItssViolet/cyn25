# SPDX-License-Identifier: GPL-3.0-or-later
# Copyright (c) 2026 its_violet (github.com/ItssViolet)
"""Take the web flasher and the codeplug editor from github.com/donttellmeimcute/dm32-web-cps-flasher and make them
Cyn25's: the DM-32UV only, our own releases, no other project's server. A change that no longer fits stops here."""
import json
import re
import shutil
import subprocess

# file: [(their text, ours)]
CHANGES = {
	'flasher/app.js': [
		# only the DM-32UV: no cards for other radios' installers
		('const rt950 = S.task === "install" && !S.sim;', 'const rt950 = false;'),
		# one build in one start language: nothing to pick
		('h("div", { class: "firmware-choices" }, firmwarePresetPicker(draw), radioLanguagePicker(draw)), firmwarePresetNotice(),'
		 ' custom ?', 'custom ?'),
		('			h("div", { class: "firmware-choices" }, firmwarePresetPicker(draw), radioLanguagePicker(draw)),\n'
		 '			firmwarePresetNotice(),\n', ''),
		('S.firmwareLanguage = noScreen() ? null : initialLanguage(LANG, p.version?.start);', 'S.firmwareLanguage = "original";'),
		('S.firmwareLanguage = noScreen() ? null : initialLanguage(LANG);', 'S.firmwareLanguage = "original";'),
		# an update always installs Cyn25's build, whichever firmware the radio runs
		('const preferred = preferredFirmwarePreset(firmwareReleases(), r.id, installedPreset, p.features, p.version?.release);',
		 'const preferred = "full";'),
		# never ask RadioFoundry's build server about the radio
		('		buildRecord(p, r),\n', '		null,\n'),
		('		get("extended-radio.json").catch(() => ({})),\n		get("tetra.json").catch(() => ({})),\n'
		 '		get("signal-tools.json").catch(() => ({})),\n		get("signal-tools-eye-candy.json").catch(() => ({})),\n',
		 '		{}, {}, {}, {},\n'),
		# a first installation: where to change the Cyndrone look
		('	app.append(view());\n'
		 '	app.append(h("div", { class: "nav-bar" },',
		 '	// the first start is in the Cyndrone look: say where to change it while the radio is written and when it is done\n'
		 '	if (S.task === "install" && ["write", "done"].includes(step)) app.append(h("div", { class: "notice info", role: "note" },\n'
		 '		h("p", {}, h("strong", {}, t("flash.look.title")), " ", t("flash.look.text"))));\n'
		 '	app.append(view());\n'
		 '	app.append(h("div", { class: "nav-bar" },'),
	],
	'flasher/releases.js': None,	# ours, below
}

RELEASES_JS = '''// SPDX-License-Identifier: GPL-3.0-or-later
// Copyright (c) 2026 its_violet (github.com/ItssViolet)
// The versions this site offers: data/releases.json, written by tools/add_release.py. Nothing from another site.

export async function loadFirmwareCatalog(root, fresh = false) {
	const res = await fetch(`${root}data/releases.json${fresh ? `?check=${Date.now()}` : ""}`,
		{ cache: fresh ? "no-store" : "no-cache", signal: AbortSignal.timeout(10000) });
	if (!res.ok) throw new Error(`releases.json: HTTP ${res.status}`);
	const { releases } = await res.json();
	return { releases: releases.map((r) => ({ ...r, releaseRoot: root })), languageImages: {} };
}
'''

TEXTS = {
	'flash.task.install.text': 'First installation of Cyn25 on a Baofeng DM-32UV.',
	'flash.task.update.text': 'For a DM-32UV that already runs Cyn25, donttellmeimcute or RadioFoundry. Its channels and '
	                          'calibration stay.',
	'flash.update.title': 'Update to the latest Cyn25',
	'flash.update.step_on': 'Turn the radio on, select an analog FM channel, and stop scanning and dual watch.',
	'flash.update.not_rfoundry': 'The radio answered, but it does not run Cyn25, donttellmeimcute or RadioFoundry. Use '
	                             'Install instead.',
	'flash.radio.detect_hint': 'If the radio already runs Cyn25, donttellmeimcute or RadioFoundry, connect it, turn it on and '
	                           'select Detect Radio.',
	'flash.now.rfoundry': 'Cyn25, donttellmeimcute or RadioFoundry',
	'flash.done.ready': 'Cyn25 is running and digital voice is available.',
	'flash.fw.source': 'Cyn25 {version}',
	'flash.build.no_image': 'No Cyn25 version is published here yet.',
	'flash.fw.lead': 'The flasher checks the file\'s size and SHA-256 before writing.',
	'flash.start.privacy': 'The firmware you select, your backups and your radio data stay on your computer. This page does '
	                       'not count visits.',
	'flash.update.lead': 'The page reads which radio this is, then installs the latest Cyn25. Your channels and settings '
	                     'stay.',
	'flash.update.step_cable': 'Connect the programming cable.',
	'flash.look.title': 'Not a Murder Drones fan?',
	'flash.look.text': 'Cyn25 starts with the yellow Cyndrone look. To change it, press OK on the radio and open Settings > '
	                   'Display > Visual style, then pick Operator, Instrument or Daylight. Theme, in the same menu, only '
	                   'makes the colors calmer.',
	'flash.fw.self_text': 'You can also install a Cyn25 .bin file from your computer.',
}


def take(src, site, strings_file):
	js, seen = src / 'static/js', set()

	def follow(path):
		path = path.resolve()
		if path in seen:
			return
		seen.add(path)
		for m in re.findall(r'''(?:from|import)\s*\(?\s*["'](\.[^"'?]+)''', path.read_text()):
			follow(path.parent / m)
	for entry in ('site.js', 'editor/app.js', 'flasher/app.js'):
		follow(js / entry)
	shutil.rmtree(site / 'static/js', ignore_errors=True)
	for path in seen:
		name = path.relative_to(js.resolve())
		text = re.sub(r'(\.js)\?v=[0-9a-z]+', r'\1', path.read_text())
		changes = CHANGES.get(name.as_posix(), [])
		if changes is None:
			text = RELEASES_JS
		for old, new in changes or []:
			if text.count(old) != 1:
				raise SystemExit('%s: expected once, found %d times:\n%s' % (name, text.count(old), old))
			text = text.replace(old, new)
		if changes:
			text = text.replace('\n', '\n// Changed for Cyn25 by its_violet, 2026: see tools/upstream.py\n', 1)
		out = site / 'static/js' / name
		out.parent.mkdir(parents=True, exist_ok=True)
		out.write_text(text)

	for name in ('static/css/tokens.css', 'static/css/site.css', 'static/img/radios/dm32.svg',
	             'static/img/radios/dm32-frame.svg', 'downloads/rfoundry-tool.zip', 'data/c7000-stub.json',
	             'data/features.json', 'data/flash-boards.json', 'data/flash-dm36.json', 'data/variants.json'):
		(site / name).parent.mkdir(parents=True, exist_ok=True)
		shutil.copyfile(src / name, site / name)
	radios = json.loads((src / 'data/radios.json').read_text())
	radios['radios'] = [r for r in radios['radios'] if r['id'] == 'dm32']
	(site / 'data/radios.json').write_text(json.dumps(radios, indent=1, ensure_ascii=False) + '\n')

	strings = {}
	for name in ('codeplug', 'flash'):
		page = (src / 'en' / name / 'index.html').read_text()
		strings.update(json.loads(re.search(r'id="i18n">(.*?)</script>', page, re.S)[1]))
	for key, text in strings.items():
		if key.startswith('flash.') or key == 'editor.update.text':
			strings[key] = re.sub(r'(?:RadioFoundry|NXDN-P25|Open25-DM32)(?! [Tt]eam)', 'Cyn25', text)
	strings.update(TEXTS)
	strings_file.write_text(json.dumps(strings, indent=1, ensure_ascii=False, sort_keys=True) + '\n')
	commit = subprocess.run(['git', 'rev-parse', 'HEAD'], cwd=src, capture_output=True, text=True, check=True).stdout
	(site / 'UPSTREAM.txt').write_text('Web flasher and codeplug editor from '
	                                   'https://github.com/donttellmeimcute/dm32-web-cps-flasher\ncommit ' + commit)
