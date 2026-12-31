"""Layouts the optional Dockerfile.debian job must handle; run by the hosted Quick Check."""

import importlib.util
import os
import pathlib
import re
import tempfile
import unittest
from unittest import mock

PATH = pathlib.Path(__file__).parents[1] / "debian_variant.py"
SPEC = importlib.util.spec_from_file_location("debian_variant", PATH)
VARIANT = importlib.util.module_from_spec(SPEC)
SPEC.loader.exec_module(VARIANT)
DOWNSTREAM = "example/service"
WORKFLOW = PATH.parents[1] / ".github/workflows/docker.yml"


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
        self.assertTrue(VARIANT.variant_present(self.root, VARIANT.TEMPLATE_REPOSITORY))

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
        workflow = WORKFLOW.read_text(encoding="utf-8")
        self.job = re.search(r"^  build-debian:\n(?:(?:    .*)?\n)+", workflow, re.M)[0]

    def render(self, text, **context):
        """Fills in the image name as a job with this github context sees it."""
        context = {"repository_id": 1, "run_id": 10, "run_attempt": 1} | context
        declared = re.search(r"^      IMAGE: (.+)$", self.job, re.M)
        for reference in ("${{ env.IMAGE }}", "$IMAGE"):
            text = text.replace(reference, declared[1] if declared else "")
        return re.sub(
            r"\$\{\{ github\.(\w+) \}\}", lambda name: str(context[name[1]]), text
        )

    def loaded(self, **context):
        """The tag that the build step loads."""
        return self.render(re.search(r"^ +tags: (.+)$", self.job, re.M)[1], **context)

    def test_overlapping_job_does_not_replace_the_image_under_check(self):
        daemon = {self.loaded(): "first"}
        for other in ({"run_id": 11}, {"run_attempt": 2}, {"repository_id": 2}):
            daemon[self.loaded(**other)] = "other"
        runs = re.findall(r"docker run .*", self.job)
        used = [re.search(r"debian-variant:[\w-]+", self.render(run)) for run in runs]
        self.assertEqual([daemon[image[0]] for image in used], ["first"] * 3)


if __name__ == "__main__":
    unittest.main()
