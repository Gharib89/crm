#!/usr/bin/env bash
# Run-file mechanic: the gate, prove, ran, probe and call verbs, and the way to the verbs with a file each. Sourced by ../run-file.sh, never run.
# shellcheck disable=SC2154,SC2034 # shares the globals of run-file.sh (file, head, verb, usage)

case $verb in
gate)
  # `gate admit` appends `- HH:MM <sha> <word>` under `## Merge admission`, the record
  # `merge` reads (#1204). `clean` runs `gate clean` on the CI answer first and records
  # only on exit 0, printing one object whose `clean` is that answer (a held gate prints
  # the answer alone, exit 1); `human` records the human's word "merge" on a held gate;
  # `waiver` records a delegated ruler's waiver or ruling, trimmed, so the record
  # never claims an approval the human did not give (#1402).
  sub=${1:-}
  case $sub in record | read | clean | summary | admit) shift ;; *) ship_tooling "$usage" ;; esac
  kind="" ruling="" has_ruling=false
  if [ "$sub" = admit ]; then
    kind=${1:-}
    case $kind in clean | human | waiver) shift ;; *) ship_tooling "$usage" ;; esac
    others=()
    while [ $# -gt 0 ]; do
      if [ "$1" = --ruling ]; then
        ship_flag_value "$usage" "${2:-}" "--ruling needs the ruler's waiver or ruling, quoted word for word"
        case $2 in *$'\n'* | *$'\r'*) ship_tooling "a waiver's ruling is one line" ;; esac
        # Trimmed, so the line keeps one space after `waiver`, the form merge reads.
        ruling=$(printf '%s' "$2" | sed 's/^[[:space:]]*//; s/[[:space:]]*$//') has_ruling=true; shift 2
      else
        others+=("$1"); shift
      fi
    done
    set -- ${others[@]+"${others[@]}"}
    if [ "$kind" = waiver ]; then
      [[ $ruling =~ [^[:space:]] ]] || ship_tooling "gate admit waiver needs --ruling <text>, the ruler's waiver or ruling quoted word for word"
    else
      [ "$has_ruling" = false ] || ship_tooling "--ruling belongs to gate admit waiver only"
    fi
  fi
  if [ "$sub" = record ] || [ "$sub" = clean ] || [ "$sub" = summary ] || { [ "$sub" = admit ] && [ "$kind" = clean ]; }; then
    # `-` is the verdict on stdin, so it is the one dash-led value a positional may be.
    src=${1:-}
    case $src in '' | -?*) ship_tooling "$usage" ;; esac
    shift
  fi
  if [ "$sub" = summary ]; then
    # shellcheck source=run-file-gate-summary.sh
    source "$SHIP_SCRIPTS/lib/run-file-gate-summary.sh"
    # Every refusal of the summary, the Run file's own resolution included, is
    # no verdict, so each exits 2 on the unavailable closing line (#1483).
    ship_tooling() { summary_unavailable "$1"; }
    ship_fail() { summary_unavailable "$1"; }
  fi
  parse_file "$@"
  [ -z "$results" ] || ship_tooling "$usage"
  if [ "$sub" = summary ]; then
    [ -z "$head" ] || ship_tooling "$usage"
    [[ $src =~ ^[1-9][0-9]*$ ]] || ship_tooling "$usage"
    gate_summary "$src"
    exit $?
  elif [ "$sub" = admit ]; then
    [ -n "$head" ] || ship_tooling "$usage"
    [[ $head =~ ^[0-9a-f]{7,64}$ ]] || ship_tooling "--head takes a full or abbreviated commit sha"
    # The record `merge` reads: `clean` only when the clean gate holds for this head over
    # this CI answer (a held gate writes nothing), `human` for the human's word "merge",
    # `waiver` for the ruler's ruling, which rides on the line after the word.
    answer=null
    if [ "$kind" = clean ]; then
      answer=$(gate_clean "$src"); rc=$?
      [ "$rc" -eq 0 ] || { printf '%s\n' "$answer"; exit "$rc"; }
    fi
    append_to_section "## Merge admission" "$(ship_admission_line "$head" "$kind" "$ruling")"
    jq -cn --arg f "$file" --arg h "$head" --arg k "$kind" --argjson c "$answer" --arg r "$ruling" \
      '{run_file: $f, head: $h, admitted: $k, clean: $c} | if $k == "waiver" then .ruling = $r else . end'
  elif [ "$sub" = clean ]; then
    [ -n "$head" ] || ship_tooling "$usage"
    [[ $head =~ ^[0-9a-f]{7,64}$ ]] || ship_tooling "--head takes a full or abbreviated commit sha"
    gate_clean "$src"
    exit $?
  elif [ "$sub" = read ]; then
    [ -n "$head" ] || ship_tooling "$usage"
    [[ $head =~ ^[0-9a-f]{7,64}$ ]] || ship_tooling "--head takes a full or abbreviated commit sha"
    gate_record_last "$(cat "$file")"
    case $? in 0) ;; 1) ship_fail "no gate record in $file" ;; *) ship_fail "the gates on the last gate record in $file are not a JSON object of gate results" ;; esac
    current=false
    ship_same_head "$rhead" "$head" && current=true
    behind=$(git rev-list --count "$rhead..$head" 2>/dev/null) || behind=null
    jq -cn --arg f "$file" --arg v "$rverdict" --arg h "$rhead" --argjson g "${rgates:-null}" --argjson c "$current" --argjson b "${behind:-null}" \
      '{run_file: $f, verdict: $v, head: $h, gates: $g, current: $c, behind: $b}'
  else
    if [ "$src" = - ]; then body=$(cat)
    else [ -f "$src" ] && [ -r "$src" ] || ship_tooling "cannot read the gate verdict at $src"; body=$(cat "$src")
    fi
    verdict=$(jq -rs 'map(select(type == "object" and (.verdict | type) == "string")) | last | .verdict // empty' <<<"$body" 2>/dev/null) \
      || ship_tooling "the gate verdict is not JSON"
    [ -n "$verdict" ] || ship_tooling "the gate verdict has no verdict key"
    # The gates ride on the line so the merge gate can cite them without
    # re-running the gate; only an object counts, and `jq -c` keeps it one line.
    gates=$(jq -rsc 'map(select(type == "object" and (.verdict | type) == "string")) | last | (.gates | select(type == "object")) // empty' <<<"$body" 2>/dev/null)
    [[ $verdict =~ ^[A-Za-z0-9_-]+$ ]] || ship_tooling "the gate's verdict '$verdict' is not one word"
    # The gate's own contract is pass | fail | unavailable (#1636); a per-check
    # status such as deferred-to-ci is no verdict, and refusing it here keeps a
    # hand-written word from surfacing only later, at close 5 and gate clean.
    case $verdict in pass | fail | unavailable) ;; *) ship_fail "the gate verdict '$verdict' is not one of pass, fail, unavailable (a check reported deferred-to-ci leaves the verdict pass)" ;; esac
    # A run with no secrets result scanned nothing for a credential before the
    # push, so its verdict is no pass, whatever the gate said.
    jq -e 'has("secrets")' >/dev/null 2>&1 <<<"${gates:-null}" || verdict=unavailable
    [ -n "$head" ] || head=$(git rev-parse HEAD 2>/dev/null) || ship_tooling "no --head given and not inside a git checkout"
    [[ $head =~ ^[0-9a-f]{7,64}$ ]] || ship_tooling "--head takes a full or abbreviated commit sha"
    append_to_section "## Local gate" "- $(date -u +%H:%M) $head $verdict${gates:+ $gates}"
    jq -cn --arg f "$file" --arg h "$head" --arg v "$verdict" '{run_file: $f, head: $h, verdict: $v}'
  fi
  ;;
