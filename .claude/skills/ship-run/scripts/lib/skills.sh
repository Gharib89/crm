#!/usr/bin/env bash
# Ship library: a skill's frontmatter and the check that the skills ship composes
# are installed at their pins. Sourced by ../_lib.sh, never run.

# ship_frontmatter <file> <key>: one `  <key>: <value>` line from a skill's
# YAML frontmatter, value only, one pair of surrounding double quotes removed
# (`profile-schema` is a quoted string, older copies carry it bare). Stops at the
# closing `---`, so a body line that looks like the key is body text.
ship_frontmatter() {
  awk -v k="  $2:" 'NR>1 && /^---$/{exit} index($0, k) == 1 {sub(/^[^:]*: */, ""); gsub(/^"|"$/, ""); print; exit}' "$1"
}

# ship_missing_skill_reasons <root> <composes> [<runtime>]: the skills ship loads through
# the runtime's skill load, checked against a checkout before the claim. <composes> is
# ship's `metadata.composes` line: space-separated `<source-repo>#<sha>:<skill>`
# entries, the single place the list lives, each pinned at the upstream commit
# the source repo tested. Prints one reason per entry whose pin is not a 40-hex
# sha, one per skill whose `<root>/<skill folder>/<skill>/SKILL.md` is absent,
# the skill folder being <runtime>'s (default: this run's, ship_skill_dir), and
# one per present skill `<root>/skills-lock.json` records at another `ref` or
# none, each of the last two carrying the pinned line that installs it: the
# link step (ship_skills_link_step) chained before the install for both agents,
# the same under either runtime, so the repair never writes a second, untracked
# copy of a skill. The source and skill are shell-escaped (`%q`) since the line
# is run through a shell, by hand or by the live-run driver. Prints
# nothing when every one is well pinned, there and at its pin. An absent
# lock records no ref, so every copy reads as off its pin; a lock that is not one
# JSON object prints one `skills lock unreadable` reason and nothing else.
#
# Only the consumer repo's own skill folder counts: a global copy under the
# home directory is a personal skill rather than this repo's derived copy, per
# setup-skills. Returns 1, printing nothing, when the runtime cannot be told
# (ship_runtime) or <runtime> has no column in the runtime map.
ship_missing_skill_reasons() {
  local root=$1 entry source skill ref lock='{}' pin='^[^/#:]+/[^/#:]+#[0-9a-f]{40}$' dir
  local link; link=$(ship_skills_link_step)
  local -a entries
  dir=$(ship_skill_dir "${3:-}") || return 1
  # Every install line below rewrites the lock, and the CLI reads one it cannot
  # parse as empty, erasing every other entry: such a lock gets no install line.
  if [ -e "$root/skills-lock.json" ]; then
    lock=$(jq -cs 'if length == 1 and (.[0] | type) == "object" then .[0] else error end' \
      "$root/skills-lock.json" 2>/dev/null) || {
      echo 'skills lock unreadable: skills-lock.json; repair it, then re-run preflight'
      return 0
    }
  fi
  # read -ra, not an unquoted expansion: the split on spaces is intentional and
  # explicit, and a glob character in an entry stays a literal character.
  read -ra entries <<<"$2"
  for entry in ${entries[@]+"${entries[@]}"}; do
    source=${entry%%:*}; skill=${entry##*:}
    if ! [[ $source =~ $pin ]]; then
      printf 'composes pin invalid: %s; want <owner>/<repo>#<40-hex sha>:<skill>\n' "$entry"
      continue
    fi
    if ! [ -f "$root/$dir/$skill/SKILL.md" ]; then
      printf 'skill missing: %s; run %s && npx skills@1.8.1 add %q --skill %q --agent claude-code codex -y\n' \
        "$skill" "$link" "$source" "$skill"
      continue
    fi
    ref=$(jq -r --arg k "$skill" '(.skills[$k]?.ref? | select(type == "string" and . != "")) // "none"' <<<"$lock")
    ref=${ref%$'\r'} # jq on Windows ends its lines in CRLF
    [ "$ref" = "${source#*#}" ] && continue
    printf 'skill off pin: %s at %s, pinned %s; run %s && npx skills@1.8.1 add %q --skill %q --agent claude-code codex -y\n' \
      "$skill" "$ref" "${source#*#}" "$link" "$source" "$skill"
  done
}

# ship_shadowed_skills <root> <composes> <home>: a warning, never a refusal. Claude
# Code loads a personal skill, under <home>'s skill folder, over the project's
# copy of the same name, so a run on a machine holding a personal copy of a skill
# ship composes, or of ship itself, executes that copy, not the one the lock
# describes. Prints one line per such skill whose personal directory differs
# from the project one, or cannot be compared with it; nothing for a skill with
# no personal copy or an identical one, since the run then executes what the
# lock describes and there is nothing to act on. Only the skill name and the
# `~/<skill folder>/<name>` form are printed, never an absolute home path.
ship_shadowed_skills() {
  local root=$1 home=$3 skill state dir
  local -a entries
  dir=$(ship_skill_dir claude-code)
  read -ra entries <<<"$2"
  for skill in ship-run ${entries[@]+"${entries[@]}"}; do
    skill=${skill##*:}
    [ -f "$home/$dir/$skill/SKILL.md" ] || continue
    # diff's exit 2 is a read that failed, not a difference: say the comparison is
    # unavailable, since the personal copy still shadows the project one.
    diff -rq "$home/$dir/$skill" "$root/$dir/$skill" >/dev/null 2>&1
    case $? in
      0) continue ;;
      1) state='different from' ;;
      *) state='comparison unavailable with' ;;
    esac
    printf 'personal skill copy shadows %s (~/%s/%s): %s the project copy\n' \
      "$skill" "$dir" "$skill" "$state"
  done
}

