cask "ropy@prerelease" do
  arch arm: "aarch64", intel: "x86_64"

  version "0.8.0-rc.1"
  sha256 arm:   "86ab7f8fc0d84cff11bf5e87e2d0c80274ee0180ccdd8dbfc8561d81a11a41cb",
         intel: "49bce5d162e549748cf18196c96a7cfc07f3fde0354caf6fd7837a7d9e2a1d2c"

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
    # This build only recognizes Caskroom/ropy.
    touch "Ropy.app/Contents/.ropy-managed", base: :appdir
    run "/usr/bin/xattr",
        args:         ["-r", "-d", "com.apple.quarantine", "{{appdir}}/Ropy.app"],
        must_succeed: true
  end

  uninstall quit: "com.ropy.app"
end
