"""Validator for Level 00 Exercise 08 — Environment Variables."""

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

    # Check top-level or job-level env
    top_env = data.get("env") or {}
    job_envs = []
    jobs = data.get("jobs", {})
    if isinstance(jobs, dict):
        for job_cfg in jobs.values():
            if isinstance(job_cfg, dict) and "env" in job_cfg:
                job_envs.append(job_cfg.get("env"))

    all_env_keys = set(top_env.keys() if isinstance(top_env, dict) else [])
    for je in job_envs:
        if isinstance(je, dict):
            all_env_keys.update(je.keys())

    if "PROJECT_NAME" not in all_env_keys:
        errors.append("Missing environment variable 'PROJECT_NAME' in 'env:' block.")

    if "AUTHOR" not in all_env_keys:
        errors.append("Missing environment variable 'AUTHOR' in 'env:' block.")

    all_steps: List[Dict[str, Any]] = []
    if isinstance(jobs, dict):
        for job_cfg in jobs.values():
            if isinstance(job_cfg, dict):
                steps = job_cfg.get("steps", [])
                if isinstance(steps, list):
                    all_steps.extend([s for s in steps if isinstance(s, dict)])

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
        return False, "No workflow file found in 'ex08_environment_variables/'."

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
            source = source_path.read_text()
            for variable in ("PROJECT_NAME", "AUTHOR"):
                if f'getenv("{variable}")' not in source:
                    valid = False
                    step_errors.append(f"src/main.c must read {variable} with getenv().")
        if valid:
            valid_count += 1
        else:
            all_errors.append(f"[{filename}]:\n  ❌ " + "\n  ❌ ".join(step_errors))

    if valid_count > 0:
        return (
            True,
            "✅ Excellent work! Your workflow configures and passes environment variables to a C program.\n"
            "Checks passed:\n"
            "  ✓ Defined env: block with PROJECT_NAME and AUTHOR\n"
            "  ✓ Compiled and ran C code that reads both environment variables\n"
        )

    return False, "Validation failed:\n" + "\n".join(all_errors)
