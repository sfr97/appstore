#!/usr/bin/env python3
"""Check upstream registries for new app versions.

For every app in apps/<key>/, resolve the image reference from the newest
version directory's docker-compose.yml, query the registry for its tags, and
compare against the version directories already present locally.

Only Python standard library is used so this runs unchanged on a bare
ubuntu runner.

Usage:
    python3 scripts/check_updates.py --apps apps --out updates.json
    python3 scripts/check_updates.py --apps apps --out updates.json --only dozzle
"""

from __future__ import annotations

import argparse
import json
import os
import re
import sys
import time
import urllib.error
import urllib.request
from pathlib import Path

import yaml

USER_AGENT = "1panel-appstore-updater"
RETRY_STATUS = {408, 425, 429, 500, 502, 503, 504}


def http_get(url: str, headers: dict, timeout: int = 30, attempts: int = 4):
    """urlopen with exponential backoff on the transient failures registries emit.

    GHCR and Docker Hub both answer 429/5xx while they rate-limit or roll a
    namespace; a single retry-free request would make the nightly run flaky.
    """
    last: Exception | None = None
    for attempt in range(1, attempts + 1):
        req = urllib.request.Request(url, headers=headers)
        try:
            return urllib.request.urlopen(req, timeout=timeout)
        except urllib.error.HTTPError as e:
            if e.code not in RETRY_STATUS or attempt == attempts:
                raise
            last = e
        except urllib.error.URLError as e:
            if attempt == attempts:
                raise
            last = e
        time.sleep(min(2 ** attempt, 30))
    raise last  # pragma: no cover

# Tags that float and can never be "a new version" on their own.
FLOATING_TAGS = {"latest", "main", "master", "beta", "dev", "nightly", "edge", "stable", "unstable"}

UPSTREAM_RE = re.compile(r"^\s*#\s*Upstream image:\s*(\S+)\s*$", re.M)

SEMVER_RE = re.compile(r"^v?(\d+(?:\.\d+)*)(?:-(\w.*))?$")

# Pre-release / test-build suffixes. Upstreams routinely publish -rc.0,
# -dev-test-buildN, -alpha, -snapshot etc. Promoting one of those into a "stable"
# app package would ship an unstable build, so they are never auto-adopted.
# 多架构变体（-amd64 / -arm64 ...）不是独立版本，开了预发布之后它们会混进
# 候选里，且字符串比较下 rc.9-arm64 会击败 rc.53，必须单独剔除。
ARCH_RE = re.compile(r"-(?:amd64|arm64|armv6|armv7|386|s390x|ppc64le|riscv64)$")

PRERELEASE_RE = re.compile(
    r"-(?:rc|alpha|beta|pre|preview|dev|snapshot|test|nightly|canary|edge|"
    r"build|ci|dev-test-build)[\w.-]*$",
    re.I,
)


def version_key(tag: str) -> tuple:
    """Sort key that puts higher version numbers last; non-semver sorts lowest."""
    m = SEMVER_RE.match(tag)
    if not m:
        return ((0,), (), -1, ((0,),), tag)  # unknown/floating rank BELOW every numbered dir
    core = [int(x) for x in m.group(1).split(".")]
    while len(core) < 4:
        core.append(0)
    pre = m.group(2)
    if pre is None:
        # A release without a suffix is newer than any pre-release of the same core.
        suffix_rank = 0
        pre_key = ((1,),)
    else:
        # 预发布段按其中的数字比较：rc.53 必须大于 rc.9。
        # 纯字符串比较会把 rc.9 排到 rc.53 前面。
        suffix_rank = -1
        pre_key = ((0,), tuple(int(x) for x in re.findall(r"\d+", pre)), pre)
    return ((1,), tuple(core), suffix_rank, pre_key, tag)


def parse_image(ref: str) -> tuple[str, str]:
    """Split 'registry/repo:tag' into (registry, 'repo:tag')."""
    ref = ref.strip()
    if "@" in ref:  # digests are not updatable by tag
        raise ValueError(f"image is pinned by digest: {ref}")
    # registry is present when the first path segment contains '.' or ':'
    first, _, rest = ref.partition("/")
    if rest and ("." in first or ":" in first or first == "localhost"):
        registry, repo = first, rest
    else:
        registry, repo = "docker.io", ref
    if ":" in repo.rsplit("/", 1)[-1]:
        repo, tag = repo.rsplit(":", 1)
    else:
        tag = "latest"
    return registry, f"{repo}:{tag}"


