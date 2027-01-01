# Frequently Asked Questions

<!--
  FAQ.md — What makes this document good:

  A FAQ reduces repeated support questions by answering them in a searchable,
  scannable flat file. It complements the README (which should stay concise)
  and the full docs (which are organized by topic, not by question).

  Best practices:
  - Use actual questions from issues, discussions, or support channels.
  - Write each answer as a self-contained block — readers jump to one Q, not read linearly.
  - Keep answers short (3-5 sentences max). Link to docs for depth.
  - Group questions by theme if the FAQ exceeds ~15 entries.
  - Remove questions that become obsolete after breaking changes.
  - Use a flat H3 structure so GitHub's TOC auto-generates a clickable list.

  Standard name: FAQ.md (root or docs/)
  When to include: Any project that receives recurring questions in issues.
-->

### How do I use this template?

```bash
gh repo create my-project --private --clone --template ThreatFlux/rust-cicd-template
cd my-project
```

Then follow the [Bootstrap Checklist](TEMPLATE_BOOTSTRAP_CHECKLIST.md) to replace placeholders, swap the README, and validate with `make template-check`.

### Can I use this for a library crate instead of a binary?

Yes. `src/lib.rs` is already a library target. Remove the `[[bin]]` section from `Cargo.toml`, `src/main.rs` and `tests/cli_contract.rs`, then delete `docker.yml` and both Dockerfiles. `release.yml` packages a binary in its `build` job, so remove that job and the references to it. The `GITHUB_TOKEN` fallback in `auto-release.yml` also dispatches `docker.yml`, so drop it from that list. The CI and security workflows need no change.

### How do I add a new crate to a workspace?

1. Create the crate directory: `cargo new crates/my-crate --lib`
2. Add it to the root `Cargo.toml` workspace members list.
3. Set `RUST_TEMPLATE_PUBLISH_PACKAGES` to include the new crate in publish order.
4. Run `make fmt-check` and `make lint`, then check the exact pushed commit's hosted CI results for the workspace build and tests.

### Why does `make template-check` fail?

Either a placeholder is left, or `README.md` has not been swapped for `README_TEMPLATE.md`. The output names each file and placeholder. Fix them, then re-run `make template-check`.

### How do I change the MSRV?

Update every file in the MSRV table under [Rust Versions](https://github.com/ThreatFlux/rust-cicd-template#rust-versions), then run `make msrv`. The development toolchain in `rust-toolchain.toml`, the workflows and the Dockerfiles is a separate, newer version with its own table there.

### How do I skip crates.io publishing?

Set the `CRATES_IO_PUBLISH` repository variable to `false`:

```bash
gh variable set CRATES_IO_PUBLISH --repo OWNER/REPO --body false
```

Real releases then skip crates.io and log why; `release.yml` dry runs still run `cargo publish --dry-run`. Unset or `true` publishes through crates.io trusted publishing, which needs no registry secret. See [RELEASING.md](RELEASING.md#cratesio-publishing) for the one-time crates.io setup.

### How do I use custom CI runners?

Set the appropriate repository variable. For example, to use a self-hosted Ubuntu runner:

1. Go to **Settings → Variables → Actions** in your GitHub repo.
2. Create `RUST_TEMPLATE_RUNNER_UBUNTU` with your runner label (e.g., `self-hosted`).

The workflows read these variables at runtime and fall back to GitHub-hosted runners if unset.

### How do I disable a workflow I don't need?

Delete the workflow file from `.github/workflows/`. If you remove `auto-release.yml`, you'll need to tag releases manually — see [RELEASING.md](RELEASING.md).

### The Docker build fails — what's wrong?

Common causes:

1. **Binary name mismatch** — ensure `BINARY_NAME` in the Makefile, and the `RUST_TEMPLATE_BINARY_NAME` repository variable for CI, match the `[[bin]]` name in `Cargo.toml`.
2. **Missing system dependencies** — if your crate depends on system libraries (e.g., OpenSSL), set the `RUST_TEMPLATE_EXTRA_BUILD_PACKAGES` repository variable, or pass `--build-arg EXTRA_BUILD_PACKAGES="..."` to a local `docker build`. If it also needs them at runtime, use `Dockerfile.debian` (see [Container Images](https://github.com/ThreatFlux/rust-cicd-template#container-images)).
3. **Workspace path issues** — for workspaces, set `BINARY_PACKAGE` (`RUST_TEMPLATE_BINARY_PACKAGE` in CI) to the crate that owns the binary.

### How do I add code coverage badges?

1. Enable Codecov or Coveralls for your repository.
2. Add the secret (`CODECOV_TOKEN`) to your repo, and a step to the `coverage` job in `ci.yml` that uploads `lcov.info`. The template only keeps the report as a workflow artifact.
3. Add the badge to your README:
   ```markdown
   [![codecov](https://codecov.io/gh/ThreatFlux/PROJECT_NAME/branch/main/graph/badge.svg)](https://codecov.io/gh/ThreatFlux/PROJECT_NAME)
   ```

The `make coverage` target already generates LCOV output compatible with both services.
