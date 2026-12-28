#!/usr/bin/env node
// A snapshot of one of the lab's own web pages in a headless Chromium (OpenSpec change add-browser):
//
//   node scripts/browser/snapshot.mjs <url>      (task browser:snapshot -- <url>)
//     prints the page's title, saves data/screens/<host>-<time>.png
//
// Chromium: CHROME_PATH, or chromium / chromium-browser / google-chrome on PATH.
// The defences: the URL and every request of the page pass allow.mjs (others are aborted);
// downloads are denied; a fresh profile is made under data/browser/ and removed after (a
// snap's Chromium cannot see /tmp); the sandbox stays on (never --no-sandbox).
import { execFileSync } from "node:child_process";
import { mkdirSync, mkdtempSync, rmSync } from "node:fs";
import { dirname, join, resolve } from "node:path";
import { fileURLToPath } from "node:url";
import puppeteer from "puppeteer-core";
import { allowed, refusal } from "./allow.mjs";

const root = resolve(dirname(fileURLToPath(import.meta.url)), "../..");

function chrome() {
	if (process.env.CHROME_PATH) return process.env.CHROME_PATH;
	for (const name of ["chromium", "chromium-browser", "google-chrome"]) {
		try {
			return execFileSync("which", [name], { encoding: "utf8" }).trim();
		} catch {}
	}
	throw new Error("no Chromium found: set CHROME_PATH");
}

let target;
try {
	target = allowed(process.argv[2] ?? "");
} catch (error) {
	console.error(`snapshot: ${error.message}`);
	process.exit(2);
}
mkdirSync(join(root, "data/browser"), { recursive: true });
mkdirSync(join(root, "data/screens"), { recursive: true });
const profile = mkdtempSync(join(root, "data/browser/profile-"));
const blocked = [];
const browser = await puppeteer.launch({ executablePath: chrome(), headless: true, userDataDir: profile, args: ["--disable-extensions", "--no-first-run"] });
try {
	const page = await browser.newPage();
	const cdp = await page.createCDPSession();
	await cdp.send("Browser.setDownloadBehavior", { behavior: "deny" });
	await page.setRequestInterception(true);
	page.on("request", (request) => {
		const reason = refusal(request.url());
		if (reason) {
			blocked.push(`${request.url().slice(0, 120)} (${reason})`);
			request.abort("blockedbyclient");
		} else request.continue();
	});
	await page.goto(target, { waitUntil: "networkidle2", timeout: 30000 });
	const file = join(root, "data/screens", `${new URL(target).hostname}-${Date.now()}.png`);
	await page.screenshot({ path: file, fullPage: true });
	console.log(JSON.stringify({ url: target, title: await page.title(), screenshot: file.slice(root.length + 1), blocked }, null, 2));
} finally {
	await browser.close();
	rmSync(profile, { recursive: true, force: true });
}
