cask "ropy" do
  arch arm: "aarch64", intel: "x86_64"

  version "0.7.5"
  sha256 arm:   "f24bb8a0caf6862b9f97ef5affc0722e65717f998353843f013c831227dcc005",
         intel: "0a4e18f2ab940f456f038e661d85a08be3c6777fa89f36518c1ba1b62f3c4914"

  url "https://github.com/weihyo/ropy/releases/download/#{version}/ropy-#{arch}-apple-darwin.dmg"
  name "Ropy"
  desc "Clipboard manager built with Rust and GPUI"
  homepage "https://github.com/weihyo/ropy"

  livecheck do
    url "https://weihyo.github.io/ropy/updates/latest.json"
    strategy :json do |json|
      json["tag_name"]
    end
  end

  conflicts_with cask: "ropy@prerelease"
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
