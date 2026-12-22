# Secrets scanners

## Signals
Kind: repo
Names: .gitleaks.toml .gitleaksignore .gitguardian.yaml .gitguardian.yml .secrets.baseline
Binaries: gitleaks ggshield detect-secrets trufflehog

## secrets

### gitleaks
Publisher: zricethezav
Tier: 2: https://github.com/gitleaks/gitleaks
Evidence: `.gitleaks.toml`, `.gitleaksignore`, `gitleaks` on `PATH`
Rung: commit
Run: `gitleaks git --pre-commit --staged --redact`
Hook: local
Pin: package go github.com/zricethezav/gitleaks/v8
Route: `GOBIN="$HOME/.local/bin" go install github.com/zricethezav/gitleaks/v8@{version}`; Blocked: release binaries
Release: gitleaks/gitleaks `gitleaks_{version}_{os}_{x64}.{archive}` `gitleaks_{version}_checksums.txt`
Done test: `v={version}; [[ " $(gitleaks version 2>&1) " == *[!0-9.]${v#v}[!0-9.-]* ]] && exit 0; [[ "$(go version -m "$(command -v gitleaks)" 2>&1) " == *gitleaks/v8[[:space:]]{version}[[:space:]]* ]]`
Constraints: the cloud route needs a Go toolchain; with none, the cloud setup installs one as a runtime row before this one. `gitleaks protect --staged` is the deprecated spelling of the same scan. The vendor's `.pre-commit-hooks.yaml` runs the same command as `gitleaks-system`.
Traps: apt's `gitleaks` lags many releases behind (8.16.0 on Ubuntu against 8.30.1 upstream, measured 2026-12-06) and cannot take the pin. A `go install` build prints a placeholder for `gitleaks version`, since the release build sets the version by linker flag, so the done test also reads the module version Go recorded in the binary (`go version -m`), which a release build lacks. The cloud image's Go 1.24.7 is older than gitleaks 8.30.1 asks for, and `go install` fetches the newer toolchain from the Go proxy by itself (measured in a cloud session, 2026-12-06).

### ggshield
Publisher: GitGuardian
Tier: 2: https://github.com/GitGuardian/ggshield
Evidence: `.gitguardian.yaml`, `.gitguardian.yml`, `ggshield` on `PATH`
Rung: commit
Run: `ggshield secret scan pre-commit`
Hook: local
Pin: package pypi ggshield
Route: `uv tool install ggshield=={version}`; Blocked: None.
Done test: `[[ " $(ggshield --version 2>&1) " == *[!0-9.]{version}[!0-9.-]* ]]`
Constraints: needs `GITGUARDIAN_API_KEY` in the environment: every scan calls GitGuardian's API, so the commit fails without the key and the cloud environment carries it as a plain variable.
Unproven: command from the vendor's `.pre-commit-hooks.yaml` (`ggshield` id), not run end to end
Traps: None.

### detect-secrets
Publisher: Yelp
Tier: 2: https://github.com/Yelp/detect-secrets
Evidence: `.secrets.baseline`, `detect-secrets` on `PATH`
Rung: commit
Run: `detect-secrets-hook --baseline .secrets.baseline {files}`
Hook: local
Pin: package pypi detect-secrets
Route: `uv tool install detect-secrets=={version}`; Blocked: None.
Done test: `[[ " $(detect-secrets --version 2>&1) " == *[!0-9.]{version}[!0-9.-]* ]]`
Constraints: takes file names, so its hook keeps `pass_filenames` and is the one scanner whose hook is not `pass_filenames: false`; the runner hands it the staged files. Reads the repo's `.secrets.baseline`, which `detect-secrets scan > .secrets.baseline` writes.
Unproven: command from the vendor's `.pre-commit-hooks.yaml` (`detect-secrets` id), not run end to end
Traps: None.

### trufflehog
Publisher: trufflesecurity
Tier: 2: https://github.com/trufflesecurity/trufflehog
Evidence: `trufflehog` on `PATH`
Rung: commit
Run: `trufflehog git file://. --since-commit HEAD --results=verified --fail --trust-local-git-config`
Hook: local
Pin: package go github.com/trufflesecurity/trufflehog/v3
Route: `GOBIN="$HOME/.local/bin" go install github.com/trufflesecurity/trufflehog/v3@{version}`; Blocked: `install.sh`, release binaries
Done test: `[[ "$(go version -m "$(command -v trufflehog)" 2>&1) " == *trufflehog/v3[[:space:]]{version}[[:space:]]* ]]`
Constraints: needs a Go toolchain. `--results=verified` reports only secrets it confirmed live with their provider, which needs the network at commit time.
Unproven: command from the vendor's `.pre-commit-hooks.yaml` (`trufflehog` id), not run end to end
Traps: None.

