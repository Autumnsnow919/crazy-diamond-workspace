"""Read artifacts from supported authoring kits and Harbor batch runners. No task contents leave the host."""
import base64
import hashlib
import json
import os
import re
import subprocess
import sys
from datetime import datetime, timedelta, timezone
from pathlib import Path

SHANGHAI = timezone(timedelta(hours=8))


def evidence_day(value):
    if not isinstance(value, str):
        return None
    try:
        dt = datetime.fromisoformat(value.replace("Z", "+00:00"))
        return (dt if dt.tzinfo else dt.replace(tzinfo=SHANGHAI)).astimezone(SHANGHAI).date().isoformat()
    except ValueError:
        return None


def task_key(benchmark, task):
    return hashlib.sha256((benchmark.lower() + ":" + task).encode()).hexdigest()


def production_snapshot(request, root=Path("/data/tb"), kits=None):
    batch = request.get("batch", "")
    benchmark = request.get("benchmark", "")
    day = request.get("date", "")
    result = dict(batches=[], kits=0, accepted=[], warnings=0)
    # The schedule is authoritative for the denominator. Different evaluation arms reuse the same task.
    schedules = set(root.glob("*/*/eval/schedule.json")) | set(root.glob("*/eval/schedule.json"))
    for schedule in sorted(schedules):
        name = schedule.parent.parent.name
        if batch and name != batch:
            continue
        try:
            plan = json.loads(schedule.read_text())
            status = json.loads((schedule.parent / "status.json").read_text())
            if not isinstance(plan, list) or not isinstance(status, dict):
                raise ValueError()
            # For dated reports include jobs active across midnight. Attribute finished trials to finish day.
            start, updated = evidence_day(status.get("started_at")), evidence_day(status.get("updated_at"))
            if day and start and updated and not start <= day <= updated:
                continue
            totals = dict(planned=0, recorded=0, complete=0, running=0, errors=0, finished=0, closed_jobs=0)
            tasks, finished_tasks, all_arms = set(), {}, {}
            for row in plan:
                bench, task, job = row["benchmark"].upper(), row["task"], row["name"]
                if benchmark and bench != benchmark:
                    continue
                if not isinstance(task,str) or not re.fullmatch(r"[\w.-]+",job) or job in (".",".."):
                    raise ValueError()
                tid = task_key(bench, task)
                tasks.add(tid)
                all_arms.setdefault(tid,set()).add(job)
                totals["planned"] += 1
                file = schedule.parent / "jobs" / job / "result.json"
                if not file.exists():
                    continue
                doc = json.loads(file.read_text())
                stats = doc["stats"]
                totals["recorded"] += 1
                totals["running"] += int(stats["n_running_trials"])
                totals["errors"] += int(stats["n_errored_trials"])
                totals["complete"] += int(stats["n_completed_trials"])
                if doc.get("finished_at"):
                    totals["closed_jobs"] += 1
                    if not day or evidence_day(doc["finished_at"]) == day:
                        totals["finished"] += 1
                    if int(stats["n_completed_trials"]) == int(doc["n_total_trials"]) > 0 and not stats["n_errored_trials"] and not stats.get("n_cancelled_trials"):
                        finished_tasks.setdefault(tid,set()).add(job)
            if tasks:
                result["batches"].append(dict(name=name, updated=status.get("updated_at",""), archived=bool(re.search(r"(?:^|[._-])aborted(?:$|[._-])",name,re.I)), counts=totals,
                    tasks=sorted(tasks), evaluated=[t for t in tasks if finished_tasks.get(t)==all_arms[t]]))
        except (OSError, ValueError, TypeError, KeyError):
            result["warnings"] += 1
    # Kit's own read-only classifier rechecks the task hash and required official runs.
    kit_paths = kits if kits is not None else [Path.home()/"tbsci-opencode-kit", Path("/home/tbsci/tbsci-opencode-kit")]
    for kit in set(kit_paths):
        collector=kit / "scripts/collect_done.py"
        if batch: continue
        try:
            if not collector.is_file(): continue
            proc=subprocess.run([sys.executable, "-B", str(collector), "--json"],cwd=kit,capture_output=True,timeout=45,check=True)
            rows=json.loads(proc.stdout)
            if not isinstance(rows,list): raise ValueError()
            result["kits"]+=1
            for row in rows:
                if row.get("status")!="VALID" or (day and evidence_day(row.get("stamped_at"))!=day):
                    continue
                label=next((p.upper() for p in Path(row.get("task_dir") or "").parts if p.upper() in ("TB4","TBS")), "")
                if benchmark and not label:
                    result["warnings"]+=1
                    continue
                if benchmark and label!=benchmark: continue
                result["accepted"].append(task_key(label,row["task_id"]))
        except (OSError,ValueError,TypeError,KeyError,subprocess.SubprocessError):
            result["warnings"]+=1
    return result
