cask "ropy@prerelease" do
  arch arm: "aarch64", intel: "x86_64"

  version "0.8.1"
  sha256 arm:   "1387631462ac81ea41c483778e52956d08798f05ae144b752632c400ba21afd8",
         intel: "59aeb6025da3229ef88f844efac7e4d0b495d3996b27d36e965feec83f46d72b"

  url "https://github.com/weihyo/ropy/releases/download/v#{version}/ropy-#{arch}-apple-darwin.dmg"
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
