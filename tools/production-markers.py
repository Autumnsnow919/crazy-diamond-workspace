"""Fixed read-only production evidence for the management agent. Emit opaque IDs only."""
import hashlib
import json
from pathlib import Path


def snapshot(home=Path("/home"), data=Path("/data"), opt=Path("/opt")):
    drafts, stamps = set(), set()
    sources = 0
    incomplete = False
    kits = set(home.glob("*/tb21-opencode-kit*")) | set(home.glob("*/tbsci-opencode-kit"))
    for kit in sorted(kits):
        tasks = kit / "tasks"
        if kit.parent.is_symlink() or kit.is_symlink() or tasks.is_symlink() or not tasks.is_dir():
            continue
        sources += 1
        for spec in tasks.glob("*/*/task.toml"):
            task = spec.parent
            if not spec.is_file() or any(x.is_symlink() for x in (spec,task,task.parent)):
                continue
            instruction, tests, environment = (task / name for name in ("instruction.md", "tests", "environment"))
            if any(p.is_symlink() for p in (instruction, tests, environment)):
                continue
            if not (instruction.is_file() and tests.is_dir() and environment.is_dir()):
                continue
            task_id = hashlib.sha256((("tb21" if kit.name.startswith("tb21") else "tbsci") + "/" + task.name).encode()).hexdigest()[:32]
            drafts.add(task_id)
            stamp = kit / "evidence" / task.name / "DELIVERABLE.json"
            if (not any(p.is_symlink() for p in (stamp, stamp.parent, stamp.parent.parent))
                    and stamp.is_file() and stamp.stat().st_size < 2_000_000):
                try:
                    meta = json.loads(stamp.read_text())
                    if meta.get("semantic_sha256") and Path(meta.get("task_dir") or "").name == task.name:
                        stamps.add(task_id)
                except (OSError, ValueError, AttributeError, TypeError):
                    incomplete = True
    # These pipelines have a separate concept of an author slot. Never count a slot as a task.
    workspaces = sum(1 for status in data.glob("tb21-*/authors/author-*/status.json") if status.is_file())
    workspaces += sum(1 for status in opt.glob("tb21-*/tasks/*/author-state.json") if status.is_file())
    limit = 180
    return dict(version=1, sources=sources, workspaces=workspaces,
                drafts=sorted(drafts)[:limit], stamps=sorted(stamps)[:limit],
                incomplete=incomplete or len(drafts)>limit or len(stamps)>limit)


if __name__ == "__main__":
    print(json.dumps(snapshot(), separators=(",", ":")))
