import importlib.util
import io
import json
import sqlite3
import subprocess
import sys
import tarfile
import tempfile
import unittest
from pathlib import Path
from unittest.mock import patch


def load(name):
    spec = importlib.util.spec_from_file_location(name, Path(__file__).with_name(name + ".py"))
    module = importlib.util.module_from_spec(spec)
    spec.loader.exec_module(module)
    return module


evidence = load("production-evidence")


def archive_at(path, files):
    with tarfile.open(path, "w:gz") as archive:
        for name, data in files.items():
            entry = tarfile.TarInfo(name)
            entry.size = len(data)
            archive.addfile(entry, io.BytesIO(data))


class ProductionTest(unittest.TestCase):
    def test_readonly_marker_dedup_and_identity(self):
        markers = load("production-markers")
        with tempfile.TemporaryDirectory() as tmp:
            root = Path(tmp)
            for version in ("v1", "v2"):
                kit = root / "home" / "worker" / ("tb21-opencode-kit-" + version)
                task = kit / "tasks" / "domain" / "fixture-task"
                (task / "tests").mkdir(parents=True)
                (task / "environment").mkdir()
                (task / "instruction.md").touch()
                (task / "task.toml").touch()
                stamp = kit / "evidence" / task.name / "DELIVERABLE.json"
                stamp.parent.mkdir(parents=True)
                stamp.write_text(json.dumps(dict(semantic_sha256="x", task_dir=str(task))))
                bad = task.parent / "incomplete"
                bad.mkdir()
                (bad / "task.toml").touch()
            result = markers.snapshot(root / "home", root / "data", root / "opt")
            self.assertEqual(result["sources"], 2)
            self.assertEqual(len(result["drafts"]), 1)
            self.assertRegex(result["drafts"][0], r"^[0-9a-f]{32}$")
            self.assertEqual(result["stamps"], result["drafts"])
            self.assertNotIn("fixture-task", json.dumps(result))

    def test_batch_counts_and_archive(self):
        with tempfile.TemporaryDirectory() as tmp:
            root = Path(tmp)
            folder = root / "project" / "alpha.aborted-20261117" / "eval"
            folder.mkdir(parents=True)
            plan = [dict(benchmark="TBS", task="one", name=job) for job in ("arm-a", "arm-b")]
            (folder / "schedule.json").write_text(json.dumps(plan))
            (folder / "status.json").write_text('{"started_at":"2026-11-17","updated_at":"2026-11-18"}')
            for row in plan:
                job = folder / "jobs" / row["name"]
                job.mkdir(parents=True)
                (job / "result.json").write_text(json.dumps(dict(stats=dict(
                    n_running_trials=0, n_errored_trials=0, n_completed_trials=1
                ), n_total_trials=1, finished_at="2026-11-17T17:05:00Z")))
            batch, = evidence.production_snapshot(dict(date="2026-11-18"), root, [])["batches"]
            self.assertTrue(batch["archived"])
            self.assertEqual(batch["counts"]["finished"], 2)
            self.assertEqual(len(batch["tasks"]), 1)
            self.assertEqual(batch["evaluated"], batch["tasks"])



if __name__ == "__main__":
    unittest.main()
