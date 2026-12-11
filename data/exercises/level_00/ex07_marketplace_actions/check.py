"""Validator for Level 00 Exercise 07 — Marketplace Actions."""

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
        errors.append("Missing 'jobs:' section.")
        return False, errors

    found_upload_artifact = False

    all_steps: List[Dict[str, Any]] = []
    for job_name, job_config in jobs.items():
        if isinstance(job_config, dict):
            steps = job_config.get("steps", [])
            if isinstance(steps, list):
                all_steps.extend([s for s in steps if isinstance(s, dict)])

    upload_step_index = -1
    for index, step in enumerate(all_steps):
        uses = str(step.get("uses", "")).lower()
        if "actions/upload-artifact" in uses:
            upload_step_index = index
            if "@v4" in uses or "v4." in uses:
                found_upload_artifact = True
            else:
                errors.append(f"Expected pinned 'actions/upload-artifact@v4', got '{uses}'.")
            with_block = step.get("with")
            if isinstance(with_block, dict):
                if str(with_block.get("name", "")) != "c-program":
                    errors.append("Artifact action must set name: c-program.")
                if str(with_block.get("path", "")) != "program":
                    errors.append("Artifact action must set path: program.")
            else:
                errors.append("Missing 'with:' block under 'actions/upload-artifact@v4'.")

    if not found_upload_artifact:
        errors.append("Missing pinned 'actions/upload-artifact@v4' step.")

    commands = "\n".join(str(step.get("run", "")).lower() for step in all_steps)
    if "gcc src/main.c -o program" not in commands:
        errors.append("Missing C build step: gcc src/main.c -o program.")
    if "./program" not in commands:
        errors.append("Missing step that runs the compiled C program ('./program').")
    if not any("actions/checkout" in str(step.get("uses", "")).lower() for step in all_steps):
        errors.append("Missing checkout step using 'actions/checkout'.")
    if "gcc src/main.c -o program" in commands and "./program" in commands:
        if commands.index("gcc src/main.c -o program") > commands.index("./program"):
            errors.append("Compile src/main.c before running './program'.")
        run_step_index = next(
            (index for index, step in enumerate(all_steps)
             if "./program" in str(step.get("run", "")).lower()),
            -1,
        )
        if upload_step_index <= run_step_index:
            errors.append("Upload the compiled program after running it.")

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
        return False, "No workflow file found in 'ex07_marketplace_actions/'."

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
            "✅ Excellent work! Your workflow builds C and uploads its executable.\n"
            "Checks passed:\n"
            "  ✓ Uses pinned action 'actions/upload-artifact@v4'\n"
            "  ✓ Uploads the compiled program as 'c-program'\n"
        )

    return False, "Validation failed:\n" + "\n".join(all_errors)
