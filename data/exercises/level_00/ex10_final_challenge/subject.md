# Exercise 10 — Final Challenge ⭐⭐⭐⭐

## Story

Build a compact production-style CI pipeline that compiles and tests a C
program on pull requests and pushes to `main`.

## Your C Program

Create `src/main.c`:

```c
#include <stdio.h>

int main(void) {
    puts("C CI tests passed");
    return 0;
}
```

## Objective

Create `workflow.yml` that:

1. Runs on `pull_request` and on `push` to `main`.
2. Checks out the repository using `actions/checkout@v4`.
3. Defines `PROJECT_NAME` in an `env:` block and prints it.
4. Compiles `src/main.c` with `gcc src/main.c -o program`.
5. Tests the program output with `test "$(./program)" = "C CI tests passed"`.
6. Prints a final success message only after the test passes.

No Python dependencies are needed: GCC and the shell test are enough for this
small C project.

## What You Will Learn

- How CI combines triggers, checkout, configuration, build, and test steps
- How a failing C build or output test stops a workflow
- How to make success notifications depend on earlier checks

## Submit

Commit and push the workflow and `src/main.c`, then sync your repository and
submit in the ZeroOps TUI.
