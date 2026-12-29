#!/usr/bin/env python3
"""Decide whether a pull request can build the optional Dockerfile.debian variant."""

from __future__ import annotations

import os
from pathlib import Path

TEMPLATE_REPOSITORY = "ThreatFlux/rust-cicd-template"
VARIANT = "Dockerfile.debian"


def variant_present(root: Path, repository: str) -> bool:
    """Only the template must ship the variant; projects may copy just Dockerfile."""
    if (root / VARIANT).is_file():
        return True
    if repository.lower() == TEMPLATE_REPOSITORY.lower():
        raise ValueError(f"{VARIANT} is missing, and the template must ship it")
    return False


def main() -> None:
    present = variant_present(Path.cwd(), os.environ["GITHUB_REPOSITORY"])
    if not present:
        print(f"::notice::This project has no {VARIANT}, so there is no variant to build.")
    with Path(os.environ["GITHUB_OUTPUT"]).open("a", encoding="utf-8") as output:
        output.write(f"present={str(present).lower()}\n")


if __name__ == "__main__":
    main()
