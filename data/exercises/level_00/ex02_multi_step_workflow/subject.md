# Exercise 02 — GitHub Context Variables ⭐⭐

## Story

When a C program runs in CI, it can report which repository, branch, and commit
the runner is building.

## Your C Program

Create `src/main.c`:

```c
#include <stdio.h>
#include <stdlib.h>

int main(void) {
    printf("Repository: %s\n", getenv("BUILD_REPOSITORY"));
    printf("Branch: %s\n", getenv("BUILD_BRANCH"));
    printf("Commit: %s\n", getenv("BUILD_SHA"));
    return 0;
}
```

## Objective

Create `workflow.yml` in this exercise folder. Check out the repository, map
the GitHub context expressions to environment variables, then compile and run
the C program:

```yaml
- uses: actions/checkout@v4
- name: Build and report CI context
  env:
    BUILD_REPOSITORY: ${{ github.repository }}
    BUILD_BRANCH: ${{ github.ref_name }}
    BUILD_SHA: ${{ github.sha }}
  run: |
    gcc src/main.c -o program
    ./program
```

## What You Will Learn

- `${{ github.X }}` expressions are resolved by GitHub Actions
- `env:` passes values to the process running on the runner
- A C program can read environment variables with `getenv`

## Submit

Commit and push the workflow and `src/main.c`, then sync your repository and
submit in the ZeroOps TUI.
