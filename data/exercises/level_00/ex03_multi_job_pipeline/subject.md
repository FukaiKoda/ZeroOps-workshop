# Exercise 03 — Multi-Job Pipeline ⭐⭐

## Story

Two independent CI jobs can compile the same C program and run separate checks
at the same time.

## Your C Program

Create `src/main.c`:

```c
#include <stdio.h>
#include <string.h>

int main(int argc, char **argv) {
    if (argc != 2) return 1;
    if (strcmp(argv[1], "backend") == 0) puts("Testing backend");
    else if (strcmp(argv[1], "frontend") == 0) puts("Testing frontend");
    else return 1;
    return 0;
}
```

## Objective

Create `workflow.yml` with two top-level jobs named `backend` and `frontend`.
Each job must run on `ubuntu-latest`, check out the repository, compile
`src/main.c` into `program`, then run `./program backend` or
`./program frontend`, respectively.

## What You Will Learn

- Steps within one job run sequentially
- Independent jobs run in parallel by default
- Different CI jobs can run different checks against the same C program

## Submit

Commit and push the workflow and `src/main.c`, then sync your repository and
submit in the ZeroOps TUI.
