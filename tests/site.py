"""Run with python tests/site.py (Playwright and system Chromium)."""
import os
from pathlib import Path
from urllib.parse import urlsplit

from playwright.sync_api import sync_playwright

root = Path(__file__).resolve().parents[1]
origin = "http://site.test/"
assets = {"index.html", "de/index.html", "privacy.html", "en/privacy.html",
          "site.css", "geologica-latin.woff2", "apple-touch-icon.png"}
assets.update(p.relative_to(root).as_posix() for p in (root / "screenshots").glob("*.png"))


def local(route):
    path = route.request.url.removeprefix(origin)
    if path in assets:
        route.fulfill(path=root / path)
    else:
        route.abort()


pages = ("index.html", "de/index.html", "privacy.html", "en/privacy.html")
viewports = ((320, 568), (331, 640), (344, 640), (360, 640),
             (375, 812), (390, 844), (768, 1024), (1440, 900))
errors = []
with sync_playwright() as pw:
    browser = pw.chromium.launch(
        executable_path=os.environ.get("CHROMIUM", "/usr/bin/chromium"),
        chromium_sandbox=True,
    )
    for name in pages:
        for width, height in viewports:
            page = browser.new_page(viewport=dict(width=width, height=height),
                                    is_mobile=width < 500, service_workers="block")
            page.route("**/*", local)
            page.goto(origin + name)
            page.evaluate("document.fonts.ready")
            issues = page.evaluate("""expectedWidth => {
                const issues = [];
                // Mobile browsers can expand innerWidth to fit overflowing content.
                if (document.documentElement.scrollWidth > expectedWidth)
                    issues.push('horizontal overflow');
                const doc = document.querySelector('.doc');
                if (doc) {
                    const title = doc.querySelector('h1');
                    const bar = document.querySelector('.bar');
                    for (const edge of ['left', 'right']) {
                        const inset = parseFloat(getComputedStyle(bar)['padding-' + edge]);
                        const expected = bar.getBoundingClientRect()[edge] +
                            (edge === 'left' ? inset : -inset);
                        if (Math.abs(title.getBoundingClientRect()[edge] - expected) > 1)
                            issues.push(edge + ' document margin');
                    }
                    if (title.scrollWidth > title.clientWidth)
                        issues.push('title overflow');
                }
                return issues;
            }""", width)
            if name == "de/index.html":
                n_y, dot_y, rows = page.locator("#hero-title").evaluate("""title => {
                    const text = title.firstChild;
                    const dot = text.data.length - 1;
                    if (!text.data.endsWith("Gewohnheiten."))
                        throw new Error("Missing Gewohnheiten.");
                    const range = document.createRange();
                    function y(index) {
                        range.setStart(text, index);
                        range.setEnd(text, index + 1);
                        return range.getBoundingClientRect().top;
                    }
                    const nY = y(dot - 1), dotY = y(dot);
                    range.selectNodeContents(title);
                    const rows = new Set([...range.getClientRects()]
                        .filter(rect => rect.width > 0).map(rect => Math.round(rect.top)));
                    return [nY, dotY, rows.size];
                }""")
                if abs(n_y - dot_y) > 1:
                    issues.append(f"detached period after Gewohnheiten (y={n_y}, {dot_y})")
                if width == 1440 and rows > 3:
                    issues.append(f"German hero title occupies {rows} text rows")
            if name == "de/index.html" and width == 1440:
                lines = page.locator("#hero-title").evaluate("""title =>
                    Math.round(title.getBoundingClientRect().height /
                               parseFloat(getComputedStyle(title).lineHeight))
                """)
                if lines > 3:
                    issues.append(f"German hero title wraps to {lines} lines")
            for selector, attr in (('link[rel=icon]', 'href'), ('.brand img', 'src')):
                for url in page.locator(selector).evaluate_all(
                        "(nodes, key) => nodes.map(n => n[key])", attr):
                    if (root / urlsplit(url).path.lstrip('/')).stat().st_size > 8192:
                        issues.append(selector + " exceeds 8 KiB")
            if issues:
                errors.append(f"{name} {width}: {', '.join(issues)}")
            page.close()
    browser.close()
if errors:
    raise SystemExit("\n".join(errors))
print(f"{len(pages) * len(viewports)} layouts passed")
