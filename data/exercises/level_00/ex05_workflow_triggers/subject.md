# Exercise 05 — Workflow Triggers ⭐

## Story

Run a real C build when a pull request is opened or when code is pushed to
`main`.

## Your C Program

Create `src/main.c`:

```c
#include <stdio.h>

int main(void) {
    puts("Pull request or main branch build passed");
    return 0;
}
```

## Objective

Create `workflow.yml` with triggers for any `pull_request` and for `push` to
the `main` branch. Check out the repository, compile `src/main.c` into
`program`, and run it.

## What You Will Learn

- Event triggers decide when CI runs
- Branch filters avoid running push workflows on unrelated branches
- Pull requests can run the same C build before merging

## Submit

Commit and push the workflow and `src/main.c`, then sync your repository and
submit in the ZeroOps TUI.
