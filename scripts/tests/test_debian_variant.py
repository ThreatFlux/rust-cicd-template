"""Layouts the optional Dockerfile.debian job must handle; run by the hosted Quick Check."""

import importlib.util
import os
import pathlib
import re
import subprocess
import tempfile
import textwrap
import unittest
from unittest import mock

PATH = pathlib.Path(__file__).parents[1] / "debian_variant.py"
SPEC = importlib.util.spec_from_file_location("debian_variant", PATH)
VARIANT = importlib.util.module_from_spec(SPEC)
SPEC.loader.exec_module(VARIANT)
DOWNSTREAM = "example/service"
WORKFLOW = PATH.parents[1] / ".github/workflows/docker.yml"
# Stands in for a daemon: `images` maps each tag to the job that loaded it last.
DOCKER = """#!/bin/sh
for argument; do
  if [ -f "$DAEMON/images/$argument" ]; then cat "$DAEMON/images/$argument" >> "$DAEMON/checked"; fi
done
case "$*" in *" -u") echo 65532 ;; esac
"""


class DebianVariant(unittest.TestCase):
    def setUp(self):
        directory = tempfile.TemporaryDirectory()
        self.addCleanup(directory.cleanup)
        self.root = pathlib.Path(directory.name)
        (self.root / "Dockerfile").touch()

    def test_default_only_project_skips_the_variant(self):
        self.assertFalse(VARIANT.variant_present(self.root, DOWNSTREAM))

    def test_project_with_both_files_builds_the_variant(self):
        (self.root / VARIANT.VARIANT).touch()
        self.assertTrue(VARIANT.variant_present(self.root, DOWNSTREAM))

    def test_template_builds_the_variant(self):
        (self.root / VARIANT.VARIANT).touch()
        self.assertTrue(
            VARIANT.variant_present(self.root, VARIANT.TEMPLATE_REPOSITORY)
        )

    def test_template_cannot_drop_the_variant(self):
        with self.assertRaises(ValueError):
            VARIANT.variant_present(self.root, VARIANT.TEMPLATE_REPOSITORY)

    def test_job_output_follows_the_layout(self):
        output = self.root / "output"
        environment = {"GITHUB_REPOSITORY": DOWNSTREAM, "GITHUB_OUTPUT": str(output)}
        with (
            mock.patch.dict(os.environ, environment),
            mock.patch.object(VARIANT.Path, "cwd", return_value=self.root),
        ):
            VARIANT.main()
            (self.root / VARIANT.VARIANT).touch()
            VARIANT.main()
        self.assertEqual(output.read_text(), "present=false\npresent=true\n")


class SharedDaemon(unittest.TestCase):
    """Jobs that overlap on one Docker daemon must each check their own image."""

    def setUp(self):
        directory = tempfile.TemporaryDirectory()
        self.addCleanup(directory.cleanup)
        self.root = pathlib.Path(directory.name)
        (self.root / "images").mkdir()
        (self.root / "docker").write_text(DOCKER)
        (self.root / "docker").chmod(0o755)
        workflow = WORKFLOW.read_text()
        self.job = re.search(r"^  build-debian:\n(?:(?:    .*)?\n)+", workflow, re.M)[0]

    def image(self, **context):
        """The tag that the build step loads in a job with this github context."""
        context = {"repository_id": 1, "run_id": 10, "run_attempt": 1} | context
        tag = re.search(r"^ +tags: (.+)$", self.job, re.M)[1]
        declared = re.search(r"^      IMAGE: (.+)$", self.job, re.M)
        tag = tag.replace("${{ env.IMAGE }}", declared[1] if declared else "")
        return re.sub(
            r"\$\{\{ github\.(\w+) \}\}", lambda name: str(context[name[1]]), tag
        )

    def check(self, image):
        """Runs the workflow's own checks and returns whose images they used."""
        script = re.search(
            r"name: Check the binary, the shell and the user\n.*?run: \|\n((?: {10}[^\n]*\n)+)",
            self.job,
            re.S,
        )[1]
        environment = os.environ | {
            "PATH": f"{self.root}{os.pathsep}{os.environ['PATH']}",
            "DAEMON": str(self.root),
            "IMAGE": image,
        }
        subprocess.run(
            ["bash", "-e", "-c", textwrap.dedent(script)],
            env=environment,
            check=True,
        )
        return (self.root / "checked").read_text().split()

    def test_overlapping_job_does_not_replace_the_image_under_check(self):
        first = self.image()
        others = [{"run_id": 11}, {"run_attempt": 2}, {"repository_id": 2}]
        (self.root / "images" / first).write_text("first\n")
        for other in others:
            (self.root / "images" / self.image(**other)).write_text("other\n")
        self.assertEqual(self.check(first), ["first"] * 3)


if __name__ == "__main__":
    unittest.main()
