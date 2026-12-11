"""Validator for Level 00 Exercise 03 — Multi-Job Pipeline."""

import yaml
from pathlib import Path
from typing import Tuple, List, Dict, Any


def _find_workflow_files(cwd: Path) -> List[Path]:
    files: List[Path] = []
    search_dirs = [cwd, cwd / ".github" / "workflows", cwd / "workflows"]
    for d in search_dirs:
        if d.exists() and d.is_dir():
            for ext in ["*.yml", "*.yaml"]:
                files.extend(d.glob(ext))
    seen = set()
    unique_files = []
    for f in files:
        if f.resolve() not in seen:
            seen.add(f.resolve())
            unique_files.append(f)
    return sorted(unique_files)


def _parse_yaml(content: str) -> Tuple[bool, Any, str]:
    try:
        data = yaml.safe_load(content)
        if not isinstance(data, dict):
            return False, None, "YAML root must be a dictionary."
        return True, data, ""
    except yaml.YAMLError as e:
        return False, None, f"YAML Syntax Error: {e}"


def _validate_workflow(data: Dict[str, Any]) -> Tuple[bool, List[str]]:
    errors = []

    jobs = data.get("jobs")
    if not jobs or not isinstance(jobs, dict):
        errors.append("Missing 'jobs:' section in workflow.")
        return False, errors

    if "backend" not in jobs:
        errors.append(f"Missing job named 'backend'. Found jobs: {list(jobs.keys())}")

    if "frontend" not in jobs:
        errors.append(f"Missing job named 'frontend'. Found jobs: {list(jobs.keys())}")

    if errors:
        return False, errors

    for job_name in ("backend", "frontend"):
        job = jobs[job_name]
        if not isinstance(job, dict):
            errors.append(f"Job '{job_name}' must be a dictionary.")
            continue
        if str(job.get("runs-on", "")).lower() != "ubuntu-latest":
            errors.append(f"Job '{job_name}' must use 'runs-on: ubuntu-latest'.")
        if job.get("needs"):
            errors.append(f"Job '{job_name}' must be independent so it can run in parallel.")
        steps = job.get("steps", [])
        if not isinstance(steps, list):
            errors.append(f"Job '{job_name}' must define a steps list.")
            continue
        has_checkout = any(
            "actions/checkout" in str(step.get("uses", "")).lower()
            for step in steps if isinstance(step, dict)
        )
        commands = "\n".join(
            str(step.get("run", "")).lower()
            for step in steps if isinstance(step, dict)
        )
        if not has_checkout:
            errors.append(f"Job '{job_name}' is missing checkout step ('actions/checkout').")
        if "gcc src/main.c -o program" not in commands:
            errors.append(f"Job '{job_name}' is missing the C build command.")
        if f"./program {job_name}" not in commands:
            errors.append(f"Job '{job_name}' must run './program {job_name}'.")
        elif "gcc src/main.c -o program" in commands and commands.index("gcc src/main.c -o program") > commands.index(f"./program {job_name}"):
            errors.append(f"Job '{job_name}' must compile the C program before running it.")

    return len(errors) == 0, errors


def grade(code: str, cwd: Path) -> Tuple[bool, str]:
    files = _find_workflow_files(cwd)
    contents = []

    if files:
        for f in files:
            try:
                contents.append((f.name, f.read_text()))
            except Exception as e:
                return False, f"Could not read workflow file '{f.name}': {e}"
    elif code.strip():
        contents.append(("workflow.yml", code))
    else:
        return False, "No workflow file found in 'ex03_multi_job_pipeline/'."

    all_errors = []
    valid_count = 0

    for filename, content in contents:
        ok_yaml, data, err_str = _parse_yaml(content)
        if not ok_yaml:
            all_errors.append(f"[{filename}] {err_str}")
            continue

        valid, step_errors = _validate_workflow(data)
        source_path = cwd / "src" / "main.c"
        if not source_path.is_file():
            valid = False
            step_errors.append("Missing C source file 'src/main.c'.")
        else:
            source = source_path.read_text().lower()
            if "int main" not in source or "backend" not in source or "frontend" not in source:
                valid = False
                step_errors.append("src/main.c must provide backend and frontend modes.")
        if valid:
            valid_count += 1
        else:
            all_errors.append(f"[{filename}]:\n  ❌ " + "\n  ❌ ".join(step_errors))

    if valid_count > 0:
        return (
            True,
            "✅ Great job! Your multi-job pipeline correctly defines parallel 'backend' and 'frontend' jobs.\n"
            "Checks passed:\n"
            "  ✓ Both jobs check out, compile, and run their C program mode\n"
            "  ✓ Jobs execute in parallel by default\n"
        )

    return False, "Validation failed:\n" + "\n".join(all_errors)
