# Exercise 04 — Job Dependencies (`needs:`) ⭐⭐⭐

## Story

The frontend check should only run after the backend check succeeds. A small C
program will make each job's work visible in the CI log.

## Your C Program

Create `src/main.c`:

```c
#include <stdio.h>
#include <string.h>

int main(int argc, char **argv) {
    if (argc != 2) return 1;
    if (strcmp(argv[1], "backend") == 0) puts("Backend tests passing");
    else if (strcmp(argv[1], "frontend") == 0)
        puts("Building frontend after backend success");
    else return 1;
    return 0;
}
```

## Objective

Create `workflow.yml` with `backend` and `frontend` jobs. Both jobs check out
the repository and compile `src/main.c` into `program`. The backend runs
`./program backend`. The frontend runs `./program frontend` and declares
`needs: backend`, so it waits for the backend job to succeed.

## What You Will Learn

- Jobs run concurrently by default
- `needs: backend` makes the frontend job wait for the backend job
- A later CI stage can run only after an earlier check passes

## Submit

Commit and push the workflow and `src/main.c`, then sync your repository and
submit in the ZeroOps TUI.
