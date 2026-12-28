"""Behavioral tests for Homebrew formula and cask synchronization."""
import importlib.util
import io
import json
from pathlib import Path
import tempfile
import unittest
from unittest.mock import patch

SCRIPT = Path(__file__).resolve().parents[1] / "sync.py"


def load_sync_module():
    spec = importlib.util.spec_from_file_location("tap_sync", SCRIPT)
    module = importlib.util.module_from_spec(spec)
    assert spec.loader is not None
    spec.loader.exec_module(module)
    return module


def cli_release(name: str, tag: str, *, stem_with_tag: bool, draft: bool = False, prerelease: bool = False) -> dict:
    stem = f"{name}-{tag}" if stem_with_tag else name
    targets = [
        ("aarch64-apple-darwin", "1"),
        ("x86_64-apple-darwin", "2"),
        ("aarch64-unknown-linux-gnu", "3"),
        ("x86_64-unknown-linux-gnu", "4"),
    ]
    return {
        "tag_name": tag,
        "draft": draft,
        "prerelease": prerelease,
        "assets": [
            {"name": f"{stem}-{target}.tar.xz", "digest": f"sha256:{digit * 64}"}
            for target, digit in targets
        ],
    }


def ropy_release(tag: str = "0.7.3", *, arm: str = "a", intel: str = "b", draft: bool = False, prerelease: bool = False) -> dict:
    return {
        "tag_name": tag,
        "draft": draft,
        "prerelease": prerelease,
        "assets": [
            {"name": "ropy-aarch64-apple-darwin.dmg", "digest": f"sha256:{arm * 64}"},
            {"name": "ropy-x86_64-apple-darwin.dmg", "digest": f"sha256:{intel * 64}"},
        ],
    }


