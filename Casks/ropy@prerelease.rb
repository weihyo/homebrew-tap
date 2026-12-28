cask "ropy@prerelease" do
  arch arm: "aarch64", intel: "x86_64"

  version "0.9.0-alpha"
  sha256 arm:   "f217fa5807ab43002c996d73edec5c56f56f731d7484c1144482b21b8657c437",
         intel: "4794f5d0b5ad12a21454abe542f4280b4d754db44e3dc7ce7f3b199d6e1b8435"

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
