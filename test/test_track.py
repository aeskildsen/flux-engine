"""Tests for scripts/track.py: the choice of the newest release, and the
changes that a bump makes to engine-version.env and ugens.toml. They need no
network and no git.

Run: python3 -m unittest discover -s test -p 'test_*.py'
"""

import importlib.util
import sys
import textwrap
import unittest
from pathlib import Path

sys.dont_write_bytecode = True
_spec = importlib.util.spec_from_file_location(
    "track", Path(__file__).resolve().parent.parent / "scripts" / "track.py"
)
track = importlib.util.module_from_spec(_spec)
_spec.loader.exec_module(track)

ROOT = Path(__file__).resolve().parent.parent

ENGINE_VERSION = textwrap.dedent("""\
    # The version of the engine package.
    FLUX_ENGINE_VERSION=0.91.0-flux.3
    """)

UGENS = textwrap.dedent("""\
    # The static UGens of isospin.
    [isospin]
    version = "0.2.0"
    sha256 = "05ebad33e380fa9aab6262cb52f0427a7d3184344b82b24f1b3d681b59b70075"

    [[sources]]
    name = "MiPlaits"
    version = "1.0.0"
    """)

NEW_SHA = "a" * 64


class NewestTag(unittest.TestCase):
    def test_takes_the_highest_release_version(self):
        tags = ["v0.9.0", "v0.91.0", "v0.10.0", "v0.92.0", "v0.89.1"]
        self.assertEqual(track.newest_tag(tags), "v0.92.0")

    def test_leaves_out_tags_that_are_not_releases(self):
        tags = ["v0.92.0", "v0.93.0-beta.1", "v1.0.0rc1", "latest", "0.99.0", "v0.93"]
        self.assertEqual(track.newest_tag(tags), "v0.92.0")

    def test_no_release_tag(self):
        self.assertIsNone(track.newest_tag(["main", "v1.0.0-rc.1"]))

    def test_compares_numbers_not_text(self):
        self.assertTrue(track.is_newer("0.100.0", "0.92.0"))
        self.assertFalse(track.is_newer("0.92.0", "0.92.0"))
        self.assertFalse(track.is_newer("0.91.0", "0.92.0"))


class LsRemote(unittest.TestCase):
    def test_tags_from_ls_remote_output(self):
        out = "abc\trefs/tags/v0.91.0\ndef\trefs/tags/v0.91.0^{}\n123\trefs/tags/v0.92.0\n"
        self.assertEqual(track.tags_from_ls_remote(out), ["v0.91.0", "v0.92.0"])


class EngineVersion(unittest.TestCase):
    def test_new_supersonic_version_starts_at_flux_1(self):
        self.assertEqual(track.next_engine_version("0.91.0-flux.3", "0.92.0"), "0.92.0-flux.1")

    def test_same_supersonic_version_counts_up(self):
        self.assertEqual(track.next_engine_version("0.91.0-flux.3", "0.91.0"), "0.91.0-flux.4")

    def test_bad_version_stops(self):
        with self.assertRaises(track.TrackError):
            track.next_engine_version("0.91.0", "0.91.0")

    def test_set_engine_version_keeps_the_comments(self):
        text = track.set_engine_version(ENGINE_VERSION, "0.92.0-flux.1")
        self.assertEqual(text, ENGINE_VERSION.replace("0.91.0-flux.3", "0.92.0-flux.1"))

    def test_read_engine_version(self):
        self.assertEqual(track.engine_version(ENGINE_VERSION), "0.91.0-flux.3")


class IsospinPin(unittest.TestCase):
    def test_changes_only_the_isospin_entry(self):
        text = track.set_isospin_pin(UGENS, "0.3.0", NEW_SHA)
        expected = UGENS.replace('version = "0.2.0"', 'version = "0.3.0"').replace(
            "05ebad33e380fa9aab6262cb52f0427a7d3184344b82b24f1b3d681b59b70075", NEW_SHA
        )
        self.assertEqual(text, expected)
        # The version of the [[sources]] entry stays.
        self.assertIn('version = "1.0.0"', text)

    def test_the_result_is_valid_toml_with_the_new_pin(self):
        import tomllib

        pin = tomllib.loads(track.set_isospin_pin(UGENS, "0.3.0", NEW_SHA))["isospin"]
        self.assertEqual(pin, {"version": "0.3.0", "sha256": NEW_SHA})

    def test_no_isospin_entry_stops(self):
        with self.assertRaises(track.TrackError):
            track.set_isospin_pin('[[sources]]\nname = "x"\n', "0.3.0", NEW_SHA)

    def test_an_entry_without_sha256_stops(self):
        with self.assertRaises(track.TrackError):
            track.set_isospin_pin('[isospin]\nversion = "0.2.0"\n', "0.3.0", NEW_SHA)

    def test_the_repository_manifest_can_be_changed(self):
        text = (ROOT / "ugens.toml").read_text()
        import tomllib

        pin = tomllib.loads(track.set_isospin_pin(text, "9.9.9", NEW_SHA))["isospin"]
        self.assertEqual(pin, {"version": "9.9.9", "sha256": NEW_SHA})


