#!/usr/bin/env python3
"""What an ordinary visitor gets: the live website, its download links, the files.

No credentials are used anywhere. It reads the live site's `release.json`
and download page, and:

* with --expect-site (a checkout of the website commit that was deployed),
  requires the live `index.html` and `release.json` to be exactly that
  commit's â€” a CDN still serving the previous page fails;
* downloads `SHA256SUMS` and every file the release lists, anonymously,
  following redirects only over HTTPS, and requires each file's size and
  SHA-256 to match both `release.json` and `SHA256SUMS`;
* requires every first-install download link on the live page to be one of
  those files, and each platform card to show its minimum OS and warning;
* records the host each download finally came from (installed clients accept
  only the feed's listed package hosts).

    python scripts/verify_public.py --site https://refinix.runs-on.dev/ \\
        [--expect-site <website checkout>] [--keep <new folder>] [--report public.json]

Exit status 0 only when everything matched.
"""

from __future__ import annotations

import argparse
import hashlib
import json
import os
import re
import sys
import tempfile
import time
import urllib.request
from html.parser import HTMLParser
from pathlib import Path
from urllib.parse import urljoin, urlsplit

HEADERS = {"User-Agent": "refinix-public-check", "Cache-Control": "no-cache"}


DOWNLOADS = "https://github.com/prachi-satbhai0741/Refinix/releases/download/"
ASSET_HOSTS = {"github.com", "release-assets.githubusercontent.com"}
PUBLISHED = {"macos-arm64": ("dmg", "zip"), "windows-x64": ("exe",),
             "linux-x64": ("deb",)}
FIRST_INSTALL = {"dmg", "exe", "deb"}


def validate_url(url, hosts):
    parsed = urlsplit(url)
    if (parsed.scheme != "https" or not parsed.hostname or parsed.hostname not in hosts or
            parsed.username is not None or parsed.password is not None or
            parsed.port not in (None, 443)):
        raise ValueError(f"URL outside approved HTTPS hosts: {url}")


class StrictRedirect(urllib.request.HTTPRedirectHandler):
    def __init__(self, hosts):
        self.hosts = hosts

    def redirect_request(self, req, fp, code, msg, headers, newurl):
        validate_url(newurl, self.hosts)
        return super().redirect_request(req, fp, code, msg, headers, newurl)


def open_https(url, hosts, timeout):
    validate_url(url, hosts)
    request = urllib.request.Request(url, headers=HEADERS)
    opener = urllib.request.build_opener(urllib.request.ProxyHandler({}), StrictRedirect(hosts))
    response = opener.open(request, timeout=timeout)
    try:
        validate_url(response.geturl(), hosts)
    except Exception:
        response.close()
        raise
    return response


def fetch(url: str, timeout: float = 60) -> tuple[bytes, str]:
    """Fetch metadata without redirecting off its approved host set."""
    hosts = ASSET_HOSTS if url.startswith(DOWNLOADS) else {urlsplit(url).hostname}
    with open_https(url, hosts, timeout) as response:
        data = response.read(16 * 1024 * 1024 + 1)
        if len(data) > 16 * 1024 * 1024:
            raise ValueError("Metadata exceeds size limit")
        return data, response.geturl()


def download(url: str, target: Path, expected_size: int, expected_digest: str,
             timeout: float = 600) -> tuple[int, str, str]:
    """Stream bounded, verified bytes into an exclusive file in private staging."""
    digest, size = hashlib.sha256(), 0
    with open_https(url, ASSET_HOSTS, timeout) as response:
        with tempfile.NamedTemporaryFile(dir=target.parent, delete=False) as out:
            temp = Path(out.name)
            try:
                for block in iter(lambda: response.read(1024 * 1024), b""):
                    size += len(block)
                    if size > expected_size:
                        raise ValueError("Download exceeds declared size")
                    digest.update(block)
                    out.write(block)
                if size != expected_size or digest.hexdigest() != expected_digest:
                    raise ValueError("Download does not match declared size and SHA-256")
                out.close()
                # No replacement even if the requested name is already a link.
                if os.name == "nt":
                    temp.rename(target)  # Windows rename refuses an existing target.
                else:
                    os.link(temp, target)
            finally:
                out.close()
                temp.unlink(missing_ok=True)
        return size, digest.hexdigest(), response.geturl()


