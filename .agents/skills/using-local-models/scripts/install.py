#!/usr/bin/env python3
"""Install this skill bundle without overwriting existing skills."""
import argparse
import filecmp
import shutil
import sys
import time
from pathlib import Path

ROOT = Path(__file__).resolve().parent.parent


def files(root):
    return {
        p.relative_to(root)
        for p in root.rglob("*")
        if p.is_file() and "__pycache__" not in p.parts
    }


def same(a, b):
    if b.is_symlink() or not b.is_dir():
        return False
    fa, fb = files(a), files(b)
    return fa == fb and all(filecmp.cmp(a / p, b / p, shallow=False) for p in fa)


def main():
    parser = argparse.ArgumentParser(description="安装本地模型技能包")
    parser.add_argument("--dest", action="append", help="技能根目录，可重复；默认 ~/.agents/skills")
    parser.add_argument("--dry-run", action="store_true")
    parser.add_argument("--update", action="store_true", help="备份已有目录后更新")
    args = parser.parse_args()
    dests = args.dest or [str(Path.home() / ".agents" / "skills")]
    targets = [Path(d).expanduser().absolute() / ROOT.name for d in dests]

    # Check every destination before changing any of them.
    for target in targets:
        if target.resolve() == ROOT:
            continue
        if target.exists() or target.is_symlink():
            if same(ROOT, target):
                continue
            if not args.update:
                print(f"已存在不同内容: {target}。使用 --update 可先备份再更新。", file=sys.stderr)
                return 1
        if ROOT in target.resolve().parents:
            print(f"安装目录不能位于源技能目录内: {target}", file=sys.stderr)
            return 1

    for target in targets:
        if target.resolve() == ROOT or ((target.exists() or target.is_symlink()) and same(ROOT, target)):
            print(f"已是相同版本: {target}")
            continue
        if args.dry_run:
            print(f"将安装到: {target}")
            continue
        target.parent.mkdir(parents=True, exist_ok=True)
        backup = None
        if target.exists() or target.is_symlink():
            backup_root = Path.home() / ".local" / "share" / "local-ai-skill-backups"
            backup_root.mkdir(parents=True, exist_ok=True)
            backup = backup_root / f"{ROOT.name}-{time.time_ns()}"
            shutil.move(str(target), str(backup))
            print(f"已备份: {backup}")
        try:
            shutil.copytree(ROOT, target, ignore=shutil.ignore_patterns("__pycache__"))
        except OSError:
            if target.exists():
                shutil.rmtree(target)
            if backup is not None:
                shutil.move(str(backup), str(target))
            raise
        print(f"已安装: {target}")
    return 0


if __name__ == "__main__":
    sys.exit(main())
