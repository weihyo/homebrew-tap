cask "ropy@prerelease" do
  arch arm: "aarch64", intel: "x86_64"

  version "0.8.0-rc.2"
  sha256 arm:   "188c8dd45bd0f2361b8ed87238b7db900dd210113d6fbfd773e64da23cde5a1d",
         intel: "783ba95f9a1d8bbcae88bacf86509b3d65a0ad918f146877c76aa17be194e7a3"

  url "https://github.com/weihyo/ropy/releases/download/#{version}/ropy-#{arch}-apple-darwin.dmg"
  name "Ropy"
  desc "Clipboard manager built with Rust and GPUI"
  homepage "https://github.com/weihyo/ropy"

  livecheck do
    url "https://weihyo.github.io/ropy/updates/prerelease.json"
    strategy :json do |json|
      json["tag_name"]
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
