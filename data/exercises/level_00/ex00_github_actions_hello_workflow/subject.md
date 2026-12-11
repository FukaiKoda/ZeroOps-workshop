# Exercise 00 — Hello Workflow ⭐

## Story

Before building a pipeline, make sure GitHub Actions can compile and run a tiny C program.

## Your C Program

Create `src/main.c`:

```c
#include <stdio.h>

int main(void) {
    puts("Welcome to ZeroOps!");
    return 0;
}
```

## Objective

Create `.github/workflows/hello.yml` that runs on `push`, uses a job named
`hello` on `ubuntu-latest`, checks out the repository, compiles `src/main.c`
with GCC, then runs the program. The C program—not a workflow `echo`
command—should print `Welcome to ZeroOps!`.

Use these commands in workflow steps:

```yaml
- uses: actions/checkout@v4
- run: gcc src/main.c -o program
- run: ./program
```

## What You Will Learn

- The basic structure of a GitHub Actions workflow
- How a `push` event starts a workflow
- How CI compiles and runs a C program

## Submit

Commit and push `src/main.c` and `.github/workflows/hello.yml`, then sync your
repository and submit in the ZeroOps TUI.
