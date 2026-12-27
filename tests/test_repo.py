"""Repo integrity tests: screenshots, README, prompts, demo.

Stdlib + Pillow only. Run from the repo root:
    python3 -m unittest discover -s tests -v
"""

import hashlib
import re
import unittest
from pathlib import Path

from PIL import Image

ROOT = Path(__file__).resolve().parent.parent
SHOTS = ROOT / "screenshots"

STEP_FILES = [
    "step-0-baseline.jpg",
    "step-1-erosion-noise.jpg",
    "step-2-pbr-materials.jpg",
    "step-3-wave-shader.jpg",
    "step-4-atmospheric-scattering.jpg",
    "step-5-volumetric-clouds.jpg",
    "step-6-motion-blur-color-grading.jpg",
]
TECHNIQUES = [
    "erosion noise",
    "pbr materials",
    "wave shader",
    "atmospheric scattering",
    "volumetric clouds",
    "motion blur",
    "color grading",
]
REEL_URL = "https://www.instagram.com/reel/DhbkxNLgEUj/"


class TestScreenshots(unittest.TestCase):
    def test_step_screenshots_exist_jpeg_1280x720(self):
        for name in STEP_FILES:
            path = SHOTS / name
            self.assertTrue(path.is_file(), f"missing {name}")
            with Image.open(path) as img:
                self.assertEqual(img.format, "JPEG", name)
                self.assertEqual(img.size, (1280, 720), name)

    def test_cover_exists_and_opens(self):
        path = SHOTS / "reel-cover.jpg"
        self.assertTrue(path.is_file(), "missing reel-cover.jpg")
        with Image.open(path) as img:
            self.assertEqual(img.format, "JPEG")
            self.assertGreater(img.size[0], 0)
            self.assertGreater(img.size[1], 0)

    def test_step_screenshots_pairwise_distinct(self):
        hashes = {}
        for name in STEP_FILES:
            digest = hashlib.sha256((SHOTS / name).read_bytes()).hexdigest()
            self.assertNotIn(digest, hashes,
                             f"{name} duplicates {hashes.get(digest)}")
            hashes[digest] = name
        self.assertEqual(len(hashes), len(STEP_FILES))

    def test_screenshots_are_light(self):
        for name in STEP_FILES:
            size = (SHOTS / name).stat().st_size
            self.assertLess(size, 350 * 1024, f"{name} is {size} bytes")


class TestReadme(unittest.TestCase):
    @classmethod
    def setUpClass(cls):
        cls.readme = (ROOT / "README.md").read_text(encoding="utf-8")

    def test_embeds_all_screenshots(self):
        for name in STEP_FILES + ["reel-cover.jpg"]:
            self.assertIn(f"screenshots/{name}", self.readme, name)

    def test_links_reel_and_credits_creator(self):
        self.assertIn(REEL_URL, self.readme)
        self.assertIn("itsflxkzy", self.readme)

    def test_names_all_techniques(self):
        lower = self.readme.lower()
        for technique in TECHNIQUES:
            self.assertIn(technique, lower, technique)

    def test_honest_notes_present(self):
        lower = self.readme.lower()
        self.assertIn("reconstruction", lower)
        self.assertIn("not frames from his video", lower)


class TestPrompts(unittest.TestCase):
    @classmethod
    def setUpClass(cls):
        cls.prompts = (ROOT / "prompts.md").read_text(encoding="utf-8")

    def test_six_numbered_sections(self):
        headings = re.findall(r"^##\s+([1-6])\.\s+(.+)$", self.prompts,
                              flags=re.MULTILINE)
        self.assertEqual([n for n, _ in headings],
                         ["1", "2", "3", "4", "5", "6"])

    def test_each_technique_named(self):
        lower = self.prompts.lower()
        for technique in TECHNIQUES:
            self.assertIn(technique, lower, technique)

    def test_labelled_reconstruction(self):
        self.assertIn("reconstruction", self.prompts.lower())


class TestDemo(unittest.TestCase):
    @classmethod
    def setUpClass(cls):
        cls.html = (ROOT / "index.html").read_text(encoding="utf-8")

    def test_contains_all_technique_names(self):
        lower = self.html.lower()
        for technique in TECHNIQUES:
            self.assertIn(technique, lower, technique)

    def test_graphics_hud_and_readouts(self):
        self.assertIn("GRAPHICS", self.html)
        self.assertIn("KTS", self.html)
        self.assertIn("FT", self.html)

    def test_three_js_pinned_and_fallback(self):
        self.assertIn("three@0.160.0", self.html)
        self.assertIn("fallback", self.html.lower())


class TestRepoFiles(unittest.TestCase):
    def test_expected_files_exist(self):
        for rel in ["README.md", "index.html", "prompts.md", "research.md",
                    "LICENSE", ".gitignore", "tools/make_screenshots.py"]:
            self.assertTrue((ROOT / rel).is_file(), rel)

    def test_license_is_mit_claudio(self):
        text = (ROOT / "LICENSE").read_text(encoding="utf-8")
        self.assertIn("MIT License", text)
        self.assertIn("Claudio Atilano", text)


if __name__ == "__main__":
    unittest.main()
