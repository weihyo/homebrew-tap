class Situ < Formula
  desc "Reconcile user configuration across platforms"
  homepage "https://github.com/weihyo/situ"
  version "0.3.3"
  license any_of: ["MIT", "Apache-2.0"]

  on_macos do
    if Hardware::CPU.arm?
      url "https://github.com/weihyo/situ/releases/download/v0.3.3/situ-v0.3.3-aarch64-apple-darwin.tar.xz"
      sha256 "90eaf02f3af67f51675f4f86385fad44f390648f9d37e84e6cf979af0febb377"
    else
      url "https://github.com/weihyo/situ/releases/download/v0.3.3/situ-v0.3.3-x86_64-apple-darwin.tar.xz"
      sha256 "c112fc6f2fddbd9c6e920876c9d0908acc15e8d0504d86327f67468dbc2f6cf7"
    end
  end

  on_linux do
    if Hardware::CPU.arm?
      url "https://github.com/weihyo/situ/releases/download/v0.3.3/situ-v0.3.3-aarch64-unknown-linux-gnu.tar.xz"
      sha256 "08380070816ce916e0ea122e2755d4cff438e5a2fbfbfdffde51f03455c9a3dd"
    else
      url "https://github.com/weihyo/situ/releases/download/v0.3.3/situ-v0.3.3-x86_64-unknown-linux-gnu.tar.xz"
      sha256 "4c4dfbaa33767351462985407c16173852fc4e733c5ad6eb5dafb43e94343d80"
    end
  end

  def install
    bin.install "situ"
  end

  test do
    assert_match version.to_s, shell_output("#{bin}/situ --version")
  end
end
