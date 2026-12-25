class Situ < Formula
  desc "Reconcile user configuration across platforms"
  homepage "https://github.com/weihyo/situ"
  version "0.4.0"
  license any_of: ["MIT", "Apache-2.0"]

  on_macos do
    if Hardware::CPU.arm?
      url "https://github.com/weihyo/situ/releases/download/v0.4.0/situ-v0.4.0-aarch64-apple-darwin.tar.xz"
      sha256 "e5fa3eea72226da69ea739c972fa71d268f789b50be3c8efb3a6074e4a83053c"
    else
      url "https://github.com/weihyo/situ/releases/download/v0.4.0/situ-v0.4.0-x86_64-apple-darwin.tar.xz"
      sha256 "84053a241066e69f1a229c055659324b75cf1f9037222821af0cabfc14515273"
    end
  end

  on_linux do
    if Hardware::CPU.arm?
      url "https://github.com/weihyo/situ/releases/download/v0.4.0/situ-v0.4.0-aarch64-unknown-linux-gnu.tar.xz"
      sha256 "c9d35adc30d764f0d713673cb0b8b94f0fbafbefaa2eff333f2f67235bae6e79"
    else
      url "https://github.com/weihyo/situ/releases/download/v0.4.0/situ-v0.4.0-x86_64-unknown-linux-gnu.tar.xz"
      sha256 "9c88b46477ff8041d6db8ef494a92aa2149864fa63842886fca9165f94119e59"
    end
  end

  def install
    bin.install "situ"
  end

  test do
    assert_match version.to_s, shell_output("#{bin}/situ --version")
  end
end