def portable_name(name):
    return (isinstance(name, str) and len(name) <= 255 and
            re.fullmatch(r"[A-Za-z0-9][A-Za-z0-9._-]*", name) and
            not name.endswith(".") and not re.fullmatch(
                r"(?i:CON|PRN|AUX|NUL|COM[0-9]|LPT[0-9])", name.split(".")[0]))


def parse_sums(raw):
    sums = {}
    seen = set()
    for line in raw.decode("utf-8").splitlines():
        if not line.strip() or line.lstrip().startswith("#"):
            continue
        match = re.fullmatch(r"([a-fA-F0-9]{64}) [ *](.+)", line)
        if not match or not portable_name(match[2]) or match[2].casefold() in seen:
            raise ValueError(f"Invalid or duplicate SHA256SUMS record: {line!r}")
        sums[match[2]] = match[1].lower()
        seen.add(match[2].casefold())
    return sums


class DownloadCards(HTMLParser):
    def __init__(self):
        super().__init__()
        self.cards = []
        self.links = []
        self.card = None
        self.field = None

    def handle_starttag(self, tag, attrs):
        attrs = dict(attrs)
        classes = (attrs.get("class") or "").split()
        if tag == "article" and "build" in classes and attrs.get("data-status") == "available":
            self.card = []
            self.cards.append(self.card)
        elif tag == "p" and self.card is not None:
            for field in ("dl-req", "dl-warn"):
                if field in classes:
                    self.card.append([field, ""])
                    self.field = self.card[-1]
        elif tag == "a" and attrs.get("href"):
            self.links.append(attrs["href"])
            if self.card is not None:
                self.card.append(["link", attrs["href"]])

    def handle_data(self, data):
        if self.field is not None:
            self.field[1] += data

    def handle_endtag(self, tag):
        if tag == "p":
            self.field = None
        if tag == "article":
            self.field = self.card = None


def inventory(release):
    version = release["version"]
    if not re.fullmatch(r"\d+\.\d+\.\d+(-(preview|beta)\.\d+)?", version):
        raise ValueError("Invalid release version")
    folder = f"{DOWNLOADS}v{version}/"
    if release["checksums"] != folder + "SHA256SUMS":
        raise ValueError("Checksums do not belong to this release")
    lanes = release["lanes"]
    if set(lanes) != set(PUBLISHED):
        raise ValueError("Release must describe all platform lanes")
    files, first_installs, names = [], [], set()
    for lane, entry in lanes.items():
        items = entry["files"]
        if entry["status"] == "unavailable" and "-preview." in version and not items:
            continue
        if entry["status"] != "available" or sorted(i["format"] for i in items) != sorted(PUBLISHED[lane]):
            raise ValueError(f"Incomplete package inventory for {lane}")
        for item in items:
            name, size, digest = item["name"], item["size"], item["sha256"]
            if (not portable_name(name) or name.casefold() in names or
                    item["url"] != folder + name or not name.endswith("." + item["format"]) or
                    type(size) is not int or size <= 0 or
                    not re.fullmatch(r"[a-f0-9]{64}", digest)):
                raise ValueError(f"Invalid or duplicate package record: {name!r}")
            names.add(name.casefold())
            files.append(item)
            first = item["format"] in FIRST_INSTALL
            if item.get("first_install") is not first:
                raise ValueError(f"Wrong first-install flag for {name}")
            if first:
                if not item.get("minimum_os") or not entry.get("os_warning") or not entry.get("architecture"):
                    raise ValueError(f"Missing install labels for {name}")
                first_installs.append((entry, item))
    if not files or not first_installs:
        raise ValueError("No available first-install packages")
    return files, first_installs


