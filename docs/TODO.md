# TODO

Deferred review items. Move finished work to CHANGELOG.md and delete its entry here.

## Discuss later

- **Concurrency instrumentation (post `Parallel: 5`)**: the user-declared ceiling (`max-running: 5`) makes parallel dispatch real, but ADR-0003's step-2 condition stands — measure actual request overlap and wall-clock (solo vs parallel) before claiming wins. Parallel implementers are now on by default in the team lane (user directive); open decisions: when to enable parallel spec-test (preconditions met — frozen criteria/signatures + raised concurrency — still opt-in) and whether measured overlap justifies widening dispatch beyond the current pattern.