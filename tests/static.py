"""Offline checks of everything Git publishes. Standard library only: python3 tests/static.py"""
import html
import re
import struct
import subprocess
from html.parser import HTMLParser
from pathlib import Path
from urllib.parse import unquote, urljoin, urlsplit

root = Path(__file__).resolve().parents[1]
base = "https://enrzh.github.io/hAiity/"
pages = {"index.html": "en", "de/index.html": "de",
         "privacy.html": "de", "en/privacy.html": "en"}
translations = {"index.html": "de/index.html", "de/index.html": "index.html",
                "privacy.html": "en/privacy.html", "en/privacy.html": "privacy.html"}
contact = "support@aiity.de"
void = {"area", "base", "br", "col", "embed", "hr", "img", "input", "link",
        "meta", "source", "track", "wbr"}
errors = []


def check(ok, message):
    if not ok:
        errors.append(message)


def public_url(name):
    return base + re.sub(r"(^|/)index\.html$", r"\1", name)


class Page(HTMLParser):
    def __init__(self, name):
        super().__init__()
        self.name, self.stack, self.tags, self.title = name, [], [], ""
        self.feed((root / name).read_text(encoding="utf-8"))
        self.close()
        check(not self.stack, f"{name}: unclosed {self.stack}")

    def handle_starttag(self, tag, attrs):
        check(len(attrs) == len(dict(attrs)), f"{self.name}:{self.getpos()[0]}: repeated attribute")
        self.tags.append((tag, dict(attrs)))
        if tag not in void:
            self.stack.append(tag)

    def handle_startendtag(self, tag, attrs):
        self.tags.append((tag, dict(attrs)))

    def handle_endtag(self, tag):
        if self.stack and self.stack[-1] == tag:
            self.stack.pop()
        else:
            check(False, f"{self.name}:{self.getpos()[0]}: unexpected </{tag}>")

    def handle_data(self, data):
        if self.stack and self.stack[-1] == "title":
            self.title += data

    def all(self, tag, **want):
        return [a for t, a in self.tags if t == tag and all(a.get(k) == v for k, v in want.items())]


def check_contact(files):
    """The only address allowed on our domain is the support address, in any encoding."""
    address = re.compile(r"[\w.+-]+@(?:[\w-]+\.)*aiity\.de", re.I)
    # Built from parts so that this file does not publish what it forbids.
    private = "enrico" + "@"
    for name in files:
        data = (root / name).read_bytes()
        # Latin-1 maps every byte, so it also covers images and fonts.
        texts = [data.decode("latin-1"), data.decode("utf-8", "ignore")]
        for codec in ("utf-16-le", "utf-16-be"):
            texts += [data.decode(codec, "ignore"), data[1:].decode(codec, "ignore")]
        for text in texts:
            for form in (text, html.unescape(text), unquote(text), unquote(html.unescape(text))):
                check(private not in form.lower(), f"{name}: private address")
                for found in address.findall(form):
                    check(found.lower() == contact, f"{name}: address other than {contact}")


def check_head(page):
    name = page.name
    check(page.all("html", lang=pages[name]), f"{name}: wrong or missing lang")
    check(page.title.strip(), f"{name}: no title")
    for key in ("description", "viewport", "color-scheme"):
        found = page.all("meta", name=key)
        check(len(found) == 1 and found[0].get("content"), f"{name}: meta {key}")
    check([a["href"] for a in page.all("link", rel="canonical")] == [public_url(name)],
          f"{name}: canonical")
    other = translations[name]
    english = name if pages[name] == "en" else other
    want = {pages[name]: public_url(name), pages[other]: public_url(other),
            "x-default": public_url(english)}
    check({a["hreflang"]: a["href"] for a in page.all("link", rel="alternate")} == want,
          f"{name}: hreflang alternates")


def check_body(page):
    name = page.name
    ids = [a["id"] for _, a in page.tags if "id" in a]
    check(len(ids) == len(set(ids)), f"{name}: duplicate id")
    check(len(page.all("h1")) == 1 and len(page.all("main")) == 1, f"{name}: needs one h1 and one main")
    for nav in page.all("nav"):
        check(nav.get("aria-label"), f"{name}: nav without a label")
    for _, attrs in page.tags:
        for ref in (attrs.get("aria-labelledby") or "").split():
            check(ref in ids, f"{name}: aria-labelledby {ref}")
    for img in page.all("img"):
        check(img.get("alt") is not None, f"{name}: img without alt")
        src = root / urljoin(name, img["src"])
        if src.is_file() and "screenshots/" in img["src"]:
            size = struct.unpack(">II", src.read_bytes()[16:24])
            check(size == (int(img.get("width", 0)), int(img.get("height", 0))),
                  f"{name}: {img['src']} is {size}")
    check(not page.all("script") and not page.all("iframe"), f"{name}: script or iframe")


def check_links(parsed, files):
    count = 0
    for name, page in parsed.items():
        for tag, attrs in page.tags:
            own = tag in ("img", "source") or (
                tag == "link" and attrs.get("rel") not in ("canonical", "alternate"))
            links = [attrs[k] for k in ("href", "src") if k in attrs]
            if tag == "meta" and attrs.get("property") in ("og:image", "og:url"):
                links.append(attrs["content"])
            for link in links:
                count += 1
                if link.startswith("mailto:"):
                    check(link == "mailto:" + contact, f"{name}: mailto")
                    continue
                url = urljoin(public_url(name), link)
                check(url.startswith("https://"), f"{name}: {link} is not https")
                if not url.startswith(base):
                    check(not own, f"{name}: external resource {link}")
                    continue
                parts = urlsplit(url)
                target = unquote(parts.path[len(urlsplit(base).path):])
                if not target or target.endswith("/"):
                    target += "index.html"
                check(target in files, f"{name}: broken link {link}")
                if parts.fragment:
                    check(target in parsed and any(a.get("id") == parts.fragment
                                                   for _, a in parsed[target].tags),
                          f"{name}: missing target {link}")
    return count


files = [f for f in subprocess.run(
    ["git", "ls-files", "-z", "--cached", "--others", "--exclude-standard"],
    cwd=root, check=True, stdout=subprocess.PIPE).stdout.decode("utf-8").split("\0") if f]
check({f for f in files if f.endswith(".html")} == set(pages), "page list does not match the repository")
check_contact(files)
parsed = {name: Page(name) for name in pages}
for item in parsed.values():
    check_head(item)
    check_body(item)
links = check_links(parsed, files)
css = (root / "site.css").read_text(encoding="utf-8")
check(css.count("{") == css.count("}"), "site.css: unbalanced braces")
check("@import" not in css, "site.css: @import")
for ref in re.findall(r"url\(['\"]?([^'\")]+)", css):
    check(ref in files, f"site.css: missing or external {ref}")
if errors:
    raise SystemExit("\n".join(dict.fromkeys(errors)))
print(f"{len(files)} files, {len(parsed)} pages, {links} links passed")