class Sha256File(unittest.TestCase):
    def test_reads_the_digest_of_the_named_file(self):
        text = f"{NEW_SHA}  isospin-sc-static-0.3.0.tar.gz\n"
        self.assertEqual(track.sha256_from_file(text, "isospin-sc-static-0.3.0.tar.gz"), NEW_SHA)

    def test_other_file_name_stops(self):
        with self.assertRaises(track.TrackError):
            track.sha256_from_file(f"{NEW_SHA}  other.tar.gz\n", "isospin-sc-static-0.3.0.tar.gz")

    def test_malformed_digest_stops(self):
        with self.assertRaises(track.TrackError):
            track.sha256_from_file(
                "abc  isospin-sc-static-0.3.0.tar.gz\n", "isospin-sc-static-0.3.0.tar.gz"
            )


SUPERSONIC_BUMP = track.Bump(
    "SuperSonic", "v0.92.0", "SuperSonic text.", "SuperSonic v0.91.0 → v0.92.0."
)
ISOSPIN_BUMP = track.Bump("isospin", "v0.3.0", "isospin text.", "isospin v0.2.0 → v0.3.0.")


class Proposal(unittest.TestCase):
    def test_names_of_a_supersonic_bump(self):
        out = track.proposal([SUPERSONIC_BUMP], "0.92.0-flux.1")
        self.assertEqual(out["branch"], "track/supersonic-v0.92.0")
        self.assertEqual(out["pr-title"], "Bump SuperSonic to v0.92.0 (engine 0.92.0-flux.1)")
        self.assertEqual(out["issue-title"], "SuperSonic v0.92.0 does not build or pass the tests")

    def test_names_of_an_isospin_bump(self):
        out = track.proposal([ISOSPIN_BUMP], "0.91.0-flux.4")
        self.assertEqual(out["branch"], "track/isospin-v0.3.0")
        self.assertEqual(out["pr-title"], "Bump isospin to v0.3.0 (engine 0.91.0-flux.4)")
        self.assertEqual(out["issue-title"], "isospin v0.3.0 does not build or pass the tests")

    def test_names_of_a_combined_bump(self):
        out = track.proposal([SUPERSONIC_BUMP, ISOSPIN_BUMP], "0.92.0-flux.1")
        self.assertEqual(out["branch"], "track/supersonic-v0.92.0+isospin-v0.3.0")
        self.assertEqual(
            out["pr-title"],
            "Bump SuperSonic to v0.92.0 and isospin to v0.3.0 (engine 0.92.0-flux.1)",
        )
        self.assertEqual(
            out["issue-title"],
            "SuperSonic v0.92.0 and isospin v0.3.0 do not build or pass the tests",
        )

    def test_the_combined_branch_is_a_valid_ref_name(self):
        import subprocess

        branch = track.proposal([SUPERSONIC_BUMP, ISOSPIN_BUMP], "0.92.0-flux.1")["branch"]
        check = subprocess.run(
            ["git", "check-ref-format", "--branch", branch], capture_output=True, check=False
        )
        self.assertEqual(check.returncode, 0)

    def test_the_body_has_each_bump_and_the_engine_version(self):
        body = track.proposal_body([SUPERSONIC_BUMP, ISOSPIN_BUMP], "0.92.0-flux.1")
        self.assertEqual(
            body,
            "SuperSonic text.\n\nisospin text.\n\nThe engine version becomes `0.92.0-flux.1`.\n",
        )


class Outputs(unittest.TestCase):
    def test_github_output_lines(self):
        lines = track.output_lines({"found": "true", "tag": "v0.92.0"})
        self.assertEqual(lines, "found=true\ntag=v0.92.0\n")

    def test_github_output_refuses_a_new_line_in_a_value(self):
        with self.assertRaises(track.TrackError):
            track.output_lines({"title": "a\nb"})


REPO = "https://github.com/aeskildsen/flux-engine"

