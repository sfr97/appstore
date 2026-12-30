#!/usr/bin/env python3
"""Apply the updates found by check_updates.py.

For each entry with status == "update":
  1. copy the current version dir to a NEW version dir
  2. rewrite the image tag in the new compose (the app's own image under every
     registry, including a commented China-mirror fallback line)
  3. keep the version-level data.yml as copied: it only holds install-form
     fields, which do not change between releases
  4. enforce the retention window: keep at most N version dirs per app,
     deleting the OLDEST numbered dirs when the count exceeds N

Retention policy (KEEP_VERSIONS, default 15):
  - Only *numbered* version dirs count toward the window. Floating dirs
    ("latest", "beta") and digest-pinned dirs ("sha-xxxx") are never deleted,
    because they are the only installable entry for apps whose upstream
    publishes no versioned tags.
  - Dirs are ordered by semantic version, so "0.10.0" sorts above "0.9.0".
    Deleting by directory-name string order would remove the wrong one.

Usage:
    python3 scripts/apply_updates.py --apps apps --updates updates.json [--only dozzle]
"""

from __future__ import annotations

import argparse
import json
import re
import shutil
import sys
from pathlib import Path

import yaml

# Files inside a version dir that are runtime state, not package content.
SKIP_COPY = {"data", "config", "downloads"}

# How many numbered version dirs to keep per app. The 16th newest evicts the oldest.
KEEP_VERSIONS = 15

# Directories that are never evicted regardless of the window.
PINNED_PATTERNS = (
    re.compile(r"^sha-[0-9a-f]{4,}$", re.I),  # digest-pinned dirs: sha16b1ce3, sha-bad6edf
    re.compile(r"^(latest|beta|main|master|nightly|edge|stable|unstable)$", re.I),
)


def is_pinned_dir(name: str) -> bool:
    return any(p.match(name) for p in PINNED_PATTERNS)


def version_sort_key(name: str) -> tuple:
    """Numeric-aware sort key so 0.10.0 > 0.9.0; unnumbered dirs rank lowest.

    预发布段必须参与比较，否则 1.0.0-rc.49 / rc.50 / rc.53 的 core 全相同，
    保留窗口会随机把最新的 rc 当成最老的删掉。这里按段内数字比，且无后缀的
    正式版高于同 core 的任何预发布。
    """
    m = re.match(r"v?(\d+(?:\.\d+)*)(?:-(.+))?$", name)
    if not m:
        return ((-1,), (), (), name)
    core = [int(x) for x in m.group(1).split(".")]
    pre = m.group(2)
    if pre is None:
        pre_key = ((1,), ())
    else:
        pre_key = ((0,), tuple(int(x) for x in re.findall(r"\d+", pre)), pre)
    return ((0,), tuple(core), pre_key, name)


def prune_old_versions(app_dir: Path, keep: int = KEEP_VERSIONS) -> list[str]:
    """Delete the oldest numbered version dirs so at most `keep` remain.

    Returns the names of the removed directories.
    """
    numbered = [
        d for d in app_dir.iterdir()
        if d.is_dir() and not is_pinned_dir(d.name) and re.match(r"v?\d", d.name)
    ]
    if len(numbered) <= keep:
        return []

    numbered.sort(key=lambda d: version_sort_key(d.name))
    doomed = numbered[: len(numbered) - keep]
    removed = []
    for d in doomed:
        shutil.rmtree(d, ignore_errors=True)
        removed.append(d.name)
    return removed



def copy_version_dir(src: Path, dst: Path) -> None:
    dst.mkdir(parents=True, exist_ok=True)
    for child in src.iterdir():
        if not child.is_dir():
            shutil.copy2(child, dst / child.name)
            continue
        if child.name in SKIP_COPY:
            # recreate the empty placeholder dirs instead of copying user data
            (dst / child.name).mkdir(parents=True, exist_ok=True)
            keep = child / ".gitkeep"
            if keep.is_file():
                (dst / child.name / ".gitkeep").touch()
            continue
        shutil.copytree(child, dst / child.name, dirs_exist_ok=True)


def update_repos(app_dir: Path) -> set[str]:
    """Extra image repositories to retag, declared in root data.yml.

    Multi-service apps can ship several images from the same release (for
    example a proxy plus its management UI). `additionalProperties.updateRepos`
    lists those repositories so a version bump moves all of them together.
    Parsed with plain string matching to keep the updater dependency-free.
    """
    data_path = app_dir / "data.yml"
    if not data_path.exists():
        return set()
    repos: set[str] = set()
    in_block = False
    for line in data_path.read_text(encoding="utf-8").splitlines():
        if re.match(r"^\s+updateRepos:\s*$", line):
            in_block = True
            continue
        if not in_block:
            continue
        item = re.match(r"^\s+-\s+(.+?)\s*$", line)
        if item:
            repos.add(item.group(1).strip().strip("'\""))
        elif line.strip():
            break
    return repos


