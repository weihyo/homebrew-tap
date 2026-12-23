class Situ < Formula
  desc "Reconcile user configuration across platforms"
  homepage "https://github.com/weihyo/situ"
  version "0.3.5"
  license any_of: ["MIT", "Apache-2.0"]

  on_macos do
    if Hardware::CPU.arm?
      url "https://github.com/weihyo/situ/releases/download/v0.3.5/situ-v0.3.5-aarch64-apple-darwin.tar.xz"
      sha256 "e85e45b66b331dc6b6c579cc56e7dba06119b9a25738d612c03c2fa95e37e3b3"
    else
      url "https://github.com/weihyo/situ/releases/download/v0.3.5/situ-v0.3.5-x86_64-apple-darwin.tar.xz"
      sha256 "931b3f623a78f0e350705c04db0db8e11b5a50ad2ac63297d8f7e49bad0d5cc6"
    end
  end

  on_linux do
    if Hardware::CPU.arm?
      url "https://github.com/weihyo/situ/releases/download/v0.3.5/situ-v0.3.5-aarch64-unknown-linux-gnu.tar.xz"
      sha256 "84edeca41979a531a7d43715001b5b56623795556d06559fe05e5812a86999b4"
    else
      url "https://github.com/weihyo/situ/releases/download/v0.3.5/situ-v0.3.5-x86_64-unknown-linux-gnu.tar.xz"
      sha256 "9d85fb529efafdc5bf62262a4022daaf62e57cfdc7893614ebbf5abe5e4f0e14"
    end
  end

  def install
    bin.install "situ"
  end

  test do
    assert_match version.to_s, shell_output("#{bin}/situ --version")
  end
end
