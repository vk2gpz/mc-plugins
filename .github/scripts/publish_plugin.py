#!/usr/bin/env python3
"""Copy a plugin release (README + jar, never source code) into this repository.

Run from the root of a mc-plugins checkout:

    publish_plugin.py <owner/plugin-repo> <tag> [plugin-name]

GH_TOKEN must be able to read the plugin repo. The script
  * writes <Plugin>/README.md (the plugin's README at that tag, with a download line on top),
  * copies the images and licence/text files the README links to, and unlinks anything else
    relative (source files are never copied),
  * writes <Plugin>/release.json and refreshes the plugin table in the root README.md,
  * downloads the release's jar(s) into ./dist and writes ./dist/notes.md, ./dist/release.env
for the workflow to create the release <Plugin>-<version>.

It also copies each jar to ./dist/latest/<name with the version replaced by "latest">, e.g.
<Plugin>-latest.jar, for the fixed release <Plugin>-latest. release.env says LATEST=true only
when this is not a prerelease and its version is not older than the one published before, so
https://github.com/vk2gpz/mc-plugins/releases/download/<Plugin>-latest/<Plugin>-latest.jar always
serves the newest stable jar.
"""
import json
import os
import pathlib
import posixpath
import re
import shutil
import subprocess
import sys
import urllib.parse

OWNER_REPO = os.environ.get("GITHUB_REPOSITORY_MC", "vk2gpz/mc-plugins")
COPY_EXT = {".png", ".jpg", ".jpeg", ".gif", ".svg", ".webp", ".ico", ".md", ".txt"}
COPY_NAMES = {"LICENSE", "LICENCE", "NOTICE", "COPYING"}
EXCLUDE_JAR = re.compile(r"-(sources|javadoc)\.jar$")
START, END = "<!-- plugins:start -->", "<!-- plugins:end -->"


def gh(*args, check=True):
    r = subprocess.run(["gh", *args], capture_output=True)
    if check and r.returncode:
        sys.exit(f"gh {' '.join(args)} failed: {r.stderr.decode()}")
    return r


def raw(src, path, ref):
    q = urllib.parse.quote(path)
    r = gh("api", f"repos/{src}/contents/{q}?ref={urllib.parse.quote(ref)}",
           "-H", "Accept: application/vnd.github.raw", check=False)
    return r.stdout if r.returncode == 0 else None


def copyable(path):
    p = pathlib.PurePosixPath(path)
    return p.suffix.lower() in COPY_EXT or p.name.split(".")[0].upper() in COPY_NAMES


def process_links(text, src, tag, dest):
    """Copy linked images/licence files; unlink any other relative link."""
    def target(url):
        if re.match(r"^([a-z][a-z0-9+.-]*:|#|/|//)", url, re.I):
            return None  # absolute, anchor, mailto, ...
        path = urllib.parse.unquote(url.split("#")[0].split("?")[0])
        path = posixpath.normpath(path)
        return None if path.startswith("..") or path == "." else path

    copied = {}

    def fetch(path):
        if path not in copied:
            data = raw(src, path, tag) if copyable(path) else None
            if data is not None:
                out = dest / path
                out.parent.mkdir(parents=True, exist_ok=True)
                out.write_bytes(data)
            copied[path] = data is not None
        return copied[path]

    # Markdown images and links: ![alt](url "title") / [text](url)
    md_link = re.compile(r"(!?)\[((?:[^\[\]]|\[[^\]]*\])*)\]\(\s*<?([^)\s>]+)>?(\s+\"[^\"]*\")?\s*\)")

    def md(m):
        bang, url = m.group(1), m.group(3)
        label = md_link.sub(md, m.group(2))  # e.g. an image inside a link
        path = target(url)
        if path is None or fetch(path):
            s, e = m.start(2) - m.start(), m.end(2) - m.start()
            return m.group(0)[:s] + label + m.group(0)[e:]
        return "" if bang else label

    text = md_link.sub(md, text)

    # HTML src/href attributes
    def html(m):
        path = target(m.group(2))
        if path is None or fetch(path):
            return m.group(0)
        return f'{m.group(1)}="#"'

    text = re.sub(r'\b(src|href)="([^"]+)"', html, text)
    return text


def version_key(v):
    """Sort key for versions such as 6.1.0, 6.1.0-SNAPSHOT, 7.10.2."""
    return [(0, int(x), "") if x.isdigit() else (1, 0, x) for x in re.split(r"[.\-+]", v)]


def latest_url(plugin, jar_name):
    return f"https://github.com/{OWNER_REPO}/releases/download/{plugin}-latest/{jar_name}"


