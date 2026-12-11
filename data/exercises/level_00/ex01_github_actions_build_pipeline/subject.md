# Exercise 01 — Build Pipeline ⭐⭐

## Story

Make every push build a small C program on a GitHub-hosted runner.

## Your C Program

Create `src/main.c`:

```c
#include <stdio.h>

int main(void) {
    puts("C build completed");
    return 0;
}
```

## Objective

Create `.github/workflows/build.yml` (or `ci.yml`). In one job, check out the
repository, print the GCC version and current directory, list the repository
files, compile `src/main.c` into `program`, and run it.

Required commands:

```yaml
- uses: actions/checkout@v4
- run: gcc --version
- run: pwd
- run: ls -la
- run: gcc src/main.c -o program
- run: ./program
```

## What You Will Learn

- How workflow steps run in order
- How checkout makes repository files available to the runner
- How CI uses GCC to build and execute a C program

## Submit

Commit and push the workflow and `src/main.c`, then sync your repository and
submit in the ZeroOps TUI.
