<div align="center">

# ThreatFlux Rust Project Template

[![CI](https://github.com/ThreatFlux/rust-cicd-template/actions/workflows/ci.yml/badge.svg)](https://github.com/ThreatFlux/rust-cicd-template/actions/workflows/ci.yml)
[![Security](https://github.com/ThreatFlux/rust-cicd-template/actions/workflows/security.yml/badge.svg)](https://github.com/ThreatFlux/rust-cicd-template/actions/workflows/security.yml)
[![License: MIT](https://img.shields.io/badge/License-MIT-blue.svg)](LICENSE)
[![Rust](https://img.shields.io/badge/rust-1.97.1%2B-orange.svg)](https://www.rust-lang.org)
[![GitHub release](https://img.shields.io/github/v/release/ThreatFlux/rust-cicd-template)](https://github.com/ThreatFlux/rust-cicd-template/releases)

**A starting point for Rust projects: CI/CD, security checks, packaging, and governance files.**

[Quick Start](#quick-start) · [What's Included](#whats-included) · [Workflows](#workflows) · [Documentation](docs/)

</div>

---

A template for building, testing, securing, and shipping Rust applications. It uses the Rust 2024 edition and supports both single-crate projects and multi-crate workspaces.

Development, release builds and both Dockerfiles use the toolchain pinned in
[`rust-toolchain.toml`](rust-toolchain.toml). The minimum supported version is
`rust-version` in [`Cargo.toml`](Cargo.toml), and CI checks both.

## Table of Contents

- [Quick Start](#quick-start)
- [What's Included](#whats-included)
- [How It Works](#how-it-works)
- [Single Crate vs Workspace](#single-crate-vs-workspace)
- [Workflows](#workflows)
- [Bootstrap Requirements](#bootstrap-requirements)
- [Configuration Reference](#configuration-reference)
- [Required Secrets](#required-secrets)
- [Makefile Targets](#makefile-targets)
- [Documentation](#documentation)
- [Contributing](#contributing)
- [Security](#security)
- [License](#license)

## Quick Start

### Generate a New Project

```bash
gh repo create my-project --private --clone --template ThreatFlux/rust-cicd-template
cd my-project
mv README_TEMPLATE.md README.md
```

Replace the placeholders listed under [Bootstrap Requirements](#bootstrap-requirements), then verify and install the local tooling:

```bash
make template-check   # fails until the README is swapped and no placeholder is left
make dev-setup
make fmt-check
make lint
```

The [bootstrap checklist](docs/TEMPLATE_BOOTSTRAP_CHECKLIST.md) covers the rest, including which template-only documents to delete.

### Copy Into an Existing Project

```bash
cp -r .github scripts .cargo \
  Makefile Dockerfile Dockerfile.debian .dockerignore deny.toml \
  .editorconfig .pre-commit-config.yaml clippy.toml rustfmt.toml rust-toolchain.toml \
  /path/to/your/project/
mkdir -p /path/to/your/project/docs
cp docs/RELEASING.md /path/to/your/project/docs/
```

This overwrites files of the same name. `fuzz.yml` runs the harness in `fuzz/`, so delete that workflow unless you also adapt `fuzz/`. The other files in `docs/` describe this template and are not meant to be copied.

<p align="right"><a href="#table-of-contents">back to top</a></p>

## What's Included

### CI & Quality

- `rustfmt`, `clippy` (pedantic + nursery), doc tests, feature-combination checks, and MSRV validation
- Code coverage via `cargo-llvm-cov` with LCOV output
- Cross-platform test matrix (Linux, macOS, Windows)
- A `cargo-fuzz` harness and campaign for the example library

### Security

- `cargo audit` and `cargo deny` for advisories, licenses, and supply-chain policy
- CycloneDX SBOM generation for both source and container images
- Secret scanning and OpenSSF Scorecard integration
- Pinned GitHub Actions by commit SHA to prevent upstream tampering

### Packaging & Release

- Release binaries for Linux (x86_64 gnu and musl, aarch64), macOS (arm64 and x86_64), and Windows (x86_64)
- Docker build with Trivy scan, Cosign signing, and OCI image labels
- Reviewed release PRs driven by [Conventional Commits](https://www.conventionalcommits.org/), then exact-commit tagging
- crates.io publishing support

### Project Governance

- `CODEOWNERS`, issue templates, PR template, contributing guide, security policy, and code of conduct
- `.editorconfig`, `rust-toolchain.toml`, `clippy.toml`, `rustfmt.toml`, and optional `pre-commit` hooks
- Bootstrap validation (`make template-check`) to catch unresolved placeholders before first merge

<p align="right"><a href="#table-of-contents">back to top</a></p>

## How It Works

```mermaid
flowchart LR
    subgraph Trigger["Trigger"]
        Push([Push / PR])
        Tag([Tag v*])
        Cron([Weekly Schedule])
    end

    subgraph CI["ci.yml"]
        Fmt[rustfmt]
        Clippy[clippy]
        Test[Tests]
        Docs[Doc build]
        Cov[Coverage]
        MSRV[MSRV check]
        Feat[Feature matrix]
    end

    subgraph Sec["security.yml"]
        Audit[cargo audit]
        Deny[cargo deny]
        SBOM_S[Source SBOM]
        Secrets[Secret scan]
        Score[Scorecard]
    end

    subgraph Rel["release.yml"]
        Build[Cross-compile]
        Pkg[Package assets]
        Publish[crates.io]
        GHR[GitHub Release]
    end

    subgraph Docker["docker.yml"]
        DBuild[Docker build]
        Scan[Trivy scan]
        Sign[Cosign sign]
        SBOM_D[Image SBOM]
        DPush[Push to GHCR]
    end

    subgraph Auto["auto-release.yml"]
        Conv[Conventional Commits]
        Bump[Version bump PR]
        NewTag[Tag accepted main commit]
    end
    Review[Independent review and merge]

    Push --> CI & Sec & Docker
    Cron --> CI & Sec & Docker
    CI -- pass --> Auto
    Sec -- pass --> Auto
    Tag --> Rel
    NewTag -.-> Tag
    Conv --> Bump --> Review --> NewTag
```

<p align="right"><a href="#table-of-contents">back to top</a></p>

## Single Crate vs Workspace

The template ships as a single binary crate but the workflows and Makefile are parameterized to support either layout.

### Single-Crate Projects

- Keep `Cargo.toml` as the root package.
- Set `BINARY_NAME` in the `Makefile` if the binary name differs from the package name.

### Workspace Projects

Convert the root manifest to a workspace and set these repository variables (or Makefile overrides):

| Variable | Purpose |
|----------|---------|
| `RUST_TEMPLATE_BINARY_NAME` | CLI binary to package |
| `RUST_TEMPLATE_BINARY_PACKAGE` | Package that owns the binary |
| `RUST_TEMPLATE_PUBLISH_PACKAGES` | crates.io publish order, space-separated; required when the root manifest has no `[package]` |
| `RUST_TEMPLATE_SBOM_MANIFEST_PATH` | Manifest used for SBOM generation |

See [docs/TEMPLATE_BOOTSTRAP_CHECKLIST.md](docs/TEMPLATE_BOOTSTRAP_CHECKLIST.md) for the full setup checklist.

<p align="right"><a href="#table-of-contents">back to top</a></p>

## Workflows

| Workflow | Purpose | Trigger |
|----------|---------|---------|
| [`ci.yml`](.github/workflows/ci.yml) | Format, lint, test, docs, coverage, MSRV, feature checks | Push, PR, merge queue, weekly, manual |
| [`security.yml`](.github/workflows/security.yml) | Audit, deny, SBOM, secret scanning, Scorecard | Push, PR, merge queue, weekly, manual |
| [`fuzz.yml`](.github/workflows/fuzz.yml) | Fuzz the example library | Push, PR, weekly, manual |
| [`release.yml`](.github/workflows/release.yml) | Build, package, publish, and attach release assets | Tags, manual |
| [`auto-release.yml`](.github/workflows/auto-release.yml) | Propose a release PR, then tag its accepted main commit after exact push checks | CI + Security pass on `main`, weekly, manual |
| [`docker.yml`](.github/workflows/docker.yml) | Build, scan, sign, and SBOM container images | Push to `main`, tags, PRs that touch the image inputs, weekly, manual |

<p align="right"><a href="#table-of-contents">back to top</a></p>

## Bootstrap Requirements

Before merging a generated repo, replace all template placeholders:

| Placeholder | Where |
|-------------|-------|
| Package name, binary name, description | `Cargo.toml` |
| Repository URLs and usernames | `README.md`, badges, clone examples |
| Code owners | `.github/CODEOWNERS` |
| Contact emails | `SECURITY.md` (if not using ThreatFlux defaults) |
| Starter description text | `README.md` |

Then validate:

```bash
make template-check   # Fails if placeholders remain
make fmt-check
make lint             # Hosted CI runs the broader suites
```

<p align="right"><a href="#table-of-contents">back to top</a></p>

## Configuration Reference

### Rust Versions

The template pins two Rust versions. Each is declared in several files that must stay in sync.

The minimum supported Rust version (MSRV):

| File | Field |
|------|-------|
| `Cargo.toml` | `rust-version` |
| `clippy.toml` | `msrv` |
| `Makefile` | `RUST_MSRV` |
| `.github/workflows/ci.yml` | `RUST_MSRV_VERSION`, and the name and `RUSTUP_TOOLCHAIN` of the `msrv` job |
| `README.md`, and `README_TEMPLATE.md` in this template | Rust badge |

The development, CI and release toolchain:

| File | Field |
|------|-------|
| `rust-toolchain.toml` | `channel` |
| `Makefile` | `RUST_TOOLCHAIN` |
| `.github/workflows/ci.yml` | `RUST_STABLE_VERSION`, `RUSTUP_TOOLCHAIN`, and the `test` matrix |
| `.github/workflows/release.yml` | `RUST_VERSION`, `RUSTUP_TOOLCHAIN` |
| `.github/workflows/security.yml` | `RUST_VERSION`, `RUSTUP_TOOLCHAIN` in three jobs |
| `Dockerfile`, `Dockerfile.debian` | `FROM rust:` tag and digest, and the version checks after it |

### Makefile Overrides

| Variable | Default | Purpose |
|----------|---------|---------|
| `BINARY_NAME` | `rust-cicd-template` | Name of the compiled binary |
| `BINARY_PACKAGE` | _(empty)_ | Workspace package owning the binary |
| `SBOM_MANIFEST_PATH` | `Cargo.toml` | Manifest for SBOM generation |
| `PUBLISH_PACKAGES` | _(empty)_ | Ordered list of crates to publish |

### Docker Defaults

| Setting | Behavior |
|---------|----------|
| `DOCKER_REGISTRY` | Auto-derived from GitHub remote owner |
| OCI image labels | Neutral defaults; overridable via build args |
| Base image tags | `docker.yml` publishes the builder stage as `base-rust-<channel>` and `base-rust-latest` |

### Dependency Updates

Dependabot checks Cargo, GitHub Actions, and Docker together at 06:00 UTC each day
and opens one pull request for available version updates. Security updates are
grouped separately within Cargo and GitHub Actions.

### Container Images

Repository-specific values are build ARGs that `docker.yml` fills in from repository
variables. Customize by setting a variable where one exists instead of editing the
Dockerfile, so that later template updates stay easy to merge.

The runtime is distroless (`gcr.io/distroless/cc-debian13:nonroot`, uid 65532, no shell or
package manager), built from the Debian 13 (trixie) Rust image so the binary's glibc matches
the runtime, and all base images are digest-pinned. Dependabot refreshes each
Dockerfile's first `FROM` (the Rust builder); maintainers refresh the later runtime digest
with the `docker buildx imagetools inspect` command documented in the Dockerfiles.

`docker.yml` pushes the multi-arch image to GHCR (`ghcr.io/<owner>/<repo>`), signs it with
Cosign keyless signing and keeps an SPDX SBOM. Docker Hub is opt-in: it is used only when
`RUST_TEMPLATE_PUBLISH_DOCKERHUB` is `true` (see
[Docker Hub publishing](docs/RELEASING.md#docker-hub-publishing)).

| Repository variable | Default | Purpose |
|---------------------|---------|---------|
| `RUST_TEMPLATE_BINARY_NAME` | `rust-cicd-template` | Cargo `--bin` target to build; set it in every generated project |
| `RUST_TEMPLATE_BINARY_PACKAGE` | _(empty)_ | Workspace member (`-p`), if any |
| `RUST_TEMPLATE_CLI_NAME` | binary name | Friendly name symlinked next to `/usr/local/bin/app` |
| `RUST_TEMPLATE_SBOM_MANIFEST_PATH` | `Cargo.toml` | Manifest handed to cargo-cyclonedx |
| `RUST_TEMPLATE_EXTRA_BUILD_PACKAGES` | _(empty)_ | Extra apt packages needed to **compile**, e.g. `clang lld` |
| `RUST_TEMPLATE_EXTRA_RUNTIME_PACKAGES` | _(empty)_ | Extra apt packages needed at **runtime**; only honoured by `Dockerfile.debian` |
| `RUST_TEMPLATE_APP_PORT` | `8080` | `EXPOSE` metadata |
| `RUST_TEMPLATE_DOCKERFILE` | `Dockerfile` | Set to `Dockerfile.debian` to opt into the shell variant |
| `RUST_TEMPLATE_PUBLISH_DOCKERHUB` | _(unset, off)_ | `true` also pushes and signs the image on Docker Hub; anything else publishes to GHCR only ([Docker Hub publishing](docs/RELEASING.md#docker-hub-publishing)) |
| `RUST_TEMPLATE_DOCKERHUB_NAMESPACE` | `threatflux` | Docker Hub namespace, used only when Docker Hub publishing is on |

`release.yml`, `security.yml` and `docker.yml` all read `RUST_TEMPLATE_BINARY_NAME`.

The binary is installed at a fixed `/usr/local/bin/app` because exec-form `ENTRYPOINT` and
`HEALTHCHECK` cannot expand build ARGs; `CLI_NAME` becomes a symlink beside it.

**CLI contract.** The image `HEALTHCHECK` runs `app --version`, so every binary shipped in it
must support `--version` (exit 0), `--help` (exit 0), and exit non-zero on an unrecognized
argument. See `src/main.rs` for a dependency-free reference implementation.

#### When to use `Dockerfile.debian`

Prefer the default. Reach for the sanctioned `Dockerfile.debian` variant only when
distroless genuinely cannot work:

1. The application **shells out at runtime** — distroless has no shell.
2. The application needs **extra runtime OS packages** (`RUST_TEMPLATE_EXTRA_RUNTIME_PACKAGES`)
   — distroless has no package manager.

The trade-off is real: the debian variant measures ~171 MB against ~24 MB for distroless, and
carries a shell, apt, and coreutils in the final image. Adopting it is a deliberate choice —
record the reason in your repo's README so a later audit doesn't "fix" it back.

### Runner Variables

Defaults to GitHub-hosted runners. Set these only for custom runner labels:

`RUST_TEMPLATE_RUNNER_UBUNTU` · `RUST_TEMPLATE_RUNNER_MACOS` · `RUST_TEMPLATE_RUNNER_WINDOWS` · `RUST_TEMPLATE_RUNNER_MACOS_ARM64` · `RUST_TEMPLATE_RUNNER_MACOS_X64`

<p align="right"><a href="#table-of-contents">back to top</a></p>

## Required Secrets

| Secret | Purpose |
|--------|---------|
| `GITHUB_TOKEN` | Release branch/PR and tag fallback, GitHub Release assets, workflow dispatch, and GHCR publishing |
| `RUST_TEMPLATE_RELEASE_APP_PRIVATE_KEY` (optional) | Private key of a GitHub App that opens release PRs and tags accepted commits; set it together with the `RUST_TEMPLATE_RELEASE_APP_ID` variable |
| `DOCKERHUB_USERNAME`, `DOCKERHUB_TOKEN` (optional) | Docker Hub push and signing; read only when `RUST_TEMPLATE_PUBLISH_DOCKERHUB` is `true` |

Auto Release falls back to `GITHUB_TOKEN` when no release App is configured. Its PR
`opened` or `synchronize` event creates approval-required CI and Security runs; a
maintainer with write access must approve those workflow runs separately from reviewing
the PR. Its branch push creates no push runs, and Auto Release dispatches
`release.yml` and `docker.yml` for a tag it just creates. With an App (the repository
pair above or, when neither of those is set, the ThreatFlux organization's
`TF_AUTOMATION_APP_ID` and `TF_AUTOMATION_APP_PRIVATE_KEY`), the App's tag push starts
them directly. Both paths require the release PR to merge under review rules; neither
pushes a release commit directly to `main`. A pair with only one value set fails the run. See
[docs/RELEASING.md](docs/RELEASING.md#release-token).

crates.io publishing needs no secret: `release.yml` publishes through
[crates.io trusted publishing](https://crates.io/docs/trusted-publishing) (GitHub OIDC) from
the `crates-io` environment. Configure the crate's trusted publisher and that environment as
described in [docs/RELEASING.md](docs/RELEASING.md#cratesio-publishing). Set the repository
variable `CRATES_IO_PUBLISH` to `false` to skip crates.io (a dry run still runs
`cargo publish --dry-run`); this template repository sets it, so its own releases never
publish the `rust-cicd-template` crate.

<p align="right"><a href="#table-of-contents">back to top</a></p>

## Makefile Targets

```bash
make help             # Show all available targets
make dev-setup        # Install development tools
make template-check   # Validate bootstrap placeholders
make ci               # Full CI (fmt, lint, test, features, docs, security)
make ci-quick         # Quick CI (fmt, lint, check)
make build            # Debug build
make build-release    # Release build
make test             # Run all tests
make test-verbose     # Run tests with output
make test-doc         # Run doc tests
make test-features    # Test feature combinations
make fmt              # Format code
make lint             # Run clippy
make lint-strict      # Run clippy (pedantic + nursery + cargo)
make coverage         # Generate LCOV coverage report
make coverage-html    # Generate HTML coverage report
make audit            # Security advisory check
make deny             # License and supply-chain check
make sbom             # Generate CycloneDX SBOM
make docker-build     # Build Docker image
make docs             # Build rustdoc
make msrv             # Verify minimum supported Rust version
make install-hooks    # Install git hooks for this worktree
make clean            # Remove build artifacts
```

<p align="right"><a href="#table-of-contents">back to top</a></p>

## Documentation

Most documents start with a comment block that explains what makes a good version of that file. [docs/README.md](docs/README.md) says which ones a generated project should adapt and which stay in this repository.

| Document | Purpose |
|----------|---------|
| [docs/README.md](docs/README.md) | Documentation index and naming conventions |
| [docs/README_STANDARDS.md](docs/README_STANDARDS.md) | README style guide, and what does not belong in a repository |
| [docs/ARCHITECTURE.md](docs/ARCHITECTURE.md) | High-level codemap and design decisions |
| [docs/CHANGELOG.md](docs/CHANGELOG.md) | Version history (Keep a Changelog format) |
| [docs/RELEASING.md](docs/RELEASING.md) | Maintainer release runbook |
| [docs/FAQ.md](docs/FAQ.md) | Common setup and customization questions |
| [docs/TEMPLATE_BOOTSTRAP_CHECKLIST.md](docs/TEMPLATE_BOOTSTRAP_CHECKLIST.md) | Post-generation setup checklist |

The starter README for generated projects lives in [README_TEMPLATE.md](README_TEMPLATE.md).

<p align="right"><a href="#table-of-contents">back to top</a></p>

## Contributing

Contributions are welcome. See [CONTRIBUTING.md](CONTRIBUTING.md) for development setup, commit conventions, and PR guidelines.

## Security

See [SECURITY.md](SECURITY.md) for vulnerability reporting instructions.

## License

This project is licensed under the [MIT License](LICENSE).

---

<div align="center">

Built and maintained by [ThreatFlux](https://github.com/ThreatFlux)

</div>