timing)
  # shellcheck source=run-file-verb-timing.sh
  source "$SHIP_SCRIPTS/lib/run-file-verb-timing.sh"
  ;;
prove)
  # The positionals end where <where> begins.
  args=()
  while [ $# -gt 0 ]; do case $1 in --*) break ;; esac; args+=("$1"); shift; done
  [ ${#args[@]} -ge 2 ] || ship_tooling "$usage"
  # <where> ends at `--`; the command tail, `--` included, goes to revert-red as
  # typed.
  where=() proofarg=() how=reverting mutant=""
  while [ $# -gt 0 ] && [ "$1" != -- ]; do
    if [ "$1" = --fix ]; then
      ship_flag_value "$usage" "${2:-}"
      proofarg+=(--fix "$2"); shift 2
    elif [ "$1" = --mutant ]; then
      ship_flag_value "$usage" "${2:-}"
      proofarg+=(--mutant "$2"); how=mutating mutant=$2; shift 2
    elif [ "$1" = --cwd ]; then
      ship_flag_value "$usage" "${2:-}"
      proofarg+=(--cwd "$2"); shift 2
    else
      where+=("$1"); shift
    fi
  done
  parse_file ${where[@]+"${where[@]}"}
  no_extra
  # `close 4` looks the line up by the path git diff prints, top-relative with
  # no leading `./`, so the line is written in that form. revert-red takes the
  # paths as typed: a `./` can be what keeps a name like `:x.sh` literal.
  recorded=("${args[@]}")
  for i in "${!recorded[@]}"; do
    while [ "${recorded[i]#./}" != "${recorded[i]}" ]; do recorded[i]=${recorded[i]#./}; done
  done
  # The line lists the paths space-separated, and `close 4` splits them back on
  # that space.
  for p in "${args[@]:1}"; do
    case $p in *[[:space:]]*) ship_tooling "prove cannot record '$p': a reverted path holding whitespace cannot be read back from its line" ;; esac
  done
  head=$(git rev-parse HEAD 2>/dev/null) || ship_tooling "prove records the head revert-red runs on: not inside a git checkout with a commit"
  answer=$(bash "$SHIP_SCRIPTS/revert-red.sh" "${args[@]}" ${proofarg[@]+"${proofarg[@]}"} "$@")
  rc=$?
  [ "$rc" -eq 0 ] || { printf '%s\n' "$answer"; exit "$rc"; }
  out=$(jq -c --arg f "$file" --arg h "$head" '. + {run_file: $f, head: $h}' <<<"$answer" 2>/dev/null) \
    || ship_tooling "revert-red did not print a JSON verdict"
  line="Reverted-fix: ${recorded[0]}: red at $head $how ${recorded[*]:1}"
  if [ -n "$mutant" ]; then
    # The patch a red was proved with is usually a temp file; a copy beside the
    # Run file, named by its content digest, lets the self-review read whether
    # it broke behaviour or only the subject's loading.
    rel=mutants/$(git hash-object -- "$mutant").patch || ship_tooling "cannot digest the mutant patch $mutant"
    # Content-addressed, so an existing copy is this patch: an earlier line may
    # name it, and a fresh one lands whole through a rename.
    dst=$(dirname "$file")/$rel
    [ -e "$dst" ] || { mkdir -p "${dst%/*}" && cp -- "$mutant" "$dst.tmp.$$" && mv -f -- "$dst.tmp.$$" "$dst"; } \
      || ship_tooling "cannot keep a copy of the mutant patch beside $file"
    line+=" with patch $rel"
    out=$(jq -c --arg c "$(dirname "$file")/$rel" '. + {mutant_copy: $c}' <<<"$out") \
      || ship_tooling "cannot add the mutant copy to prove's answer"
  fi
  append_to_section "## Evidence" "$line"
  jq -c . <<<"$out"
  ;;
ran)
  names=()
  # A name may begin with `--`, so only the flags <where> reads end the names.
  while [ $# -gt 0 ]; do case $1 in --file | --issue | --scratchpad | --result | --head) break ;; esac; names+=("$1"); shift; done
  [ ${#names[@]} -ge 1 ] || ship_tooling "$usage"
  parse_file "$@"
  no_extra
  # Every name is checked before any line is written, so a bad one leaves the
  # record as it was.
  # parse_result is the name check close 3 --result applies; the word is a stand-in.
  for nm in "${names[@]}"; do parse_result "$nm=pass"; done
  head=$(git rev-parse HEAD 2>/dev/null) || ship_tooling "ran records the head the verification ran at: not inside a git checkout with a commit"
  for nm in "${names[@]}"; do append_to_section "## Evidence" "Ran: $nm at $head"; done
  printf '%s\n' "${names[@]}" | jq -cRn --arg f "$file" --arg h "$head" '{run_file: $f, ran: [inputs | {name: ., head: $h}]}'
  ;;
probe)
  command_args probe ref "$@"
  run_command probe
  # Shell-quoted, so each argument's boundary survives on the one line and the
  # command can be re-run as recorded.
  cmd=$(printf '%q ' "${cmdv[@]}")
  cmd=${cmd% }
  append_to_section "## Evidence" "Probe: $ref: $cmd => exit $rc at $head: $last"
  jq -cn --arg f "$file" --arg r "$ref" --arg c "$cmd" --argjson x "$rc" --arg h "$head" --arg l "$last" \
    '{run_file: $f, ref: $r, command: $c, exit: $x, head: $h, last: $l}'
  ;;
suite)
  # shellcheck source=run-file-verb-suite.sh
  source "$SHIP_SCRIPTS/lib/run-file-verb-suite.sh"
  ;;
call)
  why=${1:-}
  case $why in '' | -*) ship_tooling "$usage" ;; esac
  case $why in *$'\n'*) ship_tooling "a direct call's why is one line" ;; esac
  shift
  where=()
  while [ $# -gt 0 ] && [ "$1" != -- ]; do where+=("$1"); shift; done
  [ "${1:-}" = -- ] && [ $# -ge 2 ] || ship_tooling "$usage"
  shift
  parse_file ${where[@]+"${where[@]}"}
  no_extra
  # A credential would land in the Run file and in the summary an unattended run
  # posts to the PR, and the host CLI authenticates a direct call itself. The
  # refusal leaves the command out, so the credential reaches no output either.
  # `authorization` keyed by `:` or `=` anywhere in a word covers every header
  # spelling (`-H v`, `-Hv`, `--header=v`, a JSON `--headers` object with it at
  # any key); a field's value (gh's -f and -F, az's --body) is request content.
  skip=false
  for w in "$@"; do
    if [ "$skip" = true ]; then
      skip=false
      continue
    fi
    case $w in
    -f | -F | --raw-field | --field | --body) skip=true && continue ;;
    -f* | -F* | --raw-field=* | --field=* | --body=*) continue ;;
    esac
    lw=$(printf '%s' "$w" | tr '[:upper:]' '[:lower:]')
    case $lw in *authorization[:=]* | *authorization[\ \"\']*[:=]*)
      ship_fail "a direct call carries no credential: the host CLI authenticates it, so drop the Authorization header"
      ;;
    esac
  done
  cmd=$(printf '%q ' "$@")
  cmd=${cmd% }
  rest=false
  { [ "$1 ${2:-}" = "gh api" ] || [ "$1 ${2:-}" = "az rest" ]; } && [ $# -ge 3 ] && rest=true
  # `graphql` is the one `gh api` endpoint that is not REST, as a word, a path
  # or a URL. Only the endpoint, the first word that is neither a flag nor a
  # flag's value, is matched, so a field value naming graphql is still REST, and
  # its query string or fragment is stripped first, since gh sends neither.
  if [ "$1" = gh ]; then
    set -- "${@:3}"
    while [ $# -gt 0 ]; do
      case $1 in
      -X | --method | -H | --header | -f | --raw-field | -F | --field | --input | -q | --jq | -t | --template | --cache | -p | --preview | --hostname) shift 2 || break ;;
      -*) shift ;;
      *)
        ep=${1%%[?#]*}
        case ${ep%/} in graphql | */graphql) rest=false ;; esac
        break
        ;;
      esac
    done
  fi
  [ "$rest" = true ] || ship_fail "a direct call goes through the host's REST form, \`gh api <REST path>\` or \`az rest\`; the cloud sandbox's proxy refuses GitHub GraphQL, which \`gh\` porcelain runs on, with a 403: $cmd"
  append_to_section "## Direct calls" "- $cmd · $why"
  jq -cn --arg f "$file" --arg c "$cmd" --arg w "$why" '{run_file: $f, command: $c, why: $w}'
  ;;
note)
  # shellcheck source=run-file-verb-note.sh
  source "$SHIP_SCRIPTS/lib/run-file-verb-note.sh"
  ;;
tasks | summary)
  # shellcheck source=run-file-verb-summary.sh
  source "$SHIP_SCRIPTS/lib/run-file-verb-summary.sh"
  ;;
retract)
  # shellcheck source=run-file-verb-retract.sh
  source "$SHIP_SCRIPTS/lib/run-file-verb-retract.sh"
  ;;
*)
  ship_tooling "$usage"
  ;;
esac
