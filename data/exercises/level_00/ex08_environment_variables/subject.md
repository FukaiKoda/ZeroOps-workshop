# Exercise 08 — Environment Variables ⭐⭐

## Story

Pass build configuration to a C program without hardcoding it in the source.

## Your C Program

Create `src/main.c`:

```c
#include <stdio.h>
#include <stdlib.h>

int main(void) {
    const char *project = getenv("PROJECT_NAME");
    const char *author = getenv("AUTHOR");
    if (project == NULL || author == NULL) return 1;
    printf("%s by %s\n", project, author);
    return 0;
}
```

## Objective

Create `workflow.yml` with workflow-level or job-level `env:` values for
`PROJECT_NAME` and `AUTHOR`. Check out the repository, compile `src/main.c`,
and run `./program` in the same environment so the C program can read both
variables.

## What You Will Learn

- `env:` passes configuration to steps
- C programs can read environment variables using `getenv`
- Configuration can change without changing or recompiling the source

## Submit

Commit and push the workflow and `src/main.c`, then sync your repository and
submit in the ZeroOps TUI.