def retag_compose(compose: Path, new_tag: str, extra_repos: set[str] | None = None) -> list[str]:
    """Point every service that runs the app's own image at `new_tag`.

    A package may list the same repository under several registries, e.g. the
    upstream `ghcr.io/owner/app:v1.2.3` plus a commented China-mirror fallback
    (`# image: ghcr.nju.edu.cn/owner/app:v1.2.3`) or an active mirror line. All
    of those must move together, otherwise a new version dir would still deploy
    the old build through the mirror.

    Repositories named in `additionalProperties.updateRepos` are treated as
    part of the same release too. Other secondary service images (redis,
    kvrocks, ...) are left untouched: they are infrastructure, not the app's
    release.
    """
    text = compose.read_text(encoding="utf-8")

    def repo_key(ref: str) -> str:
        """Repository path with the registry host and the tag/digest stripped."""
        ref = ref.strip().strip('"\'')
        head, _, tail = ref.partition("/")
        if tail and ("." in head or ":" in head or head == "localhost"):
            ref = tail
        if "@" in ref:
            ref = ref.split("@", 1)[0]
        last = ref.rsplit("/", 1)[-1]
        if ":" in last:
            ref = ref[: ref.rfind(":")]
        return ref

    line_re = re.compile(r"^(\s*)(#\s*)?image:[ \t]*(.+?)[ \t]*$", re.M)
    matches = list(line_re.finditer(text))
    if not matches:
        raise ValueError(f"no image line in {compose}")

    active = [m for m in matches if not m.group(2)]
    if not active:
        raise ValueError(f"every image line is commented out in {compose}")
    primary_key = repo_key(active[0].group(3))
    if "@" in active[0].group(3):
        raise ValueError(f"image uses a digest: {active[0].group(3)}")
    owned = {primary_key} | (extra_repos or set())

    changed: list[str] = []
    # rewrite from the back so earlier spans stay valid
    for m in reversed(matches):
        ref = m.group(3).strip()
        if "@" in ref or repo_key(ref) not in owned:
            continue
        last = ref.rsplit("/", 1)[-1]
        base = ref[: ref.rfind(":")] if ":" in last else ref
        new_ref = f"{base}:{new_tag}"
        if new_ref == ref:
            continue
        text = text[: m.start(3)] + new_ref + text[m.end(3) :]
        changed.append(("" if not m.group(2) else "# ") + f"image: {new_ref}")

    # Keep the "# Upstream image:" note in step with the tag. The version checker
    # reads that note to find the real upstream repo, so a stale tag there would
    # make the next run compare against the wrong version.
    old_tag = active[0].group(3).strip().rsplit("/", 1)[-1]
    if ":" in old_tag:
        old_tag = old_tag.rsplit(":", 1)[-1]
    up_re = re.compile(r"^(\s*#\s*Upstream image:\s*\S+):(\S+)[ \t]*$", re.M)

    def up_sub(m: re.Match) -> str:
        return f"{m.group(1)}:{new_tag}" if m.group(2) == old_tag else m.group(0)

    text = up_re.sub(up_sub, text)

    if not changed:
        raise ValueError(f"image tag already {new_tag} in {compose}")
    compose.write_text(text, encoding="utf-8")
    return changed


def main() -> int:
    ap = argparse.ArgumentParser()
    ap.add_argument("--apps", default="apps")
    ap.add_argument("--updates", default="updates.json")
    ap.add_argument("--only", action="append", default=None)
    ap.add_argument("--candidates", default=None,
                    help="只处理此候选清单里列出的应用（镜像已就绪的子集）")
    ap.add_argument("--keep", type=int, default=KEEP_VERSIONS,
                    help="number of numbered version dirs to keep per app (default 15)")
    args = ap.parse_args()

    apps_root = Path(args.apps)
    updates = json.loads(Path(args.updates).read_text(encoding="utf-8"))
    applied = []
    allowed = None
    if args.candidates:
        allowed = {x["app"] for x in json.loads(Path(args.candidates).read_text(encoding="utf-8"))}

    for u in updates:
        if u.get("status") != "update":
            continue
        key = u["app"]
        if args.only and key not in args.only:
            continue
        if allowed is not None and key not in allowed:
            continue
        new_tag = u["next_tag"]
        new_dir_name = new_tag.lstrip("v") if new_tag.startswith("v") else new_tag
        app_dir = apps_root / key
        src_dir = app_dir / u["current_dir"]
        dst_dir = app_dir / new_dir_name
        if dst_dir.exists():
            print(f"{key}: {new_dir_name} already exists, skipping", flush=True)
            continue
        copy_version_dir(src_dir, dst_dir)
        try:
            refs = retag_compose(dst_dir / "docker-compose.yml", new_tag, update_repos(app_dir))
        except ValueError as e:
            print(f"{key}: cannot retag {dst_dir}: {e}; skipping", flush=True)
            shutil.rmtree(dst_dir, ignore_errors=True)
            continue
        print(f"{key}: {u['current_dir']} -> {new_dir_name}  ({', '.join(refs)})", flush=True)
        applied.append({"app": key, "version": new_dir_name, "image": refs[0]})

        keep = args.keep
        meta = app_dir / "data.yml"
        if meta.exists():
            try:
                props = ((yaml.safe_load(meta.read_text(encoding="utf-8")) or {})
                         .get("additionalProperties") or {})
                # 应用级保留窗口：上游发版很密的应用（如 new-api 的 rc 线）可以单独放宽。
                if isinstance(props.get("keepVersions"), int) and props["keepVersions"] > 0:
                    keep = props["keepVersions"]
            except yaml.YAMLError:
                pass
        removed = prune_old_versions(app_dir, keep=keep)
        if removed:
            print(f"{key}: evicted oldest beyond {keep}: {', '.join(removed)}", flush=True)

    print(f"\napplied {len(applied)} new version dir(s)")
    return 0


if __name__ == "__main__":
    sys.exit(main())