def docker_token(registry: str, repo: str) -> str | None:
    path = repo.rsplit(":", 1)[0]
    if registry in ("docker.io", "index.docker.io", "registry-1.docker.io"):
        url = f"https://auth.docker.io/token?service=registry.docker.io&scope=repository:{path}:pull"
    else:
        url = f"https://{registry}/token?scope=repository:{path}:pull&service={registry}"
    try:
        with http_get(url, {"User-Agent": USER_AGENT}, timeout=20) as r:
            return json.load(r).get("token")
    except Exception:  # noqa: BLE001
        return None


def fetch_tags(registry: str, repo: str, limit_pages: int = 60) -> list[str]:
    """Fetch ALL tags, following the Link: rel="next" pagination."""
    if registry in ("docker.io", "index.docker.io"):
        api = "https://registry-1.docker.io"
        # 官方镜像在 compose 里写作 mysql:8.4.13，registry 里却是 library/mysql；
        # 少了这个前缀，token 拿到的 scope 与仓库不匹配，tags/list 一律 401。
        if "/" not in repo:
            repo = f"library/{repo}"
    else:
        api = f"https://{registry}"
    token = docker_token(registry, repo)
    headers = {"User-Agent": USER_AGENT, "Accept": "application/json"}
    if token:
        headers["Authorization"] = f"Bearer {token}"

    tags: list[str] = []
    # 每页 1000 条（registry 单页上限）：magpie 这类每天多次构建的仓库有 2 万多 tag，
    # 用默认的 100 条要翻 240 页、还容易被 60 页上限截断，永远看不到最新版本。
    url: str | None = f"{api}/v2/{repo}/tags/list?n=1000"
    pages = 0
    while url and pages < limit_pages:
        try:
            with http_get(url, headers, timeout=25) as r:
                data = json.load(r)
                link = r.headers.get("Link")
        except urllib.error.HTTPError as e:
            if e.code == 404:
                return tags
            raise
        tags.extend(data.get("tags") or [])
        pages += 1
        nxt = None
        if link:
            m = re.search(r'<([^>]+)>;\s*rel="next"', link)
            if m:
                nxt = m.group(1)
                if nxt.startswith("/"):
                    nxt = api + nxt
        url = nxt
    return tags


def version_dirs(app_dir: Path) -> list[str]:
    """Every subdirectory of an app is a version dir; skip files and known extras."""
    out = []
    for child in app_dir.iterdir():
        if not child.is_dir():
            continue
        if child.name in {"scripts", "data", "config", "downloads"}:
            continue
        out.append(child.name)
    return out


def current_image(app_dir: Path) -> tuple[str, str]:
    """Upstream image ref and its version dir, from the newest local version dir.

    Mirrored apps point `image:` at a self-hosted mirror (ghcr.nju.edu.cn/sfr97/dh-*
    or ghcr.io/sfr97/dh-*), which only holds the tags we already mirrored, so
    querying it would look "already current" forever. The real upstream ref lives
    in the `# Upstream image:` line under it.
    """
    dirs = version_dirs(app_dir)
    if not dirs:
        raise ValueError(f"{app_dir.name}: no version directories")
    newest = max(dirs, key=version_key)
    compose = app_dir / newest / "docker-compose.yml"
    text = compose.read_text(encoding="utf-8")
    m = re.search(r"^\s*image:\s*(.+)$", text, re.M)
    if not m:
        raise ValueError(f"{app_dir.name}: no image line in {compose}")
    image = m.group(1).strip().strip('"')
    if image.startswith(("ghcr.io/sfr97/", "ghcr.nju.edu.cn/sfr97/")):
        up = UPSTREAM_RE.search(text)
        if not up:
            raise ValueError(
                f"{app_dir.name}: mirrored to {image} but no '# Upstream image:' line in {compose.name}"
            )
        image = up.group(1).strip()
    # 直连南大的第三方镜像（yetone/magpie 这类未转存的应用）：南大只是 pull 反代，
    # 不提供 /tags/list，拿它的地址去探测永远是失败，必须回到 ghcr.io 原地址。
    if image.startswith("ghcr.nju.edu.cn/"):
        image = "ghcr.io/" + image[len("ghcr.nju.edu.cn/"):]
    return image, newest


