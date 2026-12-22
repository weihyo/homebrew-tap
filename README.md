# weihyo Homebrew tap

## CLI tools

Install a CLI by its full formula name:

```sh
brew install weihyo/tap/coord
brew install weihyo/tap/situ
brew install weihyo/tap/mdref
```

These formulae install upstream binaries on Apple Silicon and Intel Macs, and on ARM64 and x86-64 Linux. Each archive must have a published GitHub SHA-256 digest.

## Ropy

Choose one channel for Apple Silicon or Intel Macs. Homebrew manages upgrades for both.

| Channel | Install | Upgrade |
| --- | --- | --- |
| Stable | `brew install --cask weihyo/tap/ropy` | `brew upgrade --cask ropy` |
| Prereleases and newer stable releases | `brew install --cask weihyo/tap/ropy@prerelease` | `brew upgrade --cask ropy@prerelease` |

Both Casks install `Ropy.app`. To switch channels, quit Ropy, uninstall the current Cask and install the other one. For example, to start receiving prereleases:

```sh
brew uninstall --cask ropy && brew install --cask weihyo/tap/ropy@prerelease
```

Uninstalling keeps your clipboard history and preferences.

Current releases are unsigned. At the user's request, this self-hosted Cask automatically removes only `com.apple.quarantine` from the installed `Ropy.app`, including with a custom `--appdir`. Other extended attributes are preserved; no `sudo` is used. An absent attribute is harmless; other command errors stop installation and print the error. This does not sign or notarize the application. If macOS still blocks launch, review the source and allow Ropy in System Settings → Privacy & Security.

## Moving from the old tap

If `brew tap` lists `studentweis/tap`, run `brew list --full-name` to see which packages you installed from it. Add the new tap first, then move only those packages. For example, to move `coord`:

```sh
brew tap weihyo/tap
brew uninstall studentweis/tap/coord && brew install weihyo/tap/coord
```

Use the same commands with `situ` or `mdref` in place of `coord`. For Ropy, quit the app and run `brew uninstall --cask studentweis/tap/ropy && brew install --cask weihyo/tap/ropy`. Do not use `--zap`; it can remove app data.

Once `brew list --full-name` shows no packages from the old tap, run `brew untap studentweis/tap`. If Homebrew reports a dependency or refuses to remove the tap, resolve that first rather than forcing removal.

## Synchronization

After a successful release, upstream repositories call `weihyo/homebrew-tap/.github/workflows/homebrew-publish.yml@v1` with the registered `project` and only the tap-scoped `HOMEBREW_TAP_DEPLOY_KEY`. Ropy passes the tag selected by its [channel generator](https://github.com/weihyo/ropy/blob/main/docs/releasing.md#static-update-channel-manifests) as `ropy-tag`. The **Sync tap** workflow checks all projects every six hours. Run it manually for a single project to retry a failed sync.

Without an explicit tag, `scripts/sync.py` reads Ropy's published `latest.json` or `prerelease.json` manifest. Only `ropy@prerelease` accepts alpha, beta and RC builds. Formulae use the latest stable GitHub release. For mdref and Ropy, both historical bare tags and new `v` tags are valid. Download URLs use the exact tag; Homebrew versions omit the prefix. All projects require GitHub SHA-256 digests and reject downgrades and same-version checksum changes.

The `0.8.0-rc.1` build recognizes only the stable Caskroom directory. Its prerelease Cask writes `Ropy.app/Contents/.ropy-managed` so the app cannot replace itself. Newer builds recognize both Caskroom links without that marker.

## Maintenance

[Homebrew Publish](.github/workflows/homebrew-publish.yml) takes `scripts/sync.py` from its pinned checkout and refreshes only the tap state on each push attempt. When changing the renderer, merge it first, then update the workflow's checkout SHA. Scheduled sync uses the script on `main`.

Version the publisher independently of formula and cask updates. Before releasing it, check the registered callers, inputs, deploy key scope, renderer and retry behavior. Run the checks below and confirm CI passed on the release commit. Publish an immutable `vX.Y.Z` tag, then point `vX` at that same commit. Use a patch for compatible fixes, a minor for compatible additions and a new major for breaking changes. Never move an existing major to an incompatible release.

Only trusted maintainers may move a major tag: the selected workflow receives a write-enabled deploy key. Verify the tag resolves to the reviewed commit before switching callers. Keep third-party actions pinned to full commit SHAs.

Install hk, arbitre 3.1.0 and ShellCheck for workflow checks. Run `hk install` to check workflow edits before commit. CI runs the same offline lint through the shared Actions workflow.

```sh
hk check --all --check
python3 -m unittest discover -s scripts/tests
for file in Formula/*.rb Casks/*.rb; do ruby -c "$file"; done
brew style Formula/*.rb Casks/*.rb
```

Before changing packaging, test installation, managed update behavior, and uninstallation in an isolated environment without overwriting an existing app.
