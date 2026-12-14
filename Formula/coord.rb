class Coord < Formula
  desc "Coordination ledger, Git worktree integrator, and TUI for coding agents"
  homepage "https://github.com/weihyo/coord"
  version "0.3.3"
  license any_of: ["MIT", "Apache-2.0"]

  on_macos do
    if Hardware::CPU.arm?
      url "https://github.com/weihyo/coord/releases/download/v0.3.3/coord-v0.3.3-aarch64-apple-darwin.tar.xz"
      sha256 "3a90e3c7a0e9ebaa2ca21f4df11b87dc316b8418f9ea0ffa6fd342551fad6f82"
    else
      url "https://github.com/weihyo/coord/releases/download/v0.3.3/coord-v0.3.3-x86_64-apple-darwin.tar.xz"
      sha256 "172365b19fce4f06a598c6dd151e2a423dc74987997846cfa320bb6783614b81"
    end
  end

  on_linux do
    if Hardware::CPU.arm?
      url "https://github.com/weihyo/coord/releases/download/v0.3.3/coord-v0.3.3-aarch64-unknown-linux-gnu.tar.xz"
      sha256 "c5ed45fb1c6b203ffa3ac4a545a841ff7c9a30e8f5a7362acecc9d3f640711a6"
    else
      url "https://github.com/weihyo/coord/releases/download/v0.3.3/coord-v0.3.3-x86_64-unknown-linux-gnu.tar.xz"
      sha256 "1272a5f78b7246ce22a0ae3783ca4eb84111a36c1b2ff8ce7563bea4fa61c35e"
    end
  end

  def install
    bin.install "coord"
    bash_completion.install "completions/coord.bash" => "coord" if File.exist?("completions/coord.bash")
    zsh_completion.install "completions/_coord" if File.exist?("completions/_coord")
    fish_completion.install "completions/coord.fish" if File.exist?("completions/coord.fish")
    pkgshare.install "skills/coord"
  end

  test do
    assert_match version.to_s, shell_output("#{bin}/coord --version")
  end
end
