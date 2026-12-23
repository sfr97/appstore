#!/usr/bin/env python3
"""把「下一版本」要用的镜像地址提前写进 extra-mirrors.txt，让 docker-mirror 先转存。

背景：mirror.txt 由 apps 里的 compose 扫描生成，所以在应用新版本目录落地之前，
清单里不会有新 tag。若希望「镜像先就绪、应用后引用」，必须先按 candidates.json
把新 tag 写进持久清单 extra-mirrors.txt，再重新生成 mirror.txt。

用法:
    python3 scripts/prefetch_mirrors.py --apps apps --candidates candidates.json \
        --extra extra-mirrors.txt [--dry-run]
"""

from __future__ import annotations

import argparse
import json
import re
from pathlib import Path

IMAGE_RE = re.compile(r"^[ \t]*#?[ \t]*image:[ \t]*(\S+)[ \t]*$", re.M)
UPSTREAM_RE = re.compile(r"^[ \t]*#[ \t]*Upstream image:[ \t]*(\S+)[ \t]*$", re.M)


def split_ref(ref: str) -> tuple[str, str] | tuple[None, None]:
    """'repo:tag' / 'registry/repo:tag' -> (base, tag)；digest 引用返回 (None, None)。"""
    if "@" in ref:
        return None, None
    base, sep, tag = ref.rpartition(":")
    if not sep or "/" in tag:
        return ref, "latest"
    return base, tag


def main() -> int:
    ap = argparse.ArgumentParser()
    ap.add_argument("--apps", default="apps")
    ap.add_argument("--candidates", default="candidates.json")
    ap.add_argument("--extra", default="extra-mirrors.txt")
    ap.add_argument("--dry-run", action="store_true")
    args = ap.parse_args()

    cand_path = Path(args.candidates)
    if not cand_path.exists():
        print(f"{cand_path} 不存在，跳过预取")
        return 0

    cands = json.loads(cand_path.read_text(encoding="utf-8"))
    if not cands:
        print("无候选更新，跳过预取")
        return 0

    extra_path = Path(args.extra)
    existing = extra_path.read_text(encoding="utf-8") if extra_path.exists() else ""
    have = {
        line.split("#")[0].strip()
        for line in existing.splitlines()
        if line.split("#")[0].strip() and "|" in line.split("#")[0]
    }

    added: list[str] = []
    skipped: list[str] = []
    for c in cands:
        app, cur, tag = c["app"], c["current_dir"], c["next_tag"]
        compose = Path(args.apps) / app / cur / "docker-compose.yml"
        if not compose.exists():
            skipped.append(f"{app}: 找不到 {compose}")
            continue
        text = compose.read_text(encoding="utf-8")
        m_img, m_up = IMAGE_RE.search(text), UPSTREAM_RE.search(text)
        if not m_img or not m_up:
            skipped.append(f"{app}: compose 缺少 image 或 Upstream 注释")
            continue
        src_base, _ = split_ref(m_up.group(1))
        dst_base, _ = split_ref(m_img.group(1))
        if not src_base or not dst_base or "/dh-" not in dst_base:
            skipped.append(f"{app}: 非 dh- 镜像或引用无法解析")
            continue
        dst = dst_base.rsplit("/", 1)[-1]
        row = f"{src_base}:{tag}|{dst}:{tag}"
        if row in have:
            skipped.append(f"{app}: 已在清单（{tag}）")
            continue
        have.add(row)
        added.append(row)

    if added:
        block = "\n# prefetch (应用新版本发布前预转存)\n" + "\n".join(added) + "\n"
        if args.dry_run:
            print(f"[dry-run] 将追加 {len(added)} 行：")
            for r in added:
                print("  " + r)
        else:
            extra_path.write_text(existing.rstrip("\n") + "\n" + block, encoding="utf-8")
            print(f"已追加 {len(added)} 行到 {extra_path}")
            for r in added:
                print("  " + r)
    else:
        print("没有需要预取的新镜像")

    for s in skipped:
        print("  skip: " + s)
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
