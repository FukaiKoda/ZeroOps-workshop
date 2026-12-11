# Exercise 07 — Marketplace Actions ⭐⭐

## Story

Once CI compiles a C program, save the resulting executable as a workflow
artifact so it can be downloaded after the run.

## Your C Program

Create `src/main.c`:

```c
#include <stdio.h>

int main(void) {
    puts("This executable was built by CI");
    return 0;
}
```

## Objective

Create `workflow.yml` that checks out the repository, compiles and runs
`src/main.c` to create `program`, then uploads that file using the pinned
`actions/upload-artifact@v4` action with artifact name `c-program` and path
`program`.

## What You Will Learn

- Marketplace actions provide reusable CI steps
- An artifact preserves a build output after the runner job ends
- `with:` passes configuration to an action

## Submit

Commit and push the workflow and `src/main.c`, then sync your repository and
submit in the ZeroOps TUI.
