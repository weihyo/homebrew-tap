class Situ < Formula
  desc "Reconcile user configuration across platforms"
  homepage "https://github.com/weihyo/situ"
  version "0.3.4"
  license any_of: ["MIT", "Apache-2.0"]

  on_macos do
    if Hardware::CPU.arm?
      url "https://github.com/weihyo/situ/releases/download/v0.3.4/situ-v0.3.4-aarch64-apple-darwin.tar.xz"
      sha256 "4a917983054b5cf2e8145811d01aaa176e894d8f8d30fd68b6dad527c4449298"
    else
      url "https://github.com/weihyo/situ/releases/download/v0.3.4/situ-v0.3.4-x86_64-apple-darwin.tar.xz"
      sha256 "51f2e54cb14ecd6787186db3534f205488cb7b26292fefaf62083bae2da3d69c"
    end
  end

  on_linux do
    if Hardware::CPU.arm?
      url "https://github.com/weihyo/situ/releases/download/v0.3.4/situ-v0.3.4-aarch64-unknown-linux-gnu.tar.xz"
      sha256 "03b7d70d52242e10a51d80937c47f04c2873586361d5f5f752aa7ba2b407b48c"
    else
      url "https://github.com/weihyo/situ/releases/download/v0.3.4/situ-v0.3.4-x86_64-unknown-linux-gnu.tar.xz"
      sha256 "e02c0828240f78b858fa1e5872ee6931e567700e9482de00ba9920a7e3f4426e"
    end
  end

  def install
    bin.install "situ"
  end

  test do
    assert_match version.to_s, shell_output("#{bin}/situ --version")
  end
end