class TapSyncTests(unittest.TestCase):
    def setUp(self):
        self.sync = load_sync_module()

    def test_formula_descriptions_respect_homebrew_length_limit(self):
        for name, spec in self.sync.FORMULAE.items():
            with self.subTest(project=name):
                self.assertLess(len(spec.desc), 80)

    def test_render_formula_supports_tagged_assets_and_install_extras(self):
        spec = self.sync.FormulaSpec(
            name="demo",
            desc="Demo CLI",
            license_expr='any_of: ["MIT", "Apache-2.0"]',
            asset_stem_with_tag=True,
            install_extras=(
                'zsh_completion.install "completions/_demo" if File.exist?("completions/_demo")',
                'pkgshare.install "skills/demo"',
            ),
        )
        result = self.sync.render_formula(spec, cli_release("demo", "v0.3.2", stem_with_tag=True))
        self.assertEqual(result.target_relpath, "Formula/demo.rb")
        self.assertEqual(result.commit_message, "Update demo formula to v0.3.2")
        self.assertIn('version "0.3.2"', result.content)
        self.assertIn("demo-v0.3.2-aarch64-apple-darwin.tar.xz", result.content)
        self.assertIn('sha256 "' + "1" * 64 + '"', result.content)
        self.assertIn('zsh_completion.install "completions/_demo"', result.content)
        self.assertIn('pkgshare.install "skills/demo"', result.content)

    def test_render_mdref_formula_keeps_the_tag_only_in_the_download_path(self):
        for tag in ("0.6.0", "v0.6.1"):
            with self.subTest(tag=tag):
                result = self.sync.render_project("mdref", cli_release("mdref", tag, stem_with_tag=False))
                self.assertEqual(result.target_relpath, "Formula/mdref.rb")
                self.assertIn(f'version "{tag.removeprefix("v")}"', result.content)
                self.assertIn(f"releases/download/{tag}/mdref-aarch64-apple-darwin.tar.xz", result.content)
                self.assertNotIn("pkgshare.install", result.content)

    def test_render_ropy_cask_uses_published_digests_and_quarantine_cleanup(self):
        result = self.sync.render_project("ropy", ropy_release("0.7.3", arm="a", intel="b"))
        self.assertEqual(result.target_relpath, "Casks/ropy.rb")
        self.assertEqual(result.commit_message, "Update ropy cask to 0.7.3")
        self.assertIn('conflicts_with cask: "ropy@prerelease"', result.content)
        self.assertIn("/updates/latest.json", result.content)
        self.assertIn('arm:   "' + "a" * 64 + '"', result.content)
        self.assertIn('intel: "' + "b" * 64 + '"', result.content)
        self.assertIn('run "/usr/bin/xattr",', result.content)
        self.assertIn('args:         ["-r", "-d", "com.apple.quarantine", "{{appdir}}/Ropy.app"]', result.content)
        self.assertIn("must_succeed: true", result.content)
        self.assertNotIn(".ropy-managed", result.content)
        self.assertNotIn("auto_updates true", result.content)
        self.assertNotIn("sudo:", result.content)

    def test_ropy_channel_manifests_select_the_release_in_the_same_upstream_repo(self):
        for project, channel, tag in [
            ("ropy", "latest", "0.7.5"),
            ("ropy", "latest", "v0.8.1"),
            ("ropy@prerelease", "prerelease", "v0.8.1-rc.1"),
            ("ropy@prerelease", "prerelease", "0.8.0"),
        ]:
            with self.subTest(project=project, tag=tag):
                manifest = io.BytesIO(json.dumps({"tag_name": tag}).encode())
                release = ropy_release(tag, prerelease="-" in tag)
                with (
                    patch.object(self.sync, "urlopen", return_value=manifest) as pages,
                    patch.object(self.sync.subprocess, "check_output", return_value=json.dumps(release)) as gh,
                ):
                    self.assertEqual(self.sync.fetch_release(project), release)
                    self.assertEqual(pages.call_args.args[0], f"https://weihyo.github.io/ropy/updates/{channel}.json")
                    self.assertIn(f"repos/weihyo/ropy/releases/tags/{tag}", gh.call_args.args[0])
                cask = self.sync.render_project(project, release).content
                version = tag.removeprefix("v")
                self.assertIn(f'version "{version}"', cask)
                self.assertIn(f"/download/{tag}/ropy-", cask.replace("#{version}", version))

    def test_ropy_release_job_uses_fresh_tag_and_rejects_mismatched_release(self):
        tag = "v0.8.1-rc.1"
        release = ropy_release(tag, prerelease=True)
        with (
            patch.object(self.sync, "urlopen", side_effect=AssertionError("Pages is not deployed yet")),
            patch.object(self.sync.subprocess, "check_output", return_value=json.dumps(release)),
        ):
            self.assertEqual(self.sync.fetch_release("ropy@prerelease", ropy_tag=tag), release)
            with self.assertRaises(ValueError):
                self.sync.fetch_release("ropy@prerelease", ropy_tag="0.8.1-rc.1")

    def test_ropy_prerelease_cask_tracks_rc_then_stable_without_switching_tokens(self):
        token = "ropy@prerelease"
        with tempfile.TemporaryDirectory() as directory:
            root = Path(directory)
            path = root / "Casks/ropy@prerelease.rb"

            def sync(tag, arm="a"):
                release = ropy_release(tag, prerelease="-" in tag, arm=arm)
                self.sync.sync_projects([token], root=root, fetcher=lambda _: release)
                return path.read_text(encoding="utf-8")

            rc = sync("0.8.0-rc.1")
            self.assertIn('cask "ropy@prerelease"', rc)
            self.assertIn('version "0.8.0-rc.1"', rc)
            self.assertIn('conflicts_with cask: "ropy"', rc)
            self.assertIn("/updates/prerelease.json", rc)
            self.assertIn('touch "Ropy.app/Contents/.ropy-managed", base: :appdir', rc)
            self.assertEqual(sync("0.8.0-rc.1"), rc)
            with self.assertRaisesRegex(ValueError, "Checksums changed"):
                sync("0.8.0-rc.1", arm="f")
            sync("0.8.0-rc.2")
            sync("0.8.0-rc.10")
            with self.assertRaisesRegex(ValueError, "downgrade"):
                sync("0.8.0-rc.9")
            stable = sync("0.8.0")
            self.assertIn('version "0.8.0"', stable)
            self.assertIn('cask "ropy@prerelease"', stable)
            self.assertNotIn(".ropy-managed", stable)
            with self.assertRaisesRegex(ValueError, "downgrade"):
                sync("0.8.0-rc.11")
            self.assertEqual(path.read_text(encoding="utf-8"), stable)

    def test_rejects_draft_prerelease_and_invalid_tags(self):
        cases = [
            ("mdref", cli_release("mdref", "v0.6.1", stem_with_tag=False, draft=True)),
            ("mdref", cli_release("mdref", "v0.6.1", stem_with_tag=False, prerelease=True)),
            ("mdref", cli_release("mdref", "vv0.6.1", stem_with_tag=False)),
            ("mdref", cli_release("mdref", "v0.6.1-rc.1", stem_with_tag=False)),
            ("ropy", ropy_release("V0.8.1")),
            ("ropy", ropy_release("vv0.8.1")),
            ("ropy", ropy_release("v0.8.1-rc.1")),
            ("ropy", ropy_release("0.7.4-beta.1")),
            ("ropy", ropy_release("0.8.0", prerelease=True)),
            ("ropy@prerelease", ropy_release("0.8.0-beta", draft=True)),
            ("ropy@prerelease", ropy_release("0.8.0-rc.01")),
            ("ropy@prerelease", ropy_release("0.8.0-rc.1/other")),
            ("ropy", ropy_release('0.7.3"')),
        ]
        for project, release in cases:
            with self.subTest(project=project, tag=release["tag_name"]):
                with self.assertRaises(ValueError):
                    self.sync.render_project(project, release)

    def test_rejects_missing_or_invalid_digest(self):
        release = ropy_release("0.7.3")
        release["assets"][1]["digest"] = None
        with self.assertRaises(ValueError):
            self.sync.render_project("ropy", release)

    def test_refuses_downgrade_and_same_version_digest_mutation_for_formula_and_cask(self):
        with tempfile.TemporaryDirectory() as directory:
            root = Path(directory)
            self.sync.sync_projects(
                ["mdref", "ropy"],
                root=root,
                fetcher=lambda name: cli_release("mdref", "v0.6.2", stem_with_tag=False)
                if name == "mdref"
                else ropy_release("0.7.3"),
            )

            with self.assertRaisesRegex(ValueError, "downgrade"):
                self.sync.sync_projects(
                    ["mdref"],
                    root=root,
                    fetcher=lambda _: cli_release("mdref", "v0.6.1", stem_with_tag=False),
                )

            with self.assertRaisesRegex(ValueError, "downgrade"):
                self.sync.sync_projects(
                    ["ropy"],
                    root=root,
                    fetcher=lambda _: ropy_release("0.7.2"),
                )

            mutated_cli = cli_release("mdref", "v0.6.2", stem_with_tag=False)
            mutated_cli["assets"][0]["digest"] = "sha256:" + "9" * 64
            with self.assertRaisesRegex(ValueError, "Checksums changed"):
                self.sync.sync_projects(["mdref"], root=root, fetcher=lambda _: mutated_cli)

            with self.assertRaisesRegex(ValueError, "Checksums changed"):
                self.sync.sync_projects(
                    ["ropy"],
                    root=root,
                    fetcher=lambda _: ropy_release("0.7.3", arm="f", intel="b"),
                )

    def test_sync_all_or_nothing_on_failure(self):
        with tempfile.TemporaryDirectory() as directory:
            root = Path(directory)
            bad_ropy = ropy_release("0.7.3")
            bad_ropy["assets"].pop()

            with self.assertRaises(ValueError):
                self.sync.sync_projects(
                    ["mdref", "ropy"],
                    root=root,
                    fetcher=lambda name: cli_release("mdref", "v0.2.0", stem_with_tag=False)
                    if name == "mdref"
                    else bad_ropy,
                )

            self.assertFalse((root / "Formula/mdref.rb").exists())
            self.assertFalse((root / "Casks/ropy.rb").exists())


if __name__ == "__main__":
    unittest.main()
