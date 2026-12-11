"""Validator for Level 00 Exercise 05 — Workflow Triggers."""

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

    # Handle PyYAML parsing 'on' as boolean True
    trigger = data.get("on") or data.get(True) or data.get("true")
    if trigger is None:
        errors.append("Missing trigger section 'on:'.")
        return False, errors

    found_pr = False
    found_push_main = False
    if isinstance(trigger, dict):
        found_pr = "pull_request" in trigger
        push_config = trigger.get("push")
        if isinstance(push_config, dict):
            branches = push_config.get("branches", [])
            branch_list = [branches] if isinstance(branches, str) else branches
            found_push_main = (
                isinstance(branch_list, list)
                and any(str(branch).lower() == "main" for branch in branch_list)
            )
    elif isinstance(trigger, list):
        found_pr = "pull_request" in [str(event).lower() for event in trigger]

    if not found_pr:
        errors.append("Missing 'pull_request' trigger event.")

    if not found_push_main:
        errors.append("Missing 'push' trigger filtered by 'branches: [main]'.")

    jobs = data.get("jobs", {})
    all_steps = []
    if isinstance(jobs, dict):
        for job in jobs.values():
            if isinstance(job, dict) and isinstance(job.get("steps"), list):
                all_steps.extend(step for step in job["steps"] if isinstance(step, dict))
    commands = "\n".join(str(step.get("run", "")).lower() for step in all_steps)
    if "gcc src/main.c -o program" not in commands:
        errors.append("Missing C build step: gcc src/main.c -o program.")
    if "./program" not in commands:
        errors.append("Missing step that runs the compiled C program ('./program').")
    elif "gcc src/main.c -o program" in commands and commands.index("gcc src/main.c -o program") > commands.index("./program"):
        errors.append("Compile src/main.c before running './program'.")
    if not any("actions/checkout" in str(step.get("uses", "")).lower() for step in all_steps):
        errors.append("Missing checkout step using 'actions/checkout'.")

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
        return False, "No workflow file found in 'ex05_workflow_triggers/'."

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
        elif "int main" not in source_path.read_text():
            valid = False
            step_errors.append("src/main.c must define main().")
        if valid:
            valid_count += 1
        else:
            all_errors.append(f"[{filename}]:\n  ❌ " + "\n  ❌ ".join(step_errors))

    if valid_count > 0:
        return (
            True,
            "✅ Perfect! Your workflow triggers are properly configured for pull_request and push to main.\n"
            "Checks passed:\n"
            "  ✓ Triggers on 'pull_request'\n"
            "  ✓ Triggers on 'push' targeting branch 'main'\n"
            "  ✓ Checks out, compiles, and runs src/main.c\n"
        )

    return False, "Validation failed:\n" + "\n".join(all_errors)
