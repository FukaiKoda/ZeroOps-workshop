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

Create the following three files directly in the root of this exercise folder,
Fix the YAML errors in each file:

### File: `06a_colons.yml`

```yaml
name: Fix Colons
on: push

jobs:
  build:
    runs-on: ubuntu-latest
    steps:
      - name Checkout
        uses: actions/checkout@v4
      - run echo Hello
```

### File: `06b_indentation.yml`

```yaml
name: Fix Indentation
on: push

jobs:
  build:
  runs-on: ubuntu-latest
    steps:
      - run: echo hi
```

### File: `06c_key_name.yml`

```yaml
name: Fix Key Name
on: push

jobs:
  build:
    runs-on: ubuntu-latest
    step:
      - run: echo hi
```

After fixing the syntax and structure, each workflow must check out the
repository, compile `src/main.c` with `gcc src/main.c -o program`, and run
`./program`.

## What You Will Learn

- How YAML syntax errors can stop CI before a job starts
- How to recognize indentation and key-name mistakes
- How a repaired workflow builds and runs a real C program

## Submit

Commit and push all three fixed workflows and `src/main.c`, then sync your
repository and submit in the ZeroOps TUI.
