class Coord < Formula
  desc "Coordination ledger, Git worktree integrator, and TUI for coding agents"
  homepage "https://github.com/weihyo/coord"
  version "0.3.4"
  license any_of: ["MIT", "Apache-2.0"]

  on_macos do
    if Hardware::CPU.arm?
      url "https://github.com/weihyo/coord/releases/download/v0.3.4/coord-v0.3.4-aarch64-apple-darwin.tar.xz"
      sha256 "b0d789a44261f4b768fd1f965c21f2cf0d11df8c453c56c4d1d0446431ff3ee2"
    else
      url "https://github.com/weihyo/coord/releases/download/v0.3.4/coord-v0.3.4-x86_64-apple-darwin.tar.xz"
      sha256 "989c183693a3724be0305bb4ad32846aec1fef47e211b8732fb274bf9b988d35"
    end
  end

  on_linux do
    if Hardware::CPU.arm?
      url "https://github.com/weihyo/coord/releases/download/v0.3.4/coord-v0.3.4-aarch64-unknown-linux-gnu.tar.xz"
      sha256 "67d87372a14163f513a2a67dc9cd0da13ac12047c4893620a75f7a522609a57a"
    else
      url "https://github.com/weihyo/coord/releases/download/v0.3.4/coord-v0.3.4-x86_64-unknown-linux-gnu.tar.xz"
      sha256 "8302ca2d7bb38e97e929186724b8069b7ddbbd231ec1f62ce134fd76f63ba454"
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