def series_alias(tag: str, all_tags: list[str], current_tag: str) -> bool:
    """Detect a moving major-alias tag such as 'v4' when the project actually
    releases numbered versions like v1.5.0.

    Upstream projects commonly publish both `v1.5.0` and a rolling `v4` alias that
    points at whichever line is 'current'. A bare-int tag must not be read as
    "4.0.0", otherwise it always looks newer than v1.5.0 and triggers a bogus bump.
    """
    m = re.fullmatch(r"v?(\d+)", tag)
    if not m:
        return False
    major = m.group(1)
    # If any dotted release exists for this major, the bare tag is an alias.
    for t in all_tags:
        mm = re.fullmatch(rf"v?{major}\.(\d+)(?:\.(\d+))?(?:-\w.*)?", t)
        if mm:
            return True
    # Also treat a bare tag as an alias when the current tag is dotted and the
    # bare number is a different major than current (typical rolling alias).
    cm = re.fullmatch(r"v?(\d+)(?:\.\d+)*(?:-\w.*)?", current_tag)
    return bool(cm and major != cm.group(1))


def suffix_family(tag: str) -> str:
    """版本号后面的变体后缀，只取第一段去掉数字版本。

    '1.38.0-alpine'      -> 'alpine'
    '1.6.22-alpine3.18'  -> 'alpine'
    '1.4.5-i386'         -> 'i386'
    '1.1.16'             -> ''

    上游同一发布常常同时挂 `1.38.0` 和 `1.38.0-alpine`、`1.4.5` 和 `1.4.5-i386`。
    不区分后缀会把「同版本的另一个变体」或「错误架构」当成新版本，所以升级必须留在
    同一个后缀族里（alpine3.18 -> alpine3.19 视为同族）。
    """
    # 预发布后缀（-rc.53 / -beta.2）不算「变体族」，先剥掉再取族，
    # 否则开启预发布的应用会永远被自己的后缀挡住。
    tag = PRERELEASE_RE.sub("", tag)
    m = re.fullmatch(r"v?(\d+(?:\.\d+)*)((?:-[\w.]+)+)", tag)
    if not m:
        return ""
    first = m.group(2).split("-")[1] if len(m.group(2).split("-")) > 1 else ""
    # alpine3.18 -> alpine（去掉点分版本），但 i386 / arm64 这类架构词原样保留
    return re.sub(r"\d+(?:\.\d+)+$", "", first).lower()


def tag_suffix(tag: str) -> str:
    """版本号后面的完整变体后缀，原样返回。

    '19.0-alpine'      -> 'alpine'
    '19.0-alpine3.25'  -> 'alpine3.25'
    '1.6.22-alpine3.18'-> 'alpine3.18'
    '1.1.16'           -> ''
    """
    m = re.fullmatch(r"v?(\d+(?:\.\d+)*)((?:-[\w.]+)+)", PRERELEASE_RE.sub("", tag))
    return (m.group(2) if m else "").lower()


def tag_core(tag: str) -> tuple | None:
    """数值归一后的版本核心：'19' 与 '19.0' 视为同一个版本。"""
    m = re.match(r"v?(\d+(?:\.\d+)*)", tag)
    if not m:
        return None
    parts = [int(x) for x in m.group(1).split(".")]
    while len(parts) > 1 and parts[-1] == 0:
        parts.pop()
    return tuple(parts)


def same_version_restyle(cur_tag: str, cand: str) -> bool:
    """同一版本号只是换个更细的基础镜像标签（19.0-alpine -> 19-alpine3.25）。

    这不是上游发布新版本，而是基础镜像带上了编译器/发行版版本号（alpine3.18 ->
    alpine3.19 同理）。跟着它升级会每隔几周凭空多出一个「新版本」，所以按同版本
    处理、不采用；版本核心变了才允许升级。
    """
    cur_core, cand_core = tag_core(cur_tag), tag_core(cand)
    if not cur_core or cur_core != cand_core:
        return False
    cur_suf, cand_suf = tag_suffix(cur_tag), tag_suffix(cand)
    if not cur_suf or not cand_suf:
        return False
    # 去掉尾部数字后的「基础镜像族」相同，就是同一版本的不同标签写法
    base = lambda s: re.sub(r"\d+(?:\.\d+)*$", "", s)
    return base(cur_suf) == base(cand_suf)


