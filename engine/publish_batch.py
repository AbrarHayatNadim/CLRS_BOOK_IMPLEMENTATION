"""Render and publish finished algorithm folders.

    python engine/publish_batch.py ch06_heapsort ch06_priority_queue ... [--push "message"]

For each folder: check (tests + trace), stills, video, slides, README, page.
Then rebuild the catalogue and hub, and optionally commit and push both repos.
"""
import argparse
import subprocess
import sys
import time
from pathlib import Path

REPO = Path(__file__).resolve().parents[1]
SITE = REPO.parent / "abrarhayatnadim.github.io"


def run(cmd, cwd=REPO):
    print("$", cmd, flush=True)
    r = subprocess.run(cmd, cwd=cwd, shell=True)
    if r.returncode:
        raise SystemExit(f"failed: {cmd}")


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("folders", nargs="+")
    ap.add_argument("--push")
    a = ap.parse_args()
    for f in a.folders:
        t = time.time()
        run(f"{sys.executable} engine/make.py all algorithms/{f} --site {SITE}")
        print(f"== {f} done in {time.time() - t:.0f}s", flush=True)
    run(f"{sys.executable} catalog/build_catalog.py")
    run(f"{sys.executable} engine/build_hub.py --site {SITE}")
    if a.push:
        sync = "git fetch -q --depth=50 origin main && git rebase -q origin/main && git -c push.negotiate=true push"
        run(f'git add -A && git commit -qm "{a.push}" && {sync}')
        run(f'git add -A && git commit -qm "CLRS: {a.push}" && {sync}', cwd=SITE)


if __name__ == "__main__":
    main()
