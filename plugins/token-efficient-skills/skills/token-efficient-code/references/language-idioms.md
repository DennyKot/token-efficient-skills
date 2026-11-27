# Language idioms that reduce tokens without hurting readability

Use only the section for the language you are working in. Apply an idiom only when the project's language version supports it and the project doesn't already avoid it.

Idioms marked **(changes behavior)** are fine in new code. When refactoring existing code they are not mechanical rewrites: apply them only with tests covering the affected code or the user's agreement.

## Contents
- C# / .NET
- TypeScript / JavaScript
- Python
- Java
- Kotlin
- Go
- Rust
- Frameworks (React, Vue, Angular, Svelte)

## C# / .NET
- Use file-scoped namespaces (`namespace X;`). This removes one indent level from every line.
- Use `global using` and `ImplicitUsings` to drop repeated using blocks.
- Use records for DTOs and value objects. **(changes behavior)** Converting a class to a record changes equality, `GetHashCode`, and `ToString`.
- Use primary constructors for services.
- Use expression-bodied members, switch expressions, pattern matching, collection expressions `[..]`, and target-typed `new()`.
- Turn on `Nullable` in new projects so the compiler tracks nulls. It is a compile-time check only: keep runtime null checks at public and deserialization boundaries, and don't enable it across an existing project as part of a refactor.
- Write `///` XML docs only on public APIs of packages that others consume. In internal projects, don't let CS1591 (missing XML comment) force doc comments that only repeat the signature: if `GenerateDocumentationFile` is needed (for example for IDE0005 on build), add CS1591 to `NoWarn`.

## TypeScript / JavaScript
- Use ES modules with named exports. Avoid barrel `index.ts` files that only re-export.
- Use `type` and `interface` for shapes. Prefer inference for locals and annotate exported signatures.
- In TypeScript, don't write JSDoc `@param` or `@returns` tags that only repeat the types.
- Use optional chaining `?.`, nullish coalescing `??`, destructuring, and object shorthand.
- Use `async`/`await` instead of promise chains.
- Use `const` objects with `as const` instead of `enum` when the project allows it. **(changes behavior)** Replacing an existing `enum` changes the emitted code and removes reverse mapping.

## Python
- Use `@dataclass` or Pydantic models instead of dicts passed around. **(changes behavior)** Callers that index, iterate, or serialize the dict must change too, and Pydantic adds validation and coercion.
- Add type hints on public functions. Docstrings should hold one line only, unless the behavior isn't obvious.
- Use comprehensions for simple transforms, and loops when the logic branches.
- Use `pathlib`, f-strings, and `match` (3.10+) where they make code clearer.

## Java
- Use records (16+) for value types. **(changes behavior)** Converting a class changes equality, `toString`, and accessor names (`name()` instead of `getName()`).
- Use `var` for obvious local types, switch expressions, and text blocks.
- Use Lombok only if the project already uses it.
- Prefer streams only when they read more clearly than a loop.

## Kotlin
- Use data classes for value types. **(changes behavior)** Converting a class changes `equals`, `hashCode`, and `toString`.
- Use expression bodies, `when`, scope functions (used sparingly), and default arguments instead of overloads.

## Go
- Keep packages small with clear names. Return errors early and keep the happy path unindented.
- Avoid interface pollution: define interfaces where they are consumed.

## Rust
- Use the `?` operator, `derive` macros, `impl Trait` in signatures, and `let else` for early exits.

## Frameworks
- **React:** use function components and hooks, one component per file, and colocated styles and tests.
- **Vue 3:** use `<script setup>` single-file components and composables for shared logic.
- **Angular:** use standalone components, signals, and inline templates for small components. Avoid empty lifecycle hooks and boilerplate modules.
- **Svelte:** use runes (5+), and keep components small.
