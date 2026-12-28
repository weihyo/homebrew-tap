"""Render the tap's formulae and casks from published GitHub releases."""
import argparse
from dataclasses import dataclass
import json
from pathlib import Path
import re
import subprocess
from typing import Callable
from urllib.request import urlopen

ROOT = Path(__file__).resolve().parents[1]
NUMBER_RE = r"(?:0|[1-9][0-9]*)"
STABLE_RE = rf"{NUMBER_RE}\.{NUMBER_RE}\.{NUMBER_RE}"
CHANNEL_RE = rf"{STABLE_RE}(?:-(?:alpha|beta|rc)(?:\.{NUMBER_RE})?)?"
SHA256_DIGEST_RE = re.compile(r"sha256:([0-9a-f]{64})")
VERSION_LINE_RE = re.compile(rf'^\s*version "({CHANNEL_RE})"$', re.M)
SHA256_VALUE_RE = re.compile(r'"([0-9a-f]{64})"')


@dataclass(frozen=True)
class FormulaSpec:
    name: str
    desc: str
    license_expr: str
    asset_stem_with_tag: bool
    install_extras: tuple[str, ...] = ()

    @property
    def target_relpath(self) -> str:
        return f"Formula/{self.name}.rb"


FORMULAE: dict[str, FormulaSpec] = {
    "mdref": FormulaSpec(
        name="mdref",
        desc="Find and update Markdown file references",
        license_expr='"MIT"',
        asset_stem_with_tag=False,
    ),
}

ROPY_CHANNELS = {"ropy": "latest", "ropy@prerelease": "prerelease"}
ROPY_UPDATES = "https://weihyo.github.io/ropy/updates"
ALL_PROJECTS = (*FORMULAE, *ROPY_CHANNELS)


@dataclass(frozen=True)
class SyncResult:
    project: str
    target_relpath: str
    version: str
    tag: str
    commit_message: str
    content: str


def version_from_tag(name: str, tag: str) -> str:
    pattern = CHANNEL_RE if name == "ropy@prerelease" else STABLE_RE
    # Only mdref and Ropy have historical releases without a v prefix.
    prefix = "v?" if name == "mdref" or name in ROPY_CHANNELS else "v"
    match = re.fullmatch(f"{prefix}({pattern})", tag)
    if not match:
        raise ValueError(f"Unsupported release tag for {name}: {tag!r}")
    return match[1]


def fetch_release(name: str, *, ropy_tag: str | None = None) -> dict:
    if name in ROPY_CHANNELS:
        if ropy_tag is None:
            with urlopen(f"{ROPY_UPDATES}/{ROPY_CHANNELS[name]}.json", timeout=30) as response:
                ropy_tag = json.load(response)["tag_name"]
        version_from_tag(name, ropy_tag)
        endpoint = f"repos/weihyo/ropy/releases/tags/{ropy_tag}"
    else:
        endpoint = f"repos/weihyo/{name}/releases/latest"

    release = json.loads(subprocess.check_output(["gh", "api", endpoint], text=True))
    if ropy_tag is not None and release.get("tag_name") != ropy_tag:
        raise ValueError(f"Expected {name} release {ropy_tag}, got {release.get('tag_name')!r}")
    return release


def version_key(value: str) -> tuple[int, int, int, bool, str, int]:
    """Order alpha < beta < rc < stable, comparing optional counters numerically."""
    base, _, suffix = value.partition("-")
    major, minor, patch = map(int, base.split("."))
    stage, _, counter = suffix.partition(".")
    return major, minor, patch, not suffix, stage, int(counter or "-1")


def parse_release(name: str, release: dict) -> tuple[str, str, dict[str, str | None]]:
    tag = release.get("tag_name") or ""
    version = version_from_tag(name, tag)
    if release.get("draft") or (release.get("prerelease") and name != "ropy@prerelease"):
        raise ValueError(f"Not a published release for {name}: {tag}")
    assets: dict[str, str | None] = {}
    for asset in release.get("assets", []):
        asset_name = asset["name"]
        if asset_name in assets:
            raise ValueError(f"Duplicate release asset for {name}: {asset_name}")
        assets[asset_name] = asset.get("digest")
    return version, tag, assets


