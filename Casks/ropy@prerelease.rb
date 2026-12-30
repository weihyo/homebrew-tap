cask "ropy@prerelease" do
  version "0.9.0-alpha.1"
  sha256 "9cc20edb19bfd11a2de2e624af9a53894be9b6ec2bf97f21eb76bda2887e93e2"

  url "https://github.com/weihyo/ropy/releases/download/v#{version}/ropy-aarch64-apple-darwin.dmg"
  name "Ropy"
  desc "Clipboard manager built with Rust and GPUI"
  homepage "https://github.com/weihyo/ropy"

  livecheck do
    url "https://weihyo.github.io/ropy/updates/prerelease.json"
    strategy :json do |json|
      json["tag_name"]&.delete_prefix("v")
    end
  end

  conflicts_with cask: "ropy"
  depends_on arch: :arm64
  depends_on :macos

  app "Ropy.app"

  # Unsigned releases: clear only this installed bundle's download quarantine.
  # A missing attribute is harmless; other failures remain visible on stderr.
  postflight_steps do
    run "/usr/bin/xattr",
        args:         ["-r", "-d", "com.apple.quarantine", "{{appdir}}/Ropy.app"],
        must_succeed: true
  end

  uninstall quit: "com.ropy.app"
end
