# TODO

Deferred review items. Move finished work to CHANGELOG.md and delete its entry here.

## Discuss later

- **Concurrency instrumentation (post `Parallel: 5`)**: the user-declared ceiling (`max-running: 5`) makes parallel dispatch real, but ADR-0003's step-2 condition stands — measure actual request overlap and wall-clock (solo vs parallel) before claiming wins. Also decide when/if to enable: parallel implementers (off by default; worktree mechanics in `lead.md`) and parallel spec-test (precondition — raised server concurrency — now met; remains opt-in).