def require_sha256(assets: dict[str, str | None], filename: str) -> str:
    if filename not in assets:
        raise ValueError(f"Missing release asset: {filename}")
    digest = assets[filename] or ""
    match = SHA256_DIGEST_RE.fullmatch(digest)
    if not match:
        raise ValueError(f"Missing or invalid SHA-256 digest: {filename}")
    return match[1]


def render_formula(spec: FormulaSpec, release: dict) -> SyncResult:
    version, tag, assets = parse_release(spec.name, release)
    stem = f"{spec.name}-{tag}" if spec.asset_stem_with_tag else spec.name
    base_url = f"https://github.com/weihyo/{spec.name}/releases/download/{tag}"

    def render_dual_arch(os_name: str, triple: str) -> str:
        arm_file = f"{stem}-aarch64-{triple}.tar.xz"
        intel_file = f"{stem}-x86_64-{triple}.tar.xz"
        arm_sha = require_sha256(assets, arm_file)
        intel_sha = require_sha256(assets, intel_file)
        return "\n".join([
            f"  on_{os_name} do",
            "    if Hardware::CPU.arm?",
            f'      url "{base_url}/{arm_file}"',
            f'      sha256 "{arm_sha}"',
            "    else",
            f'      url "{base_url}/{intel_file}"',
            f'      sha256 "{intel_sha}"',
            "    end",
            "  end",
        ])

    macos_arm_file = f"{stem}-aarch64-apple-darwin.tar.xz"
    macos_intel_file = f"{stem}-x86_64-apple-darwin.tar.xz"
    if macos_intel_file in assets:
        macos_block = render_dual_arch("macos", "apple-darwin")
    else:
        macos_arm_sha = require_sha256(assets, macos_arm_file)
        macos_block = "\n".join([
            "  on_macos do",
            "    depends_on arch: :arm64",
            "",
            "    on_arm do",
            f'      url "{base_url}/{macos_arm_file}"',
            f'      sha256 "{macos_arm_sha}"',
            "    end",
            "  end",
        ])

    linux_block = render_dual_arch("linux", "unknown-linux-gnu")
    blocks = f"{macos_block}\n\n{linux_block}"
    install_lines = [f'    bin.install "{spec.name}"', *(f"    {line}" for line in spec.install_extras)]
    install_block = "\n".join(install_lines)
    content = f'''class {spec.name.capitalize()} < Formula
  desc "{spec.desc}"
  homepage "https://github.com/weihyo/{spec.name}"
  version "{version}"
  license {spec.license_expr}

{blocks}

  def install
{install_block}
  end

  test do
    assert_match version.to_s, shell_output("#{{bin}}/{spec.name} --version")
  end
end
'''
    return SyncResult(
        project=spec.name,
        target_relpath=spec.target_relpath,
        version=version,
        tag=tag,
        commit_message=f"Update {spec.name} formula to {tag}",
        content=content,
    )


