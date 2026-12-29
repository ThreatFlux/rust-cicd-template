"""Layouts the optional Dockerfile.debian job must handle; run by the hosted Quick Check."""

import importlib.util
import os
import pathlib
import tempfile
import unittest
from unittest import mock

PATH = pathlib.Path(__file__).parents[1] / "debian_variant.py"
SPEC = importlib.util.spec_from_file_location("debian_variant", PATH)
VARIANT = importlib.util.module_from_spec(SPEC)
SPEC.loader.exec_module(VARIANT)
DOWNSTREAM = "example/service"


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


if __name__ == "__main__":
    unittest.main()
