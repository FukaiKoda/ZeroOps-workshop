# Exercise 09 — Secrets ⭐⭐⭐

## Story

Use a GitHub Actions secret in a C program without printing or committing its
value.

## Your C Program

Create `src/main.c`:

```c
#include <stdio.h>
#include <stdlib.h>
#include <string.h>

int main(void) {
    const char *api_key = getenv("API_KEY");
    if (api_key == NULL) return 1;
    printf("API key length: %zu\n", strlen(api_key));
    return 0;
}
```

## Objective

Add a repository secret named `API_KEY` in GitHub **Settings → Secrets and
variables → Actions**. In `workflow.yml`, check out the repository, compile
`src/main.c`, then run `./program` with this step-level environment mapping:

```yaml
env:
  API_KEY: ${{ secrets.API_KEY }}
```

The program must report only the secret's length. Never print the secret value
or put a real secret in source code.

## What You Will Learn

- GitHub secrets are injected at runtime
- C can read a secret from its environment
- Logging metadata such as length is safer than logging secret values

## Submit

Commit and push the workflow and `src/main.c`, then sync your repository and
submit in the ZeroOps TUI.
