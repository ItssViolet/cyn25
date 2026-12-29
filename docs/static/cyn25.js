// SPDX-License-Identifier: GPL-3.0-or-later
// Copyright (c) 2026 its_violet (github.com/ItssViolet)
// The drone's face: its eyes follow the pointer, and on the flasher and the editor they show how the work is going.
// It only reads the page. Nothing here touches the radio.

const drone = document.querySelector(".drone");
const visor = drone?.querySelector(".visor");
const line = drone?.querySelector(".drone-line");
const calm = matchMedia("(prefers-reduced-motion: reduce)");

const LINES = {
	home: ["Waves. Hello. I would like to live in your radio.", "Tilts head. You came back. Smile.",
		"Counts quietly. One hundred frequencies a second.", "Giggle. That tickles."],
	flash: ["Tilts head. What are we doing to your radio today?", "Stares at the cable. Plug me in, please.",
		"Blinks. Backup first. I insist, politely."],
	codeplug: ["Stacks the channels neatly. Your list, please.", "Reads every zone twice. For fun.",
		"Blinks. Save a copy. I might get hungry."],
	spectrum: ["Leans in. I can see who is talking.", "Points. That tall one is loud."],
	compare: ["Compares politely. I win some. I lose some.", "Shrugs. Honesty is a feature."],
	lost: ["Looks around. There is nothing here. Unsettling smile."],
	work: ["Hums. Working. Do not unplug.", "Focused stare. Do not unplug."],
	wait: ["Stares at the page. Follow it. Do not unplug yet."],
	ok: ["Nods. This part is fine. Read on, please."],
	done: ["Polite applause. It worked.", "Happy beep. Your radio is one of us now."],
	bad: ["Frowns. That did not go as planned. Read the box below."],
};

let mood = "", turn = 0;
function say(list) { if (line) line.textContent = list[turn++ % list.length]; }
function setMood(next) {
	if (next === mood) return;
	mood = next;
	drone.dataset.mood = { wait: "work", done: "ok" }[next] ?? next;
	turn = 0;
	say(LINES[next] ?? LINES[drone.dataset.page]);
}

let stay = "", doneTexts = ["bytes sent and verified"];
const DONE = ["flash.c7.write.ok", "flash.c7.restore.done", "flash.f4.ok", "flash.iap.ok", "flash.iap.restored", "flash.factory.ok",
	"flash.factory.restored", "flash.write.finished", "clone.done"];
const shown = (el) => el.getClientRects().length > 0;
function read(work) {
	if ([...work.querySelectorAll(".progress.active")].some(shown)) return "work";
	if ([...work.querySelectorAll(".notice.bad:not(.progress-stay)")].some((n) => shown(n) && n.textContent.trim() !== stay)) return "bad";
	// "done" only on the page's own words: a full bar can still have a check to run, and the cable must stay in
	const text = work.textContent;
	if (doneTexts.some((d) => text.includes(d))) return "done";
	if ([...work.querySelectorAll(".progress[aria-valuenow='100']")].some(shown)) return "wait";
	if ([...work.querySelectorAll(".notice.ok:not(.calm)")].some(shown)) return "ok";
	return "idle";
}

if (drone) {
	setMood("idle");
	visor.addEventListener("click", () => {
		if (mood === "idle") say(LINES[drone.dataset.page]);
		visor.classList.remove("poke");
		void visor.offsetWidth;		// start the animation again
		visor.classList.add("poke");
	});
	addEventListener("pointermove", (e) => {
		if (calm.matches) return;
		const r = visor.getBoundingClientRect();
		const at = (v, mid, reach) => Math.max(-1, Math.min(1, (v - mid) / reach)).toFixed(2);
		visor.style.setProperty("--look-x", at(e.clientX, r.left + r.width / 2, innerWidth / 2));
		visor.style.setProperty("--look-y", at(e.clientY, r.top + r.height / 2, innerHeight / 2));
	}, { passive: true });

	const work = document.getElementById("flasher") ?? document.getElementById("editor");
	if (work) {
		try {
			const texts = JSON.parse(document.getElementById("i18n").textContent);
			stay = texts["flash.stay_on_page"] ?? "";
			doneTexts = doneTexts.concat(DONE.map((k) => texts[k]).filter(Boolean));
		} catch (e) { /* no texts: the face just knows less */ }
		let due = 0;
		new MutationObserver(() => {
			due ||= setTimeout(() => {
				due = 0;
				const now = read(work);
				setMood(now);
				document.body.classList.toggle("transfer", now === "work" || now === "wait");
			}, 150);
		}).observe(work, { childList: true, subtree: true, attributes: true, attributeFilter: ["class", "hidden", "aria-valuenow"] });
	}
}
