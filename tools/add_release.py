#!/usr/bin/env python3
# SPDX-License-Identifier: GPL-3.0-or-later
# Copyright (c) 2026 its_violet (github.com/ItssViolet)
"""Put a firmware version on the web flasher (docs/firmware and docs/data/releases.json).

    add_release.py v2.3             the image firmware/build.py made
    add_release.py v2.3 --bin FILE  another image of the same source
    add_release.py v2.3 --site DIR  another copy of the site, to try the flasher before publishing

The flasher offers only the newest version. GitHub's Releases page keeps the old ones. Run make_site.py afterwards.
"""
import argparse
import json
import re
import subprocess
import sys
import tempfile
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(ROOT / 'firmware'))
import build  # noqa: E402


def main():
	ap = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
	ap.add_argument('version')
	ap.add_argument('--bin', type=Path, default=build.TREE / 'build/dm32/rfoundry_dm32.bin')
	ap.add_argument('--site', type=Path, default=ROOT / 'docs')
	args = ap.parse_args()
	source = re.search(r'FORK_VERSION\s+"([^"]+)"', (build.TREE / 'core/fork.h').read_text())[1]
	if source != args.version:
		raise SystemExit('The source is %s, not %s' % (source, args.version))
	if args.version.encode() not in args.bin.read_bytes():
		raise SystemExit('%s does not contain the text %s: is it the right file?' % (args.bin, args.version))
	shown = subprocess.run(['make', '-s', *build.make_args(), 'print-config'], cwd=build.TREE, check=True,
	                       capture_output=True, text=True).stdout
	config = dict(re.findall(r'^([A-Z0-9_]+)=([yn])$', shown, re.M))
	on, off = (','.join(k for k, v in config.items() if v == want) for want in 'yn')
	commit = subprocess.run(['git', 'rev-parse', build.BASE_COMMIT], cwd=build.BASE, check=True, capture_output=True,
	                        text=True).stdout.strip()
	with tempfile.TemporaryDirectory() as tmp:
		# the base's own tool: it refuses an image that holds the AMBE codec
		subprocess.run([sys.executable, 'tools/release.py', '--board', 'dm32', '--version', args.version, '--bin',
		                args.bin.resolve(), '--git', commit, '--features', on, '--out', tmp], cwd=build.TREE, check=True)
		manifest = json.loads(next(Path(tmp).glob('*.json')).read_text())
	name = 'cyn25-dm32uv-%s' % args.version
	manifest['image']['file'] = name + '.bin'
	manifest.update(off=off, git_time=build.base_time())
	folder = args.site / 'firmware'
	folder.mkdir(exist_ok=True)
	for old in folder.glob('cyn25-dm32uv-*'):
		old.unlink()
	(folder / (name + '.bin')).write_bytes(args.bin.read_bytes())
	(folder / (name + '.json')).write_text(json.dumps(manifest, indent=1) + '\n')
	entry = {'board': 'dm32', 'variant': 'full', 'version': args.version, 'name': 'Cyn25 ' + args.version,
	         'git': manifest['git'], 'git_time': manifest['git_time'], 'features': on, 'off': off,
	         'image': 'firmware/%s.bin' % name, 'manifest': 'firmware/%s.json' % name,
	         'size': manifest['image']['size'], 'sha256': manifest['image']['sha256']}
	(args.site / 'data/releases.json').write_text(json.dumps({'releases': [entry]}, indent=1) + '\n')
	print('The flasher in %s now offers %s' % (args.site, args.version))


if __name__ == '__main__':
	main()
