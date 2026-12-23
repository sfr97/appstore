#!/usr/bin/env python3
"""从 apps/*/*/docker-compose.yml 生成 docker-mirror 仓的 mirror.txt。

规则与仓库现状一致：只有被搬到 ghcr.io/sfr97/dh-* 的镜像才需要转存，本来就
在 ghcr.io 的应用不在清单里。主 image 行默认走南大镜像，ghcr.io 作为备选注释：

    image: ghcr.nju.edu.cn/sfr97/dh-pixhelf:0.4.1
    # Nanjing University mirror (ghcr.nju.edu.cn) — fastest inside mainland China.
    # Swap the line above for the line below if the mirror is unreachable.
    # image: ghcr.io/sfr97/dh-pixhelf:0.4.1
    # Upstream image: eureka6688/pixhelf:0.4.1

提供 --repo 时直接把结果推回 docker-mirror 仓（需要 GITHUB_TOKEN）；
内容没变化就不提交，避免空跑。
"""
from __future__ import annotations

import argparse
import os
import pathlib
import re
import shutil
import subprocess
import sys
import tempfile

HEADER = """# 1Panel appstore 用到的 Docker Hub 镜像 → 转存到 ghcr.io/sfr97
# 本文件由 appstore 流水线的 scripts/sync_mirror_list.py 自动生成，不要手改
# 要增删镜像，改 apps/<应用>/<版本>/docker-compose.yml 里的 image 与 Upstream 注释
# 格式：源镜像（裸 Docker Hub 名，不带域名） | 目标镜像（ghcr.io/sfr97/ 之后的部分）
# 源为 Docker Hub 官方名，Actions 上先直连 docker.io，失败自动回退 docker.m.daocloud.io
"""

IMAGE_RE = re.compile(r"^\s*image:\s*(?:ghcr\.io|ghcr\.nju\.edu\.cn)/sfr97/(dh-[a-z0-9-]+):(\S+)\s*$")
UPSTREAM_RE = re.compile(r"^\s*#\s*Upstream image:\s*(\S+)\s*$")
# 目录名排序会把 1.10.0 排到 1.9.0 前面，这里按版本段做自然排序
VER_RE = re.compile(r"\d+")


def verkey(name: str):
    return [int(p) if p.isdigit() else p for p in VER_RE.split(name)]


def collect(apps_dir: pathlib.Path) -> list[tuple[str, list[tuple[str, str]]]]:
    groups: dict[str, list[tuple[str, str]]] = {}
    seen: set[str] = set()
    for f in sorted(apps_dir.glob("*/*/docker-compose.yml"), key=lambda p: (p.parts[-3], verkey(p.parts[-2]))):
        app = f.parts[-3]
        lines = f.read_text(encoding="utf-8").splitlines()
        for i, line in enumerate(lines):
            m = IMAGE_RE.match(line)
            if not m:
                continue
            dst, tag = m.group(1), m.group(2)
            upstream = None
            for nxt in lines[i + 1 : i + 7]:
                u = UPSTREAM_RE.match(nxt)
                if u:
                    upstream = u.group(1)
                    break
            if not upstream:
                print(
                    f"::warning file={f}::image 行下面缺少 `# Upstream image: <ns>/<repo>:<tag>` 注释，"
                    f"跳过 {dst}:{tag}",
                    file=sys.stderr,
                )
                continue
            key = f"{dst}:{tag}"
            if key in seen:
                continue
            seen.add(key)
            groups.setdefault(app, []).append((upstream, key))
    return sorted(groups.items(), key=lambda kv: kv[0])


def render(groups, extra_body: str = "") -> str:
    """按目标镜像去重：apps/ 自动扫描的行优先，extra-mirrors.txt 只补缺失的。"""
    seen: set[str] = set()
    out = [HEADER]
    for app, rows in groups:
        block = [f"\n# {app}"]
        for src, dst in rows:
            if dst in seen:
                continue
            seen.add(dst)
            block.append(f"{src}|{dst}")
        if len(block) > 1:
            out.extend(block)
    if extra_body.strip():
        out.append("")
        for line in extra_body.strip().splitlines():
            s = line.strip()
            if "|" in s and not s.startswith("#"):
                _, dst = s.split("|", 1)
                if dst.strip() in seen:
                    continue
                seen.add(dst.strip())
            out.append(line)
    return "\n".join(out).rstrip() + "\n"


def read_extra(path: pathlib.Path) -> str:
    """人工维护的补充清单（1Panel 官方应用镜像），取第一个空行之后的内容。"""
    if not path.exists():
        return ""
    raw = path.read_text(encoding="utf-8")
    parts = raw.split("\n\n", 1)
    return parts[1] if len(parts) == 2 else ""


def push(text: str, repo: str, token: str, message: str) -> int:
    tmp = tempfile.mkdtemp(prefix="mirror-")
    try:
        url = f"https://x-access-token:{token}@{repo}.git"
        run = lambda *a, **k: subprocess.run(a, cwd=tmp, check=True, text=True,
                                            capture_output=True, **k)
        run("git", "clone", "--depth", "1", url, ".")
        target = pathlib.Path(tmp) / "mirror.txt"
        old = target.read_text(encoding="utf-8") if target.exists() else ""
        if old.strip() == text.strip():
            print("mirror.txt 无变化，跳过推送")
            return 0
        target.write_text(text, encoding="utf-8")
        added = [l for l in text.splitlines() if l.startswith(("docker.io", "library/")) or ("|" in l)]
        run("git", "config", "user.name", "cnb-bot")
        run("git", "config", "user.email", "cnb-bot@cnb.cool")
        run("git", "add", "mirror.txt")
        run("git", "commit", "-m", message)
        run("git", "push", "origin", "HEAD:main")
        print(f"已推送 mirror.txt，{len([a for a in added if '|' in a])} 行")
        return 0
    except subprocess.CalledProcessError as exc:
        print(f"::error::推送 mirror.txt 失败：{exc.stderr or exc}", file=sys.stderr)
        return 1
    finally:
        shutil.rmtree(tmp, ignore_errors=True)


def main() -> int:
    ap = argparse.ArgumentParser()
    ap.add_argument("--apps", default="apps")
    ap.add_argument("--extra", default="extra-mirrors.txt", help="人工维护的补充镜像清单")
    ap.add_argument("--out", default="mirror.txt")
    ap.add_argument("--repo", default="", help="如 github.com/sfr97/docker-mirror")
    ap.add_argument("--token-env", default="GITHUB_TOKEN")
    ap.add_argument("--message", default="chore: 按 appstore 现状刷新镜像清单")
    args = ap.parse_args()

    groups = collect(pathlib.Path(args.apps))
    extra_body = read_extra(pathlib.Path(args.extra))
    text = render(groups, extra_body)
    pathlib.Path(args.out).write_text(text, encoding="utf-8")
    total = sum(len(rows) for _, rows in groups)
    extra_n = len([l for l in extra_body.splitlines() if "|" in l and not l.strip().startswith("#")])
    print(f"生成 {args.out}：{len(groups)} 个应用、{total} 个镜像 tag，补充清单 {extra_n} 个")

    if not args.repo:
        return 0
    token = os.environ.get(args.token_env, "").strip()
    if not token:
        print(f"::warning::没有 {args.token_env}，只生成不推送")
        return 0
    return push(text, args.repo, token, args.message)


if __name__ == "__main__":
    sys.exit(main())
