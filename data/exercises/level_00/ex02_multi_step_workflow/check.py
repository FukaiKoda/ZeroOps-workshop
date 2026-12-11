"""Validator for Level 00 Exercise 02 — GitHub Context Variables."""

import yaml
from pathlib import Path
from typing import Tuple, List, Dict, Any


def _find_workflow_files(cwd: Path) -> List[Path]:
    """Find workflow files inside the isolated exercise folder."""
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
            return False, None, "YAML root must be a dictionary (key-value mapping)."
        return True, data, ""
    except yaml.YAMLError as e:
        return False, None, f"YAML Syntax Error: {e}"


def _validate_workflow(data: Dict[str, Any], raw_yaml: str, cwd: Path) -> Tuple[bool, List[str]]:
    errors = []

    # 1. Trigger check ('on' key)
    if "on" not in data and True not in data and "True" not in data:
        errors.append("Missing trigger event 'on:' (e.g. on: push).")

    # 2. Jobs check
    jobs = data.get("jobs")
    if not jobs or not isinstance(jobs, dict):
        errors.append("Missing 'jobs:' section.")
        return False, errors
    if len(jobs) != 1:
        errors.append("This exercise requires exactly one job.")

    found_checkout = False
    found_repo_context = False
    found_branch_context = False
    found_sha_context = False
    found_repo_mapping = False
    found_branch_mapping = False
    found_sha_mapping = False

    all_steps: List[Dict[str, Any]] = []
    for job_name, job_config in jobs.items():
        if isinstance(job_config, dict):
            steps = job_config.get("steps", [])
            if isinstance(steps, list):
                all_steps.extend([s for s in steps if isinstance(s, dict)])

    if not all_steps:
        errors.append("No 'steps:' defined in any job configuration.")
        return False, errors

    for step in all_steps:
        uses_val = str(step.get("uses", "")).lower()
        run_val = str(step.get("run", "")).lower()
        env = step.get("env", {})

        if "actions/checkout" in uses_val:
            found_checkout = True
        if isinstance(env, dict):
            found_repo_mapping |= env.get("BUILD_REPOSITORY") == "${{ github.repository }}"
            found_branch_mapping |= env.get("BUILD_BRANCH") == "${{ github.ref_name }}"
            found_sha_mapping |= env.get("BUILD_SHA") == "${{ github.sha }}"

        if "github.repository" in run_val:
            found_repo_context = True

        if "github.ref_name" in run_val or "github.ref" in run_val:
            found_branch_context = True

        if "github.sha" in run_val:
            found_sha_context = True

    # Secondary check in raw YAML text to handle PyYAML string edge-cases
    raw_yaml_lower = raw_yaml.lower()
    if "github.repository" in raw_yaml_lower:
        found_repo_context = True
    if "github.ref_name" in raw_yaml_lower or "github.ref" in raw_yaml_lower:
        found_branch_context = True
    if "github.sha" in raw_yaml_lower:
        found_sha_context = True

    if not found_checkout:
        errors.append("Missing checkout step using 'actions/checkout' (e.g. uses: actions/checkout@v4).")

    if not found_repo_context:
        errors.append("Missing explicit GitHub context expression '${{ github.repository }}'.")

    if not found_branch_context:
        errors.append("Missing explicit GitHub context expression '${{ github.ref_name }}' or '${{ github.ref }}'.")

    if not found_sha_context:
        errors.append("Missing explicit GitHub context expression '${{ github.sha }}'.")
    if not found_repo_mapping:
        errors.append("Map BUILD_REPOSITORY to '${{ github.repository }}' in the C program step's env:.")
    if not found_branch_mapping:
        errors.append("Map BUILD_BRANCH to '${{ github.ref_name }}' in the C program step's env:.")
    if not found_sha_mapping:
        errors.append("Map BUILD_SHA to '${{ github.sha }}' in the C program step's env:.")

    run_commands = "\n".join(str(step.get("run", "")).lower() for step in all_steps)
    if "gcc src/main.c -o program" not in run_commands:
        errors.append("Missing C build step: gcc src/main.c -o program.")
    if "./program" not in run_commands:
        errors.append("Missing step that runs the compiled C program ('./program').")
    elif "gcc src/main.c -o program" in run_commands and run_commands.index("gcc src/main.c -o program") > run_commands.index("./program"):
        errors.append("Compile src/main.c before running './program'.")

    source_path = cwd / "src" / "main.c"
    if not source_path.is_file():
        errors.append("Missing C source file 'src/main.c'.")
    else:
        source = source_path.read_text()
        for variable in ("BUILD_REPOSITORY", "BUILD_BRANCH", "BUILD_SHA"):
            if f'getenv("{variable}")' not in source:
                errors.append(f"src/main.c must read {variable} with getenv().")

    return len(errors) == 0, errors


def grade(code: str, cwd: Path) -> Tuple[bool, str]:
    """Standard ZeroOps Grader Contract."""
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
        return False, (
            "No workflow file found!\n"
            "Please create your workflow file inside directory 'ex02_multi_step_workflow/'."
        )

    all_errors = []
    valid_count = 0

    for filename, content in contents:
        ok_yaml, data, err_str = _parse_yaml(content)
        if not ok_yaml:
            all_errors.append(f"[{filename}] {err_str}")
            continue

        valid, step_errors = _validate_workflow(data, content, cwd)
        if valid:
            valid_count += 1
        else:
            all_errors.append(f"[{filename}]:\n  ❌ " + "\n  ❌ ".join(step_errors))

    if valid_count > 0:
        return (
            True,
            "✅ Excellent work! Your workflow correctly uses GitHub context expressions.\n"
            "Checks passed:\n"
            "  ✓ Uses actions/checkout\n"
            "  ✓ Uses ${{ github.repository }} context expression\n"
            "  ✓ Uses ${{ github.ref_name }} context expression\n"
            "  ✓ Uses ${{ github.sha }} context expression\n"
            "  ✓ Compiles and runs a C program that reads the context values\n"
        )

    return (
        False,
        "Validation failed:\n" + "\n".join(all_errors)
    )
