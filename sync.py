"""Refresh G3 releases. Requires Python 3.10+, Git, curl and authenticated gh."""
import hashlib
import json
import os
import re
import subprocess
import zipfile
from pathlib import Path

repo = "phicomm-io/iotcloud-community-firmware"
screen_repo = "phicomm-io/iotcloud-bry88bba15g-screenmcu"
base = "https://github.com/" + repo
cache = Path(os.getenv("G3_CACHE", "downloads/cache"))
cache.mkdir(parents=True, exist_ok=True)
fw = Path("firmware")


def api(path, *args):
    return subprocess.check_output(["gh", "api", "repos/" + repo + "/" + path, *args])


def pages(kind):
    return [r for page in json.loads(api(kind + "?per_page=100", "--paginate", "--slurp")) for r in page]


def write(p, data):
    p.parent.mkdir(parents=True, exist_ok=True)
    p.write_bytes(data if isinstance(data, bytes) else data.encode())


def snapshot(directory, project, commit):
    dest = Path("upstream", directory)
    marker = dest / ".archive-commit"
    if marker.exists() and marker.read_text().strip() == commit:
        return
    path = cache / (commit + ".zip")
    if not zipfile.is_zipfile(path):
        subprocess.run(["curl", "-fsSL", "--retry", "3", "-o", path,
                        f"https://codeload.github.com/{project}/zip/{commit}"], check=True)
    seen = set()
    with zipfile.ZipFile(path) as z:
        if z.comment.decode() != commit:
            raise ValueError("Wrong source commit")
        for entry in z.infolist():
            name = entry.filename.partition("/")[2]
            if not name or entry.is_dir():
                continue
            if directory == "main-docs" and not re.fullmatch(
                r"docs/public/(daikin-g3-[\w-]+|flash-prep|stock-backups|open-source-components|firmware-update)\.md", name):
                continue
            if name.startswith((".github/", "docs/public/assets/firmware/", "docs/public/assets/tools/")) or name.endswith((".exe", ".msi")):
                continue
            p = dest / name
            if not p.resolve().is_relative_to(dest.resolve()) or ".git" in p.parts:
                raise ValueError(name)
            data = z.read(entry)
            if p.exists() and p.name in ("LICENSE", "NOTICE.md") and p.read_bytes() != data:
                raise ValueError(f"Review upstream license changes: {p}")
            write(p, data)
            p.chmod(0o755 if entry.external_attr >> 16 & 0o111 else 0o644)
            seen.add(p)
    if not seen:
        raise ValueError("No matching sources")
    for p in dest.rglob("*"):
        if p.is_file() and p not in seen:
            p.unlink()
    write(marker, commit + "\n")


