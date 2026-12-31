# ThreatFlux README Standards

Best practices for README files across ThreatFlux repositories. Every public repository should follow them. Use judgment: a clear README does not need restructuring just to match this order.

## Required Sections

Every README must include these sections in order:

1. **Header block** — centered title, badge row, one-line description, quick navigation links
2. **Table of contents** — linked section list for any README over approximately 100 lines
3. **Features** — bulleted list of primary capabilities
4. **Installation / Quick Start** — copy-paste runnable commands
5. **Usage** — at least one working code example
6. **Contributing** — link to `CONTRIBUTING.md` with a short summary
7. **Security** — link to `SECURITY.md`
8. **License** — license name and link to `LICENSE`

## Badge Order

Place CI/status badges first (what users need most), then metadata badges:

```markdown
[![CI](https://github.com/ThreatFlux/PROJECT/actions/workflows/ci.yml/badge.svg)](https://github.com/ThreatFlux/PROJECT/actions/workflows/ci.yml)
[![Security](https://github.com/ThreatFlux/PROJECT/actions/workflows/security.yml/badge.svg)](https://github.com/ThreatFlux/PROJECT/actions/workflows/security.yml)
[![Crates.io](https://img.shields.io/crates/v/PROJECT.svg)](https://crates.io/crates/PROJECT)
[![Documentation](https://docs.rs/PROJECT/badge.svg)](https://docs.rs/PROJECT)
[![License: MIT](https://img.shields.io/badge/License-MIT-blue.svg)](LICENSE)
[![Rust](https://img.shields.io/badge/rust-MSRV%2B-orange.svg)](https://www.rust-lang.org)
```

Replace `MSRV` with `rust-version` from `Cargo.toml`, not with the development toolchain.
Leave out a badge that does not apply: no crates.io or docs.rs badge for a crate that is not published.

Additional badges to consider:
- Codecov or Coveralls for coverage
- Codacy or Code Climate for code quality
- Docker image version for containerized projects
- GitHub release version

## Header Block

Use a centered `<div>` for the header to create visual hierarchy:

```markdown
<div align="center">

# Project Name

[![CI](https://github.com/ThreatFlux/PROJECT/actions/workflows/ci.yml/badge.svg)](https://github.com/ThreatFlux/PROJECT/actions/workflows/ci.yml)

**One-line description of what this project does.**

[Quick Start](#quick-start) · [Docs](docs/) · [Contributing](CONTRIBUTING.md)

</div>
```

## Table of Contents

Include a linked TOC for any README over approximately 100 lines. Use a flat list of section links:

```markdown
## Table of Contents

- [Features](#features)
- [Installation](#installation)
- [Quick Start](#quick-start)
- [Usage](#usage)
- [Contributing](#contributing)
- [License](#license)
```

## Navigation Aids

Add back-to-top links after each major section in long READMEs:

```markdown
<p align="right"><a href="#table-of-contents">back to top</a></p>
```

## Diagrams

Use [Mermaid](https://mermaid.js.org/) for architecture and flow diagrams when the project has multiple components or a non-trivial pipeline. Mermaid renders natively on GitHub without external image hosting.

````markdown
```mermaid
flowchart LR
    A[Input] --> B[Process] --> C[Output]
```
````

For projects with a UI, include at least one screenshot or GIF demonstrating the primary workflow.

## Code Examples

- Every README must contain at least one runnable code example.
- Use fenced code blocks with language identifiers (`rust`, `bash`, `toml`).
- Prefer complete, copy-paste-ready examples over fragments.
- Test code examples in CI when possible (doc tests for Rust crates).

## Versions

Version numbers in prose go stale first. Prefer a form that does not need an update:

- `cargo add PROJECT`, or a `major.minor` requirement, over an exact version.
- A link to `Cargo.toml` for the MSRV and to `rust-toolchain.toml` for the development toolchain. Automation updates the toolchain files but not the documentation.

## Tables

Use tables for structured reference data: configuration options, environment variables, feature flags, CLI arguments, and workflow descriptions. Tables are more scannable than nested bullet lists for key-value data.

## Footer

End with a centered footer linking back to the org:

```markdown
---

<div align="center">

Built and maintained by [ThreatFlux](https://github.com/ThreatFlux)

</div>
```

## Anti-Patterns to Avoid

1. No runnable code examples
2. Missing license or license badge
3. No CI badge — readers cannot assess project health
4. Outdated Rust version in badges or docs
5. Missing installation section
6. Shipping unresolved template placeholders
7. Placeholder URLs (`yourusername`, `username/project`)
8. Stale roadmaps with past dates
9. README that describes a different project (copy-paste errors)
10. Long README with no table of contents or navigation aids
11. UI project with no screenshots
12. Excessive emojis that reduce professional tone

## What Does Not Belong in a Repository

Documentation describes the project as it is now. Do not commit point-in-time records:

- plans, roadmaps, task lists and status reports (use issues and pull requests)
- dated reviews, such as dependency, toolchain or modernization reviews
- evidence dumps, such as build logs, test output, scan results and package listings (use workflow artifacts or the pull request)
- working notes and generated summaries

Git history, pull requests and the changelog keep that record. If such a document holds a fact that is still useful, such as why a version is held back or why an advisory does not apply, move that fact to `README.md`, `SECURITY.md`, `docs/ARCHITECTURE.md`, or a comment beside the code or configuration it explains.

## Template Files

These files live only in the [rust-cicd-template](https://github.com/ThreatFlux/rust-cicd-template) repository. Do not keep copies in generated repositories. Link to the template's copy if a document needs one.

| File | Purpose |
|------|---------|
| `README_TEMPLATE.md` | Starter README; becomes the generated project's `README.md` |
| `docs/TEMPLATE_BOOTSTRAP_CHECKLIST.md` | Setup checklist; delete it when setup is done |
| `docs/README_STANDARDS.md` | This document |

Generated repositories keep and adapt `CONTRIBUTING.md`, `SECURITY.md`, `CODE_OF_CONDUCT.md` and `LICENSE`.