def render_ropy_cask(name: str, release: dict) -> SyncResult:
    version, tag, assets = parse_release(name, release)
    tag_prefix = tag.removesuffix(version)
    conflict = "ropy" if name == "ropy@prerelease" else "ropy@prerelease"
    marker = ""
    if name == "ropy@prerelease" and version == "0.8.0-rc.1":
        marker = '''    # This build only recognizes Caskroom/ropy.
    touch "Ropy.app/Contents/.ropy-managed", base: :appdir
'''
    arm_sha = require_sha256(assets, "ropy-aarch64-apple-darwin.dmg")
    intel_asset = "ropy-x86_64-apple-darwin.dmg"
    if intel_asset in assets:
        intel_sha = require_sha256(assets, intel_asset)
        header = f'''  arch arm: "aarch64", intel: "x86_64"

  version "{version}"
  sha256 arm:   "{arm_sha}",
         intel: "{intel_sha}"

  url "https://github.com/weihyo/ropy/releases/download/{tag_prefix}#{{version}}/ropy-#{{arch}}-apple-darwin.dmg"'''
        depends_on = "  depends_on :macos"
    else:
        header = f'''  version "{version}"
  sha256 "{arm_sha}"

  url "https://github.com/weihyo/ropy/releases/download/{tag_prefix}#{{version}}/ropy-aarch64-apple-darwin.dmg"'''
        depends_on = "  depends_on arch: :arm64\n  depends_on :macos"

    content = f'''cask "{name}" do
{header}
  name "Ropy"
  desc "Clipboard manager built with Rust and GPUI"
  homepage "https://github.com/weihyo/ropy"

  livecheck do
    url "{ROPY_UPDATES}/{ROPY_CHANNELS[name]}.json"
    strategy :json do |json|
      json["tag_name"]&.delete_prefix("v")
    end
  end

  conflicts_with cask: "{conflict}"
{depends_on}

  app "Ropy.app"

  # Unsigned releases: clear only this installed bundle's download quarantine.
  # A missing attribute is harmless; other failures remain visible on stderr.
  postflight_steps do
{marker}    run "/usr/bin/xattr",
        args:         ["-r", "-d", "com.apple.quarantine", "{{{{appdir}}}}/Ropy.app"],
        must_succeed: true
  end

  uninstall quit: "com.ropy.app"
end
'''
    return SyncResult(
        project=name,
        target_relpath=f"Casks/{name}.rb",
        version=version,
        tag=tag,
        commit_message=f"Update {name} cask to {tag}",
        content=content,
    )


def render_project(name: str, release: dict) -> SyncResult:
    if name in FORMULAE:
        return render_formula(FORMULAE[name], release)
    if name in ROPY_CHANNELS:
        return render_ropy_cask(name, release)
    raise ValueError(f"Unknown project: {name}")


def validate_transition(name: str, previous: str, version: str, rendered: str) -> None:
    match = VERSION_LINE_RE.search(previous)
    if not match:
        raise ValueError(f"Cannot determine existing version for {name}")
    old = match[1]
    if version_key(old) > version_key(version):
        raise ValueError(f"Refusing to downgrade {name} {old} to {version}")
    old_hashes = SHA256_VALUE_RE.findall(previous)
    new_hashes = SHA256_VALUE_RE.findall(rendered)
    if not new_hashes:
        raise ValueError(f"Rendered {name} contains no SHA-256 digests")
    if old == version and old_hashes != new_hashes:
        raise ValueError(f"Checksums changed for {name} {version}; inspect the release")


def sync_projects(
    projects: list[str],
    root: Path = ROOT,
    fetcher: Callable[[str], dict] = fetch_release,
) -> list[SyncResult]:
    results: list[SyncResult] = []
    for name in projects:
        result = render_project(name, fetcher(name))
        path = root / result.target_relpath
        if path.exists():
            validate_transition(name, path.read_text(encoding="utf-8"), result.version, result.content)
        results.append(result)
    for result in results:
        path = root / result.target_relpath
        path.parent.mkdir(parents=True, exist_ok=True)
        path.write_text(result.content, encoding="utf-8")
    return results


def main() -> None:
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--project", choices=ALL_PROJECTS)
    parser.add_argument("--ropy-tag", help="Use a freshly resolved Ropy channel tag instead of GitHub Pages")
    parser.add_argument("--github-output", type=Path)
    args = parser.parse_args()
    if args.github_output and not args.project:
        parser.error("--github-output requires --project")
    if args.ropy_tag is not None and args.project not in ROPY_CHANNELS:
        parser.error("--ropy-tag requires a Ropy Cask project")
    targets = [args.project] if args.project else list(ALL_PROJECTS)
    results = sync_projects(targets, fetcher=lambda name: fetch_release(name, ropy_tag=args.ropy_tag))
    if args.github_output:
        result = results[0]
        with args.github_output.open("a", encoding="utf-8") as stream:
            stream.write(f"target={result.target_relpath}\n")
            stream.write(f"version={result.version}\n")
            stream.write(f"tag={result.tag}\n")
            stream.write(f"commit_message={result.commit_message}\n")


if __name__ == "__main__":
    main()