# ship_merge_allow_warnings <root> <scripts dir> <config dir>: one line per merge
# call (`merge.sh`, `run-file.sh gate admit`) no Claude Code shell-tool allow
# rule (SHIP_SHELL_TOOL) matches in the user settings (<config dir>/settings.json) or the
# project's `settings.json` and `settings.local.json` in its Claude Code config
# folder (ship_project_config_dir). Without a match the
# call falls to the auto-mode classifier (#1419); a skill rename once left the
# owner's rule on the old path. The path checked is the one merge-gate.md has
# the run invoke: the project copy's relative path where one exists, else
# <scripts dir>. A rule matches as Claude Code's prefix rules do: `:*` or a
# trailing ` *` is any arguments. An unreadable file holds no rule.
ship_merge_allow_warnings() {
  local root=$1 dir=$2 config=$3 rules call rule glob hit skills project
  skills=$(ship_skill_dir claude-code); project=$root/$(ship_project_config_dir claude-code)
  [ -f "$root/$skills/ship-run/scripts/merge.sh" ] && dir=$skills/ship-run/scripts
  rules=$(for f in "$config/settings.json" "$project/settings.json" "$project/settings.local.json"; do
    [ -f "$f" ] && jq -r '.permissions.allow[]? | strings' "$f" 2>/dev/null
  done)
  rules=${rules//$'\r'/} # jq on Windows ends its lines in CRLF
  for call in merge.sh 'run-file.sh gate admit'; do
    hit=0
    while IFS= read -r rule; do
      case $rule in "$SHIP_SHELL_TOOL") hit=1 ;; "$SHIP_SHELL_TOOL"\(*\)) ;; *) continue ;; esac
      glob=${rule#"$SHIP_SHELL_TOOL"(}; glob=${glob%)}
      case $glob in *:\*) glob="${glob%:\*}*" ;; esac
      # The rule's text is a glob: its `*` is the wildcard. `x` stands for the
      # call's arguments.
      # shellcheck disable=SC2053
      [[ "$dir/$call x" == $glob ]] && hit=1
    done <<<"$rules"
    [ "$hit" = 1 ] || printf 'no Claude Code allow rule matches %s: merge calls fall to the auto-mode classifier; add %s(%s:*) to your settings\n' \
      "$dir/$call" "$SHIP_SHELL_TOOL" "$dir/$call"
  done
}