def check(site: str, expect_site: Path | None, keep: Path | None,
          expect_version: str | None = None) -> dict:
    checks = []
    release = {}
    site = site.rstrip("/") + "/"

    def record(name, passed, observed):
        checks.append({"check": name, "passed": bool(passed), "observed": observed})
        print(f"{'PASS' if passed else 'FAIL'}  {name}: {observed}", flush=True)

    def result():
        return {"kind": "public", "site": site, "version": release.get("version"),
                "checks": checks, "passed": bool(checks) and all(c["passed"] for c in checks)}

    try:
        page, _ = fetch(site + "?" + str(int(time.time())))
        raw_release, _ = fetch(urljoin(site, "release.json") + "?" + str(int(time.time())))
        release = json.loads(raw_release)
        if not isinstance(release, dict):
            release = {}
            raise ValueError("Invalid release record")
        if expect_version is not None:
            record("the website offers the requested version", release.get("version") == expect_version,
                   {"expected": expect_version, "observed": release.get("version")})
        if expect_site is not None:
            for name, live in (("index.html", page), ("release.json", raw_release)):
                wanted = (Path(expect_site) / name).read_bytes()
                record(f"the live {name} is the deployed commit's", live == wanted,
                       {"live_sha256": hashlib.sha256(live).hexdigest(),
                        "commit_sha256": hashlib.sha256(wanted).hexdigest()})
        if any(not c["passed"] for c in checks):
            return result()
        files, first_installs = inventory(release)
        if keep is not None and (keep.exists() or keep.is_symlink()):
            raise ValueError("--keep must be a new output directory")
        cards = DownloadCards()
        cards.feed(page.decode("utf-8"))
        for entry, item in first_installs:
            link = ["link", item["url"]]
            matching = [card for card in cards.cards if link in card]
            required = ["dl-req", f"Needs {item['minimum_os']} · {entry['architecture']}"]
            warning = ["dl-warn", entry["os_warning"]]
            valid = (len(matching) == 1 and cards.links.count(item["url"]) == 1 and
                     matching[0].count(link) == 1 and
                     required in matching[0] and warning in matching[0] and
                     matching[0].index(required) < matching[0].index(link) and
                     matching[0].index(warning) < matching[0].index(link))
            record(f"{item['name']}: its card shows minimum OS and warning before download",
                   valid, item["url"])
        allowed_links = {item["url"] for _, item in first_installs} | {release["checksums"]}
        stray = sorted({link for link in cards.links if "/releases/download/" in link
                        and link not in allowed_links})
        record("every download link on the page is a listed release file", not stray, stray)
        if any(not c["passed"] for c in checks):
            return result()
        sums_raw, _ = fetch(release["checksums"])
        sums = parse_sums(sums_raw)
        if sums != {item["name"]: item["sha256"] for item in files}:
            raise ValueError("SHA256SUMS does not match the release package inventory")
        parent = keep.parent.resolve(strict=True) if keep is not None else None
        with tempfile.TemporaryDirectory(prefix="refinix-public-", dir=parent) as scratch:
            staging = Path(scratch) / "packages"
            staging.mkdir()
            for item in files:
                name = item["name"]
                size, digest, final = download(item["url"], staging / name,
                                               item["size"], item["sha256"])
                record(f"{name} downloads anonymously and matches", True,
                       {"size": size, "sha256": digest, "final_host": urlsplit(final).hostname,
                        "in_SHA256SUMS": True})
            if keep is not None:
                destination = parent / keep.name
                if destination.exists() or destination.is_symlink():
                    raise ValueError("--keep destination appeared during verification")
                staging.rename(destination)
    except Exception as exc:
        record("public release verification", False, f"{type(exc).__name__}: {exc}")
    return result()

def main(argv=None) -> int:
    parser = argparse.ArgumentParser(description=__doc__.splitlines()[0])
    parser.add_argument("--site", required=True)
    parser.add_argument("--expect-site", type=Path)
    parser.add_argument("--expect-version")
    parser.add_argument("--keep", type=Path)
    parser.add_argument("--report", type=Path)
    args = parser.parse_args(argv)
    result = check(args.site, args.expect_site, args.keep, args.expect_version)
    if args.report:
        args.report.write_text(json.dumps(result, indent=2) + "\n", encoding="utf-8")
    print("all matched" if result["passed"] else "FAILED")
    return 0 if result["passed"] else 1


if __name__ == "__main__":
    raise SystemExit(main())
