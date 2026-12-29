// SPDX-License-Identifier: GPL-3.0-or-later
// Copyright (c) 2026 its_violet (github.com/ItssViolet)
// The versions this site offers: data/releases.json, written by tools/add_release.py. Nothing from another site.

export async function loadFirmwareCatalog(root, fresh = false) {
	const res = await fetch(`${root}data/releases.json${fresh ? `?check=${Date.now()}` : ""}`,
		{ cache: fresh ? "no-store" : "no-cache", signal: AbortSignal.timeout(10000) });
	if (!res.ok) throw new Error(`releases.json: HTTP ${res.status}`);
	const { releases } = await res.json();
	return { releases: releases.map((r) => ({ ...r, releaseRoot: root })), languageImages: {} };
}
