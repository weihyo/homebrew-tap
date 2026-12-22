cask "ropy@prerelease" do
  arch arm: "aarch64", intel: "x86_64"

  version "0.8.0"
  sha256 arm:   "ee59866684a251122f5be04518ca3404176c4c8bdefdb9dff3616ff47870756b",
         intel: "abc41101705ed504be58522edcf584dd564c50e7f0b701e5dad18ac3a172362b"

  url "https://github.com/weihyo/ropy/releases/download/#{version}/ropy-#{arch}-apple-darwin.dmg"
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
