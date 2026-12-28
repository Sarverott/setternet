// The lab's browser may open the lab's own pages only (OpenSpec change add-browser).
//
// One check, used twice: on the URL asked for, and on every request the page makes while it
// loads (scripts, images, fetches), so a page cannot send the browser anywhere else either.
// Allowed: http and https to localhost, 127.0.0.1, [::1], and names under .lab.internal; no
// user or password in the URL. Everything else is refused: file:, data:, javascript:,
// chrome:, other hosts, and names that merely contain an allowed one.

export const ALLOWED_HOSTS = ["localhost", "127.0.0.1", "[::1]"];
export const ALLOWED_SUFFIX = ".lab.internal";

/** The reason a URL is refused, or null when the lab's browser may open it. */
export function refusal(text) {
	let url;
	try {
		url = new URL(text);
	} catch {
		return "not a URL";
	}
	if (url.protocol !== "http:" && url.protocol !== "https:") return `scheme ${url.protocol} not allowed`;
	if (url.username || url.password) return "no user or password in a URL";
	const host = url.hostname.toLowerCase();
	if (ALLOWED_HOSTS.includes(host)) return null;
	if (host.endsWith(ALLOWED_SUFFIX) && host.length > ALLOWED_SUFFIX.length) return null;
	return `host ${host} is not the lab's`;
}

/** The URL itself, or an error naming why it is refused. */
export function allowed(text) {
	const reason = refusal(text);
	if (reason) throw new Error(`refused: ${reason}`);
	return text;
}