CHANGELOG = textwrap.dedent(f"""\
    # Changelog

    Text.

    ## [Unreleased]

    ## [0.91.0-flux.3] - 2026-10-26

    ### Added

    - The release workflow.

    [Unreleased]: {REPO}/compare/v0.91.0-flux.3...HEAD
    [0.91.0-flux.3]: {REPO}/compare/v0.91.0-flux.2...v0.91.0-flux.3
    """)


def release(text, lines=("SuperSonic v0.91.0 → v0.92.0.",)):
    return track.release_changelog(text, "0.92.0-flux.1", "0.91.0-flux.3", "2026-12-05", lines)


class Changelog(unittest.TestCase):
    def test_a_bump_makes_a_section_with_its_lines(self):
        out = release(CHANGELOG)
        self.assertIn(
            "## [Unreleased]\n\n"
            "## [0.92.0-flux.1] - 2026-12-05\n\n"
            "### Changed\n\n"
            "- SuperSonic v0.91.0 → v0.92.0.\n\n"
            "## [0.91.0-flux.3] - 2026-10-26\n",
            out,
        )

    def test_each_bump_has_a_line(self):
        out = release(CHANGELOG, ["SuperSonic v0.91.0 → v0.92.0.", "isospin v0.2.0 → v0.3.0."])
        self.assertIn(
            "### Changed\n\n- SuperSonic v0.91.0 → v0.92.0.\n- isospin v0.2.0 → v0.3.0.\n\n",
            out,
        )

    def test_the_unreleased_lines_go_to_the_new_section(self):
        text = CHANGELOG.replace(
            "## [Unreleased]\n",
            "## [Unreleased]\n\n### Added\n\n- A UGen.\n\n### Fixed\n\n- A bug.\n",
        )
        out = release(text)
        self.assertIn(
            "## [Unreleased]\n\n"
            "## [0.92.0-flux.1] - 2026-12-05\n\n"
            "### Added\n\n- A UGen.\n\n"
            "### Changed\n\n- SuperSonic v0.91.0 → v0.92.0.\n\n"
            "### Fixed\n\n- A bug.\n\n"
            "## [0.91.0-flux.3]",
            out,
        )

    def test_the_bump_lines_come_first_in_an_unreleased_changed_section(self):
        text = CHANGELOG.replace(
            "## [Unreleased]\n", "## [Unreleased]\n\n### Changed\n\n- A change.\n"
        )
        out = release(text)
        self.assertIn(
            "### Changed\n\n- SuperSonic v0.91.0 → v0.92.0.\n- A change.\n\n## [0.91.0-flux.3]",
            out,
        )

    def test_the_links_compare_the_new_version(self):
        out = release(CHANGELOG)
        self.assertIn(
            f"[Unreleased]: {REPO}/compare/v0.92.0-flux.1...HEAD\n"
            f"[0.92.0-flux.1]: {REPO}/compare/v0.91.0-flux.3...v0.92.0-flux.1\n"
            f"[0.91.0-flux.3]: {REPO}/compare/v0.91.0-flux.2...v0.91.0-flux.3\n",
            out,
        )

    def test_no_unreleased_section_stops(self):
        with self.assertRaises(track.TrackError):
            release(CHANGELOG.replace("## [Unreleased]\n", ""))

    def test_unreleased_text_without_a_heading_stops(self):
        with self.assertRaises(track.TrackError):
            release(CHANGELOG.replace("## [Unreleased]\n", "## [Unreleased]\n\n- A change.\n"))

    def test_no_unreleased_link_stops(self):
        with self.assertRaises(track.TrackError):
            release(CHANGELOG.replace("[Unreleased]: ", "[Other]: "))

    def test_a_section_for_the_version_stops(self):
        with self.assertRaises(track.TrackError):
            track.release_changelog(
                CHANGELOG, "0.91.0-flux.3", "0.91.0-flux.2", "2026-12-05", ["x"]
            )

    def test_the_repository_changelog_can_be_changed(self):
        text = (ROOT / "CHANGELOG.md").read_text()
        current = track.engine_version((ROOT / "engine-version.env").read_text())
        self.assertIn(f"## [{current}] - ", text)
        out = track.release_changelog(text, "9.9.9-flux.1", current, "2026-12-05", ["x."])
        self.assertIn("## [9.9.9-flux.1] - 2026-12-05\n", out)
        self.assertIn(f"[9.9.9-flux.1]: {REPO}/compare/v{current}...v9.9.9-flux.1\n", out)


if __name__ == "__main__":
    unittest.main()