def update_index(root):
    rows = []
    for meta in sorted(root.glob("*/release.json"), key=lambda p: p.parent.name.lower()):
        d = json.loads(meta.read_text())
        name = meta.parent.name
        rel = f"https://github.com/{OWNER_REPO}/releases/tag/{d['release_tag']}"
        jar = d.get("latest_jars", [f"{name}-latest.jar"])[0]
        rows.append(f"| [{name}]({urllib.parse.quote(name)}/) | [{d['version']}]({rel}) "
                    f"| [{jar}]({latest_url(name, jar)}) | {d['date']} |")
    table = "\n".join(["| Plugin | Latest | Always-latest jar | Released |",
                        "|---|---|---|---|", *rows])
    readme = root / "README.md"
    text = readme.read_text()
    if START in text and END in text:
        text = re.sub(re.escape(START) + ".*?" + re.escape(END),
                      lambda _: f"{START}\n{table}\n{END}", text, flags=re.S)
    else:
        text = text.rstrip() + f"\n\n## Plugins\n\n{START}\n{table}\n{END}\n"
    readme.write_text(text)


def main():
    if len(sys.argv) < 3:
        sys.exit(__doc__)
    src, tag = sys.argv[1], sys.argv[2]
    plugin = sys.argv[3] if len(sys.argv) > 3 and sys.argv[3] else src.split("/")[1]
    # Paid plugins must never be published here (public jar). plugin-publisher marks them in
    # .github/publish.yml with "paid: true"; the default branch is what counts.
    cfg = raw(src, ".github/publish.yml", "HEAD")
    if cfg and re.search(rb"^paid:\s*true\b", cfg, re.M):
        sys.exit(f"REFUSED: {src} is a paid plugin (.github/publish.yml: paid: true); "
                 "paid plugins are never published to mc-plugins.")
    if not re.fullmatch(r"[A-Za-z0-9._-]+", plugin):
        sys.exit(f"bad plugin name {plugin!r}")
    version = re.sub(r"^[vV]", "", tag)
    release_tag = f"{plugin}-{version}"
    root = pathlib.Path.cwd()

    info = json.loads(gh("release", "view", tag, "-R", src,
                         "--json", "name,body,isPrerelease,publishedAt").stdout)

    # Jar(s) from the plugin's release.
    dist = root / "dist"
    shutil.rmtree(dist, ignore_errors=True)
    gh("release", "download", tag, "-R", src, "-p", "*.jar", "-D", str(dist))
    for j in dist.glob("*.jar"):
        if EXCLUDE_JAR.search(j.name):
            j.unlink()
    jars = sorted(dist.glob("*.jar"))
    if not jars:
        sys.exit(f"release {tag} of {src} has no plugin jar attached")

    # Copies named <...>-latest.jar for the fixed release <Plugin>-latest.
    latest_dir = dist / "latest"
    latest_dir.mkdir()
    latest_jars = []
    for j in jars:
        name = j.name.replace(version, "latest") if version in j.name else f"{j.stem}-latest.jar"
        shutil.copy2(j, latest_dir / name)
        latest_jars.append(name)

    # Update <Plugin>-latest only for a stable release not older than the last one published.
    dest = root / plugin
    prev = dest / "release.json"
    prev_version = json.loads(prev.read_text()).get("version") if prev.exists() else None
    is_latest = not info["isPrerelease"] and (
        prev_version is None or version_key(version) >= version_key(prev_version))
    if not is_latest:
        print(f"{version} is older than {prev_version} or a prerelease: {plugin}-latest unchanged")

    # Plugin folder: README (+ linked assets) and release.json. Rebuilt from scratch each time.
    shutil.rmtree(dest, ignore_errors=True)
    dest.mkdir()
    # README at the tag; if the tag predates the README, use the default branch's README.
    readme, ref = None, tag
    for ref in (tag, None):
        q = f"?ref={urllib.parse.quote(ref)}" if ref else ""
        r = gh("api", f"repos/{src}/readme{q}", "-H", "Accept: application/vnd.github.raw", check=False)
        if r.returncode == 0:
            readme = r.stdout.decode()
            break
    if readme is None:
        readme, ref = f"# {plugin}\n\n{info['body'] or ''}\n", tag
    elif ref is None:
        ref = json.loads(gh("api", f"repos/{src}").stdout)["default_branch"]
        print(f"No README at {tag}: using the one on {ref}")
    readme = process_links(readme, src, ref, dest)
    base = f"https://github.com/{OWNER_REPO}/releases"
    banner = (f"> **Download:** [{plugin} {version}]({base}/tag/{release_tag}) · "
              f"[always-latest jar]({latest_url(plugin, latest_jars[0])}) · "
              f"[all versions]({base}?q={urllib.parse.quote(plugin + '-')}&expanded=true)\n\n")
    (dest / "README.md").write_text(banner + readme)
    (dest / "release.json").write_text(json.dumps({
        "version": version, "release_tag": release_tag,
        "date": (info.get("publishedAt") or "")[:10],
        "jars": [j.name for j in jars], "latest_jars": latest_jars}, indent=2) + "\n")
    update_index(root)

    (dist / "notes.md").write_text(info["body"] or f"{plugin} {version}")
    (dist / "release.env").write_text(
        f"PLUGIN={plugin}\nVERSION={version}\nRELEASE_TAG={release_tag}\n"
        f"PRERELEASE={'true' if info['isPrerelease'] else 'false'}\n"
        f"LATEST={'true' if is_latest else 'false'}\n")
    print(f"Prepared {release_tag}: {', '.join(j.name for j in jars)}")


if __name__ == "__main__":
    main()