tags = {t["name"]: t["commit"]["sha"] for t in pages("tags")}
index = json.loads((fw / "index.json").read_bytes())
for release in pages("releases"):
    tag = release["tag_name"]
    if release["draft"] or not re.fullmatch(r"[\w-][\w.-]*", tag):
        continue
    assets = []
    for a in release["assets"]:
        n = a["name"]
        if not re.search("bry88bba15g|daikin.g3", n, re.I):
            continue
        if not re.fullmatch(r"[\w.-]+", n) or not re.fullmatch("sha256:[a-f0-9]{64}", a["digest"] or ""):
            raise ValueError(f"Check asset: {tag}/{n}")
        assets.append(dict(name=n, size=a["size"], sha256=a["digest"][7:], url=a["browser_download_url"]))
    if not assets:
        continue
    if tag in index:
        old = {a["name"]: a["sha256"] for a in index[tag]["assets"]}
        if old != {a["name"]: a["sha256"] for a in assets} or tags[tag] != index[tag]["esp"]:
            raise ValueError(f"Review changed historical release: {tag}")
        continue
    commit = tags[tag]
    lock = json.loads(api("contents/screen-release.lock.json?ref=" + commit, "-H", "Accept: application/vnd.github.raw+json"))
    folder = fw / tag
    sums, mirror = [], []
    for a in assets:
        name, digest = a["name"], a["sha256"]
        line = digest + "  " + name + "\n"
        sums.append(line)
        if not re.fullmatch(r"daikin_BRY88BBA15G\.(all\.bin|ota\.bin\.(raw|signed)|latest\.(json|msgpack))|daikin_G3_(migration\.tar\.gz|screen\.bin|recovery\.bin|zh32\.iotfnt)|(budget|manifest)-daikin-g3\.json|SHA256SUMS-daikin-g3", name):
            continue
        path = cache / digest
        if not path.exists():
            subprocess.run(["curl", "-fsSL", "--retry", "3", "-o", path, a["url"]], check=True)
        data = path.read_bytes()
        if len(data) != a["size"] or hashlib.sha256(data).hexdigest() != digest:
            raise ValueError(name)
        write(folder / name, data)
        mirror.append(line)
    write(folder / "SHA256SUMS", "".join(sums))
    write(folder / "MIRROR.sha256", "".join(mirror))
    screen = lock["commit"]
    lines = [f"# 大金 G3 · {tag}", "",
             f"[发布说明]({release['html_url']}) · [ESP32 源码]({base}/tree/{commit}) · [屏幕源码](https://github.com/{screen_repo}/tree/{screen}) · [安装](../../FLASH.md) · [校验](SHA256SUMS)",
             "", "|上游附件|字节|SHA-256|", "|---|---:|---|"]
    lines += [f"|[{a['name']}]({a['url']})|{a['size']}|{a['sha256']}|" for a in assets]
    write(folder / "README.md", "\n".join(lines) + "\n")
    index[tag] = dict(published=release["published_at"], release=release["html_url"], esp=commit, screen=screen, assets=assets)

index = dict(sorted(index.items(), key=lambda item: item[1]["published"], reverse=True))
latest = next(iter(index))
main = json.loads(api("commits/main"))["sha"]
snapshot("beta", repo, index[latest]["esp"])
snapshot("screen", screen_repo, index[latest]["screen"])
snapshot("main-docs", repo, main)
write(fw / "index.json", json.dumps(index, ensure_ascii=False, indent=2) + "\n")
rows = (fw / "README.md").read_text(encoding="utf8").splitlines()[:6]
for tag, r in index.items():
    def links(options):
        return " · ".join(f"[{label}]({a['url']})" for suffix, label in options
                          for a in r["assets"] if a["name"].endswith(suffix))
    normal = links([("15G.all.bin", "串口"), (".ota.bin.signed", "网页")])
    mi = links([("home.all.bin", "串口"), ("home.signed.bin", "网页"), (".zip", "压缩包")])
    screen = links([("_screen.bin", "应用")])
    rows.append(f"|[{tag}]({tag}/)|{r['published'][:10]}|{normal}|{mi}|{screen}|{len(r['assets'])}|")
rows += ["", "## 只有源码或没有 G3 附件的标签", ""]
rows += [f"- [{t}]({base}/tree/{h})" for t,h in tags.items() if t not in index]
write(fw / "README.md", "\n".join(rows) + "\n")
total = sum(len(r["assets"]) for r in index.values())
count = sum(len((fw / tag / "MIRROR.sha256").read_text().splitlines()) for tag in index)
stable = next(t for t in index if re.fullmatch(r"v\d+\.\d+\.\d+", t))
write(Path("SYNC.md"), f"""# 同步记录

最近发布 [{latest}](firmware/{latest}/) · 最近稳定版 [{stable}](firmware/{stable}/) · [全部版本](firmware/)

共 {len(index)} 批、{total} 项附件。Git 内镜像 {count} 项，另有 {total-count} 项保留原始链接与摘要。

- [ESP32 源码]({base}/tree/{index[latest]['esp']}) · {index[latest]['esp']}
- [屏幕源码](https://github.com/{screen_repo}/tree/{index[latest]['screen']}) · {index[latest]['screen']}
- [主分支文档](upstream/main-docs/docs/public/) · [源提交]({base}/tree/{main})
""")
