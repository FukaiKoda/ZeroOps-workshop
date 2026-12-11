"""Validator for Level 00 Exercise 10 — Final Challenge."""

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


def _validate_workflow(data: Dict[str, Any], cwd: Path) -> Tuple[bool, List[str]]:
    errors = []

    # 1. Triggers check
    trigger = data.get("on") or data.get(True) or data.get("true")
    if not isinstance(trigger, dict) or "pull_request" not in trigger:
        errors.append("Missing trigger 'pull_request'.")
    push_config = trigger.get("push") if isinstance(trigger, dict) else None
    branches = push_config.get("branches", []) if isinstance(push_config, dict) else []
    branch_list = [branches] if isinstance(branches, str) else branches
    if not isinstance(branch_list, list) or not any(
        str(branch).lower() == "main" for branch in branch_list
    ):
        errors.append("Missing trigger 'push' filtered by branch 'main'.")

    # 2. Env check
    top_env = data.get("env") or {}
    jobs = data.get("jobs", {})
    all_env_keys = set(top_env.keys() if isinstance(top_env, dict) else [])
    if isinstance(jobs, dict):
        for j in jobs.values():
            if isinstance(j, dict) and "env" in j and isinstance(j["env"], dict):
                all_env_keys.update(j["env"].keys())

    if "PROJECT_NAME" not in all_env_keys:
        errors.append("Missing environment variable 'PROJECT_NAME' in env: block.")

    # 3. Steps checks
    all_steps: List[Dict[str, Any]] = []
    if isinstance(jobs, dict):
        for j in jobs.values():
            if isinstance(j, dict):
                steps = j.get("steps", [])
                if isinstance(steps, list):
                    all_steps.extend([s for s in steps if isinstance(s, dict)])

    found_checkout = False
    found_c_build = False
    found_c_test = False
    found_success_msg = False
    found_project_print = False
    build_step_index = -1
    test_step_index = -1
    success_step_index = -1

    for index, step in enumerate(all_steps):
        uses = str(step.get("uses", "")).lower()
        run_cmd = str(step.get("run", "")).lower()

        if "actions/checkout" in uses:
            found_checkout = True

        if "gcc src/main.c -o program" in run_cmd:
            found_c_build = True
            build_step_index = index

        if 'test "$(./program)" = "c ci tests passed"' in run_cmd:
            found_c_test = True
            test_step_index = index

        if "echo" in run_cmd and ("success" in run_cmd or "complete" in run_cmd or "passed" in run_cmd or "done" in run_cmd or "🎉" in run_cmd):
            found_success_msg = True
            success_step_index = index

        if "project_name" in run_cmd:
            found_project_print = True

    if not found_checkout:
        errors.append("Missing checkout step using 'actions/checkout@v4'.")

    if not found_c_build:
        errors.append("Missing C build step (run: gcc src/main.c -o program).")

    if not found_c_test:
        errors.append('Missing C output test (run: test "$(./program)" = "C CI tests passed").')
    elif build_step_index >= test_step_index:
        errors.append("The C program must be compiled before its output test runs.")

    if not found_success_msg:
        errors.append("Missing final pipeline success message step (e.g. run: echo 'Pipeline succeeded!').")
    elif success_step_index <= test_step_index:
        errors.append("The success notification must run after the C output test.")
    if not found_project_print:
        errors.append("Missing step that prints PROJECT_NAME.")

    source_path = cwd / "src" / "main.c"
    if not source_path.is_file():
        errors.append("Missing C source file 'src/main.c'.")
    else:
        source = source_path.read_text()
        if "int main" not in source or "C CI tests passed" not in source:
            errors.append("src/main.c must define main() and print 'C CI tests passed'.")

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
        return False, "No workflow file found in 'ex10_final_challenge/'."

    all_errors = []
    valid_count = 0

    for filename, content in contents:
        ok_yaml, data, err_str = _parse_yaml(content)
        if not ok_yaml:
            all_errors.append(f"[{filename}] {err_str}")
            continue

        valid, step_errors = _validate_workflow(data, cwd)
        if valid:
            valid_count += 1
        else:
            all_errors.append(f"[{filename}]:\n  ❌ " + "\n  ❌ ".join(step_errors))

    if valid_count > 0:
        return (
            True,
            "🏆 CONGRATULATIONS! You have completed the Final Challenge and built a production-grade CI pipeline!\n"
            "Checks passed:\n"
            "  ✓ Pull request & main push branch triggers\n"
            "  ✓ Checkout and compile of the C program\n"
            "  ✓ PROJECT_NAME environment variable configuration\n"
            "  ✓ C program output test\n"
            "  ✓ Final pipeline success notification\n"
        )

    return False, "Validation failed:\n" + "\n".join(all_errors)
