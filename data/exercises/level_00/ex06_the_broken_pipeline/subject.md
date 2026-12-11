# Exercise 06 — The Broken Pipeline ⭐⭐⭐

## Story

Three broken workflow files prevent CI from building the project. Fix their
YAML, then use each repaired workflow to compile and run a small C program.

## Your C Program

Create `src/main.c`:

```c
#include <stdio.h>

int main(void) {
    puts("The repaired workflow built and ran C");
    return 0;
}
```

## Objective

Fix all three files in this exercise folder:

1. `06a_colons.yml` — fix the missing colons.
2. `06b_indentation.yml` — fix the indentation.
3. `06c_key_name.yml` — change `step:` to `steps:`.

Each workflow must have a valid job with `runs-on` and `steps`, check out the
repository, compile `src/main.c` with `gcc src/main.c -o program`, and run
`./program`.

## What You Will Learn

- How YAML syntax errors can stop CI before a job starts
- How to recognize indentation and key-name mistakes
- How a repaired workflow builds and runs a real C program

## Submit

Commit and push all three fixed workflows and `src/main.c`, then sync your
repository and submit in the ZeroOps TUI.