def pick_candidate(tags: list[str], current_tag: str, existing: list[str],
                   allow_prerelease: bool = False) -> str | None:
    """Highest tagged release strictly newer than current and not already present."""
    have = {v.lstrip("v") for v in existing}
    numbered = [t for t in tags if t not in FLOATING_TAGS and SEMVER_RE.match(t)]
    # Never adopt a pre-release/test build as a stable version bump,
    # unless the app explicitly opts in (upstream only ships rc builds).
    if not allow_prerelease:
        numbered = [t for t in numbered if not PRERELEASE_RE.search(t)]
    numbered = [t for t in numbered if not ARCH_RE.search(t)]
    if not numbered:
        return None

    # Restrict to tags shaped like the current version (same number of dotted
    # segments) so a project's aliases/digest-style tags cannot win.
    cur_shape = len(re.fullmatch(r"v?(\d+(?:\.\d+)*)", current_tag).group(1).split(".")) \
        if re.fullmatch(r"v?(\d+(?:\.\d+)*)", current_tag) else 0

    candidates = [t for t in numbered if not series_alias(t, tags, current_tag)]
    if cur_shape:
        candidates = [t for t in candidates
                      if len(re.fullmatch(r"v?(\d+(?:\.\d+)*)(?:-\w.*)?", t).group(1).split(".")) == cur_shape]
    if not candidates:
        return None

    # 升级必须留在同一后缀族：-alpine 的应用不能被无后缀的 1.38.0 顶掉，
    # 无后缀的应用也不能跳到 -i386 / -ffmpeg 这类变体。
    cur_family = suffix_family(current_tag)
    candidates = [t for t in candidates if suffix_family(t) == cur_family]
    # 同版本换更细的基础镜像标签不算升级
    candidates = [t for t in candidates if not same_version_restyle(current_tag, t)]
    if not candidates:
        return None

    best = max(candidates, key=version_key)
    if version_key(best) <= version_key(current_tag):
        return None
    if best.lstrip("v") in have:
        return None
    return best


def same_major_candidate(tags: list[str], current_tag: str, existing: list[str],
                         allow_prerelease: bool = False) -> str | None:
    """当前大版本内的最高补丁，给「上游出了新大版本但没开 allowMajor」的情况兜底。

    没有这个兜底时，pick_candidate 永远返回最高的大版本，应用就被判成 major 并整个停更，
    连自己大版本内的安全补丁都不再跟进（mysql 停在 8.4.13 就是这么来的）。
    """
    m = re.match(r"v?(\d+)", current_tag)
    if not m:
        return None
    prefix = re.compile(rf"^v?{m.group(1)}(?:\.|$)")
    same = [t for t in tags if prefix.match(t)]
    if not same:
        return None
    return pick_candidate(same, current_tag, existing, allow_prerelease=allow_prerelease)


def pick_float_split(tags: list[str], existing: list[str], current_dir: str) -> str | None:
    """A dir pinned to a floating tag (e.g. 'latest') while upstream has started
    publishing versioned tags. Return the highest numbered tag not yet present, or
    None when there is nothing to convert.

    This lets an app that was created before versioned tags existed get split into
    one dir per release automatically, instead of requiring a manual conversion.
    """
    have = {v.lstrip("v") for v in existing}
    numbered = [
        t for t in tags
        if t not in FLOATING_TAGS and SEMVER_RE.match(t) and not PRERELEASE_RE.search(t)
    ]
    if not numbered:
        return None
    # Drop moving major aliases (a bare "4" when "4.21.0" also exists).
    numbered = [t for t in numbered if not series_alias(t, numbered, t)]
    numbered = [t for t in numbered if t.lstrip("v") not in have]
    if not numbered:
        return None
    return max(numbered, key=version_key)


def major_of(tag: str) -> int | None:
    m = re.match(r"v?(\d+)", tag)
    return int(m.group(1)) if m else None


def is_major_jump(current: str, candidate: str) -> bool:
    """True when the candidate crosses a major version.

    Within a major the compose usually only needs the new image tag, which the
    updater can do safely. A new major routinely renames env vars, volumes or
    services, so such a bump is reported for review instead of generated
    blindly (same rule the historical backfill follows).
    """
    a, b = major_of(current), major_of(candidate)
    return a is not None and b is not None and a != b


def app_flags(app_dir: Path) -> dict:
    """应用级开关，写在 apps/<app>/data.yml 的 additionalProperties 里。

    - allowPrerelease: 上游只发 rc/beta 时（如 new-api 的 v1.0.0-rc.X）才允许升到预发布
    - allowMajor:      允许跨大版本（0.x -> 1.x），默认拦下来要求人工确认环境变量变化
    """
    p = app_dir / "data.yml"
    if not p.exists():
        return {}
    try:
        meta = yaml.safe_load(p.read_text(encoding="utf-8")) or {}
    except yaml.YAMLError:
        return {}
    props = (meta.get("additionalProperties") or {})
    out = {}
    if props.get("allowPrerelease"):
        out["allow_prerelease"] = True
    if props.get("allowMajor"):
        out["allow_major"] = True
    return out


