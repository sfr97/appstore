#!/usr/bin/env python3
"""应用新版本前，确认它要引用的镜像已经真实存在于 ghcr（vja 南大代理才算通）。

appstore 只是「声明」镜像地址，并不校验镜像是否已转存。若 docker-mirror 那轮
失败或还没跑完，直接把 compose 指到新 tag 就会出现「装上却拉不到」。本脚本
把镜像不可用的候选剔除，让这轮更新跳过它，等下一轮镜像就绪后再补。

用法:
    python3 scripts/validate_mirrors.py --apps apps --candidates candidates.json \
        [--registry https://ghcr.nju.edu.cn] [--out candidates.json]
"""

from __future__ import annotations

import argparse
import concurrent.futures
import json
import re
import urllib.error
import urllib.request
from pathlib import Path

IMAGE_RE = re.compile(r"^[ \t]*#?[ \t]*image:[ \t]*(\S+)[ \t]*$", re.M)
ACCEPT = (
    "application/vnd.oci.image.manifest.v1+json, "
    "application/vnd.oci.image.index.v1+json, "
    "application/vnd.docker.distribution.manifest.v2+json, "
    "application/vnd.docker.distribution.manifest.list.v2+json"
)


def probe(url: str) -> int | str:
    req = urllib.request.Request(url, method="GET", headers={"Accept": ACCEPT})
    try:
        with urllib.request.urlopen(req, timeout=25) as r:
            return r.status
    except urllib.error.HTTPError as e:
        return e.code
    except Exception as e:  # noqa: BLE001
        return type(e).__name__


def main() -> int:
    ap = argparse.ArgumentParser()
    ap.add_argument("--apps", default="apps")
    ap.add_argument("--candidates", default="candidates.json")
    ap.add_argument("--registry", default="https://ghcr.nju.edu.cn")
    ap.add_argument("--out", default="candidates.json")
    args = ap.parse_args()

    cands = json.loads(Path(args.candidates).read_text(encoding="utf-8"))
    if not cands:
        print("无候选，直接通过")
        return 0

    jobs = []
    for c in cands:
        compose = Path(args.apps) / c["app"] / c["current_dir"] / "docker-compose.yml"
        if not compose.exists():
            jobs.append((c, None))
            continue
        m = IMAGE_RE.search(compose.read_text(encoding="utf-8"))
        if not m:
            jobs.append((c, None))
            continue
        ref = m.group(1)
        base = ref.rsplit(":", 1)[0]
        repo = base.split("/", 1)[-1] if base.count("/") >= 2 else base
        url = f"{args.registry}/v2/{repo}/manifests/{c['next_tag']}"
        jobs.append((c, url))

    def run(job):
        c, url = job
        if url is None:
            return c, "SKIP_NO_COMPOSE"
        return c, probe(url)

    with concurrent.futures.ThreadPoolExecutor(max_workers=6) as ex:
        results = list(ex.map(run, jobs))

    ok, rejected = [], []
    for c, status in results:
        if status == 200:
            ok.append(c)
        else:
            rejected.append((c["app"], c["next_tag"], status))

    if rejected:
        print("以下候选的镜像尚不可拉，本轮跳过：")
        for app, tag, st in rejected:
            print(f"  {app} {tag} -> {st}")
    print(f"通过 {len(ok)} / 共 {len(results)}")

    Path(args.out).write_text(
        json.dumps(ok, indent=2, ensure_ascii=False) + "\n", encoding="utf-8"
    )
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
