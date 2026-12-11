"""Validator for Level 00 Exercise 09 — Secrets."""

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


def _validate_workflow(
    data: Dict[str, Any], raw_yaml: str, cwd: Path
) -> Tuple[bool, List[str]]:
    errors = []
    raw_lower = raw_yaml.lower()

    # 1. Check for hardcoded API keys
    if "api_key=12345" in raw_lower or "api_key: 12345" in raw_lower or "api_key: \"12345\"" in raw_lower:
        errors.append("Hardcoded credential detected ('API_KEY=12345')! Always use '${{ secrets.API_KEY }}'.")

    # 2. Check secrets.API_KEY reference
    if "secrets.api_key" not in raw_lower:
        errors.append("Missing secret reference '${{ secrets.API_KEY }}' in workflow.")

    # 3. Check steps for compilation and safe program execution
    jobs = data.get("jobs", {})
    all_steps: List[Dict[str, Any]] = []
    if isinstance(jobs, dict):
        for j_cfg in jobs.values():
            if isinstance(j_cfg, dict):
                steps = j_cfg.get("steps", [])
                if isinstance(steps, list):
                    all_steps.extend([s for s in steps if isinstance(s, dict)])

    found_secret_env = False
    found_program_with_secret = False

    for step in all_steps:
        step_env = step.get("env", {})
        if isinstance(step_env, dict) and any("api_key" in str(k).lower() for k in step_env.keys()):
            val_str = str(step_env.get("API_KEY") or step_env.get("api_key") or "")
            if "secrets.api_key" in val_str.lower():
                found_secret_env = True
                if "./program" in str(step.get("run", "")).lower():
                    found_program_with_secret = True

    if not found_secret_env:
        errors.append("Missing env: block mapping 'API_KEY: ${{ secrets.API_KEY }}'.")
    if not found_program_with_secret:
        errors.append("The './program' step must receive API_KEY from secrets.API_KEY in its env: block.")

    if not any("gcc src/main.c -o program" in str(step.get("run", "")).lower() for step in all_steps):
        errors.append("Missing C build step: gcc src/main.c -o program.")
    if not any("./program" in str(step.get("run", "")).lower() for step in all_steps):
        errors.append("Missing step that runs the compiled C program ('./program').")
    build_index = next(
        (index for index, step in enumerate(all_steps)
         if "gcc src/main.c -o program" in str(step.get("run", "")).lower()),
        -1,
    )
    run_index = next(
        (index for index, step in enumerate(all_steps)
         if "./program" in str(step.get("run", "")).lower()),
        -1,
    )
    if build_index >= 0 and run_index >= 0 and build_index > run_index:
        errors.append("Compile src/main.c before running './program'.")
    if not any("actions/checkout" in str(step.get("uses", "")).lower() for step in all_steps):
        errors.append("Missing checkout step using 'actions/checkout'.")

    source_path = cwd / "src" / "main.c"
    if not source_path.is_file():
        errors.append("Missing C source file 'src/main.c'.")
    else:
        source = source_path.read_text()
        if "int main" not in source or 'getenv("API_KEY")' not in source or "strlen(api_key)" not in source:
            errors.append("src/main.c must read API_KEY and print only its length.")
        if any(
            "printf" in line and "api_key" in line and "strlen(api_key)" not in line
            for line in source.lower().splitlines()
        ) or "puts(api_key)" in source:
            errors.append("Do not print the API_KEY value from src/main.c.")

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
        return False, "No workflow file found in 'ex09_secrets/'."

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
            "✅ Excellent security practices! Your workflow safely injects a secret into a C program.\n"
            "Checks passed:\n"
            "  ✓ Mapped secret via env: API_KEY: ${{ secrets.API_KEY }}\n"
            "  ✓ C program reports the key length without printing its value\n"
            "  ✓ Compiled and ran the C program\n"
            "  ✓ Zero hardcoded credential strings detected\n"
        )

    return False, "Validation failed:\n" + "\n".join(all_errors)