def main() -> int:
    ap = argparse.ArgumentParser()
    ap.add_argument("--apps", default="apps")
    ap.add_argument("--out", default="updates.json")
    ap.add_argument("--only", action="append", default=None, help="limit to these app keys")
    ap.add_argument("--exclude", action="append", default=None, help="skip these app keys (private apps)")
    ap.add_argument("--allow-major", action="store_true",
                    help="also generate version dirs for major-version jumps")
    args = ap.parse_args()

    apps_root = Path(args.apps)
    results = []
    for app_dir in sorted(p for p in apps_root.iterdir() if p.is_dir()):
        if args.only and app_dir.name not in args.only:
            continue
        if args.exclude and app_dir.name in args.exclude:
            print(f"{app_dir.name:14} skipped (excluded private app)", flush=True)
            continue
        entry = {"app": app_dir.name, "status": "ok"}
        try:
            image, cur_dir = current_image(app_dir)
            if "@sha256:" in image:
                entry.update(image=image, current_dir=cur_dir, status="pinned",
                             note="pinned by digest; bump manually")
                results.append(entry)
                print(f"{entry['app']:14} {entry['status']:9} digest-pinned", flush=True)
                continue
            registry, repo_tag = parse_image(image)
            repo, cur_tag = repo_tag.rsplit(":", 1)
            entry.update(image=image, registry=registry, repo=repo,
                         current_tag=cur_tag, current_dir=cur_dir)
            flags = app_flags(app_dir)
            entry.update({k: v for k, v in flags.items()})
            if cur_tag in FLOATING_TAGS:
                # The dir is pinned to a floating tag, but upstream may have started
                # publishing versioned tags. If so, promote to a numbered dir.
                existing = version_dirs(app_dir)
                try:
                    tags = fetch_tags(registry, repo)
                    entry["tags_seen"] = len(tags)
                    cand = pick_float_split(tags, existing, cur_dir)
                except Exception as e:  # noqa: BLE001
                    cand = None
                    entry["note"] = f"tag query failed: {type(e).__name__}: {e}"
                if cand:
                    entry["status"] = "update"
                    entry["next_tag"] = cand
                    entry["from_float"] = True
                    entry["note"] = f"floating '{cur_tag}' -> versioned '{cand}'"
                else:
                    entry["status"] = "floating"
                    entry.setdefault("note", f"image tag '{cur_tag}' floats; cannot auto-bump")
            else:
                existing = version_dirs(app_dir)
                tags = fetch_tags(registry, repo)
                entry["tags_seen"] = len(tags)
                cand = pick_candidate(tags, cur_tag, existing,
                                      allow_prerelease=flags.get("allow_prerelease", False))
                if (cand and not (args.allow_major or flags.get("allow_major"))
                        and is_major_jump(cur_tag, cand)):
                    # 大版本没开：先在当前大版本内跟补丁，别让整个应用停更
                    same = same_major_candidate(
                        tags, cur_tag, existing,
                        allow_prerelease=flags.get("allow_prerelease", False))
                    if same:
                        entry["status"] = "update"
                        entry["next_tag"] = same
                        entry["note"] = (f"same-major patch {cur_tag} -> {same}; "
                                         f"major {cand} held for manual review")
                    else:
                        entry["status"] = "major"
                        entry["next_tag"] = cand
                        entry["note"] = (f"major version jump {cur_tag} -> {cand}; review the "
                                         f"compose/env changes, then rerun with --allow-major")
                elif cand:
                    entry["status"] = "update"
                    entry["next_tag"] = cand
                else:
                    entry["status"] = "current"
        except Exception as e:  # noqa: BLE001
            entry["status"] = "error"
            entry["error"] = f"{type(e).__name__}: {e}"
        results.append(entry)
        print(f"{entry['app']:14} {entry['status']:9} "
              f"{entry.get('current_tag','-'):14} -> {entry.get('next_tag','-')}"
              + (f"  [{entry.get('error','')}]" if entry.get("error") else ""), flush=True)

    Path(args.out).write_text(json.dumps(results, indent=2, ensure_ascii=False) + "\n", encoding="utf-8")
    pending = [r for r in results if r["status"] == "update"]
    print(f"\n{len(pending)} app(s) with updates -> {args.out}")
    return 0


if __name__ == "__main__":
    sys.exit(main())
