# Assignment: `languages-clean-code`

- Group: Software Engineering
- Used by agents: implementer, reviewer
- Purpose: Produce idiomatic, readable, maintainable code that follows project conventions.

## Frontmatter (copy exactly)

```yaml
---
name: languages-clean-code
description: "Use when writing or reviewing code in JavaScript, TypeScript, Python, Java or C++, applying SOLID, refactoring or managing dependencies."
---
```

## Out of scope (name the owner, do not teach it)

- Framework usage: frontend-engineering or backend-engineering
- Large multi-module refactoring procedure: sdlc-workflows
- Test code design: test-driven-development

## Research targets

- typescript
- python typing
- java current LTS
- C++ Core Guidelines

## References: exactly 8 files

| File | Must cover |
|---|---|
| `references/javascript.md` | Modern language, modules, async, equality and coercion traps, error handling. |
| `references/typescript.md` | Strictness, narrowing, generics, unknown over any, runtime validation boundaries, tsconfig. |
| `references/python.md` | Idioms, typing, packaging, virtual environments, async, common traps. |
| `references/java.md` | Modern Java features, collections, concurrency, exceptions, build tools. |
| `references/cpp.md` | Modern C++, ownership and RAII, memory safety, concurrency, CMake, sanitizers. |
| `references/solid.md` | SOLID with concrete examples and when not to apply it; naming and cohesion. |
| `references/refactoring.md` | Code smells and small behaviour-preserving techniques. |
| `references/dependency-management.md` | Choosing, pinning, lockfiles, upgrades, removal, licence checks. |

## Deliver

Produce `skill-source/languages-clean-code/SKILL.md` and every reference above, 9 files in total, in the output format. Run the self-check before you answer.
