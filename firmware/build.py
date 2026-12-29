#!/usr/bin/env python3
# SPDX-License-Identifier: GPL-3.0-or-later
# Copyright (c) 2026 its_violet (github.com/ItssViolet)
"""Build Cyn25 on Linux or WSL: the base firmware at a fixed commit, then cyn25.patch.

    build.py                    make the source tree and compile it
    build.py --source-only      make the source tree and stop
    build.py --picture FILE     use FILE as the boot screen's picture (needs Pillow)
    build.py --jobs N           compile N files at a time

The toolchain comes first: README.md, "Build it yourself". The image is work/tree/build/dm32/rfoundry_dm32.bin. It
does not hold the AMBE codec. The script opens no radio.
"""
import argparse
import os
import subprocess
import sys
from pathlib import Path

HERE = Path(__file__).resolve().parent
WORK = HERE / 'work'
BASE = WORK / 'base'
TREE = WORK / 'tree'
BASE_URL = 'https://github.com/donttellmeimcute/DM32-nxdn-p25.git'
BASE_COMMIT = 'ddd4f2f6'
CONFIG = ('RFOUNDRY_PRESET=full LTO=1 CONFIG_M17=y CONFIG_MDC1200=y CONFIG_DSTAR=y CONFIG_MONITOR_SCAN=y CONFIG_CW=y '
          'CONFIG_SATELLITE_TLE=y CONFIG_NET_HTTP=n CONFIG_SFR=n').split()

# The base's own script applies its patches and then compiles. Ours go in between, so stop it at `make`.
PREPARE = '''
import sys
sys.path.insert(0, sys.argv[1])
import build_current as b
run = b.run
def until_make(*args, **kw):
	if str(args[0]) == 'make':
		sys.exit(0)
	return run(*args, **kw)
b.run = until_make
b.check_monitor_cw = lambda: None
sys.argv = ['build_current.py', '--tree', sys.argv[2]]
b.main()
'''


def run(*args, **kw):
	subprocess.run([str(a) for a in args], check=True, **kw)


def base_time():
	return int(subprocess.run(['git', 'log', '-1', '--format=%ct', BASE_COMMIT], cwd=BASE, check=True, capture_output=True,
	                          text=True).stdout)


def make_args():
	return ['BOARD=dm32', 'CROSS=%s' % (BASE / 'toolchain/bin/csky-elf-'), 'GITVERSION=' + BASE_COMMIT, 'GITDIRTY=',
	        'RFOUNDRY_GIT_TIME=%d' % base_time(), *CONFIG]


def main():
	ap = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
	ap.add_argument('--source-only', action='store_true')
	ap.add_argument('--picture', type=Path)
	ap.add_argument('--jobs', type=int, default=os.cpu_count() or 1)
	args = ap.parse_args()
	if not BASE.exists():
		run('git', 'clone', BASE_URL, BASE)
	run('git', 'checkout', '-q', '--detach', BASE_COMMIT, cwd=BASE)
	if not args.source_only and not (BASE / 'toolchain/bin/csky-elf-gcc').exists():
		raise SystemExit('No toolchain in %s yet: see "Build it yourself" in README.md' % (BASE / 'toolchain/bin'))
	run(sys.executable, '-c', PREPARE, BASE / 'tools', TREE)
	run('git', 'apply', '--binary', HERE / 'cyn25.patch', cwd=TREE)
	if args.picture:
		run(sys.executable, 'tools/gen_boot_photo.py', args.picture.resolve(), cwd=TREE)
	print('Source tree:', TREE)
	if args.source_only:
		return
	run('make', '-j%d' % args.jobs, *make_args(), 'all', 'stack-check', cwd=TREE)
	print('Firmware:', TREE / 'build/dm32/rfoundry_dm32.bin')


if __name__ == '__main__':
	main()
