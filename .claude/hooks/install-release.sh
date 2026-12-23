#!/usr/bin/env bash
# .claude/hooks/install-release.sh: the local fallback for a `go install` tool,
# written by setup-harness. A cloud setup row runs it under --local on a host
# without Go, so the tool installs from its pinned GitHub release instead.
#
#   .claude/hooks/install-release.sh <tool> <version>
#   <version> is the pin as the row's `go install` takes it (`v1.7.12`).
#
# exit:   0 only after the asset's SHA-256 matched the release's checksums file
#         and the binary is in ~/.local/bin, where the go route's GOBIN and uv's
#         tools land · 1 otherwise, with nothing installed
# stderr: the failure
#
# It refuses in a cloud session: the cloud network blocks release assets, so a
# cloud row keeps its go route. Runs on Linux, macOS and Git Bash on Windows,
# amd64 or arm64; it needs curl, tar (unzip for a .zip asset) and sha256sum or
# shasum.
set -uo pipefail

# >>> setup-harness configuration
# One row per catalog entry carrying `Release:`, wired here or not, from that line:
#   <tool>|<owner/repo>|<asset>|<checksums>
# <tool> is the entry's `###` heading and the binary's name inside the asset:
#   actionlint|rhysd/actionlint|actionlint_{version}_{os}_{arch}.{archive}|actionlint_{version}_checksums.txt
# In <asset> and <checksums>: {tag} is <version> as given, {version} the same
# without its leading v, {os} linux, darwin or windows, {arch} amd64 or arm64,
# {x64} the same with amd64 spelled x64, {archive} tar.gz, or zip on Windows.
RELEASES='actionlint|rhysd/actionlint|actionlint_{version}_{os}_{arch}.{archive}|actionlint_{version}_checksums.txt
gitleaks|gitleaks/gitleaks|gitleaks_{version}_{os}_{x64}.{archive}|gitleaks_{version}_checksums.txt'
# <<< setup-harness configuration

die() { echo "install-release: $*" >&2; exit 1; }
[ $# -eq 2 ] || die "usage: install-release.sh <tool> <version>"
tool=$1 tag=$2 version=${2#v}
[ "${CLAUDE_CODE_REMOTE:-}" = true ] && die "$tool: release downloads are blocked in a cloud session; install Go"

row=$(printf '%s\n' "$RELEASES" | awk -F'|' -v t="$tool" '$1 == t { print; exit }')
[ -n "$row" ] || die "$tool: no release row in .claude/hooks/install-release.sh"
IFS='|' read -r _ repo asset sums <<<"$row"

exe=
case $(uname -s) in
  Linux) os=linux archive=tar.gz ;;
  Darwin) os=darwin archive=tar.gz ;;
  MINGW* | MSYS* | CYGWIN*) os=windows archive=zip exe=.exe ;;
  *) die "$tool: unsupported OS $(uname -s)" ;;
esac
case $(uname -m) in
  x86_64 | amd64) arch=amd64 x64=x64 ;;
  aarch64 | arm64) arch=arm64 x64=arm64 ;;
  *) die "$tool: unsupported architecture $(uname -m)" ;;
esac
fill() { # <template>: its placeholders filled for this host and pin
  local s=$1
  s=${s//\{tag\}/$tag}; s=${s//\{version\}/$version}; s=${s//\{os\}/$os}
  s=${s//\{arch\}/$arch}; s=${s//\{x64\}/$x64}; s=${s//\{archive\}/$archive}
  printf '%s' "$s"
}
asset=$(fill "$asset") sums=$(fill "$sums")

tmp=$(mktemp -d) || die "$tool: no temporary directory"
trap 'rm -rf "$tmp"' EXIT
base=https://github.com/$repo/releases/download/$tag
curl -fsSL --max-time 300 -o "$tmp/$asset" "$base/$asset" || die "$tool: $base/$asset: download failed"
curl -fsSL --max-time 300 -o "$tmp/sums" "$base/$sums" || die "$tool: $base/$sums: download failed"

want=$(awk -v a="$asset" '$2 == a || $2 == "*" a { print $1; exit }' "$tmp/sums")
[ -n "$want" ] || die "$asset: not in $sums"
if command -v sha256sum >/dev/null; then got=$(sha256sum "$tmp/$asset"); else got=$(shasum -a 256 "$tmp/$asset"); fi
[ "${got%% *}" = "$want" ] || die "$asset: checksum mismatch"

mkdir "$tmp/x"
case $asset in
  *.tar.gz) tar -xzf "$tmp/$asset" -C "$tmp/x" "$tool$exe" ;;
  *.zip) unzip -q "$tmp/$asset" "$tool$exe" -d "$tmp/x" ;;
  *) cp "$tmp/$asset" "$tmp/x/$tool$exe" ;;
esac || die "$asset: no $tool$exe inside"
chmod +x "$tmp/x/$tool$exe" || die "$tool: cannot make it executable"
mkdir -p "$HOME/.local/bin" || die "$tool: cannot create $HOME/.local/bin"
mv "$tmp/x/$tool$exe" "$HOME/.local/bin/$tool$exe" || die "$tool: cannot write $HOME/.local/bin"
