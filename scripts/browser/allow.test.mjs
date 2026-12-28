// node --test scripts/browser/: the red team against the browser's allow-list.
import assert from "node:assert/strict";
import { test } from "node:test";
import { allowed, refusal } from "./allow.mjs";

test("the lab's own pages are allowed", () => {
	for (const url of ["http://localhost:8080/", "http://127.0.0.1/x", "http://[::1]:8750/v1/health", "https://git.lab.internal/", "https://a.b.lab.internal/c?d"]) {
		assert.equal(refusal(url), null, url);
	}
});

test("everything else is refused (red team)", () => {
	const hostile = [
		"file:///etc/shadow", "data:text/html,<script>alert(1)</script>", "javascript:alert(1)", "chrome://settings",
		"about:blank", "ftp://127.0.0.1/", "https://example.com/", "http://169.254.169.254/latest/meta-data/",
		"http://127.0.0.1.evil.example/", "http://lab.internal/", "http://lab.internal.evil.example/",
		"http://evillab.internal.example/", "http://user:pass@127.0.0.1/", "http://127.0.0.1@evil.example/",
		"view-source:http://127.0.0.1/", "blob:http://127.0.0.1/x", "ws://127.0.0.1/", "", "not a url",
		"http://0.0.0.0/", "http://192.168.150.2/",
	];
	for (const url of hostile) {
		assert.notEqual(refusal(url), null, url);
		assert.throws(() => allowed(url), /refused/);
	}
});
