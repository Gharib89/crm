#!/usr/bin/env bash
# The reviewer grammar: how a Run file's `Round:` and `Stop:` lines and a
# profile's `## Reviewers` rows read, as jq defs, and how a `Suite:` line reads
# (SHIP_SUITES, at the end). Sourced by _lib.sh, never run.
#
# `close 7` (gate_phase7), `gate clean` (gate_clean) and `summary` splice
# SHIP_REVIEW_GRAMMAR into their jq program, so no two can read one line two
# ways: a reading that differed would let a run close a phase the gate then holds
# for the same evidence. The caller binds, before the defs:
#   $evidence   the Run file's unfenced lines, each with a leading `- ` and its
#               trailing blanks dropped
#   $reviewers  ship_reviewers rows (lib/poll.sh)
#   $round_re   the rest of a well-formed `Round: <name> ` line (run-file-readers.sh)
# `settled` is not here: it needs the caller's coverage of each stamp ($cover).
# No single quote may appear below: the string is spliced into a quoted program.
# shellcheck disable=SC2034 # read by run-file-clean-gate.sh, run-file-phase-gates.sh and run-file-verb-summary.sh
SHIP_REVIEW_GRAMMAR='
      def rests($prefix): [$evidence[] | select(startswith($prefix)) | ltrimstr($prefix)];
      # The overrides a human weighs: every `Override: ` line but a `none`.
      def overrides: rests("Override: ") | map(select(. != "" and . != "none" and . != "None."));
      # The last `Stop: <name>: ` rest as written, empty when the reviewer has none.
      def last_stop($name): rests("Stop: " + $name + ": ") | last // "";
      # `not reviewed: <cause>` is `not reviewed` with its cause attached.
      def stop($name): (rests("Stop: " + $name + ": ") | last // "missing stop")
        | if startswith("not reviewed: ") then "not reviewed" else . end;
      def reviewed($name): (rests("Round: " + $name + " ") | last // "") | test($round_re);
      # A stamp is the head a stop or result was recorded on, `<word> at <sha>`.
      def word: sub(" at [0-9a-f]{7,64}$"; "");
      def stamp: [capture(" at (?<s>[0-9a-f]{7,64})$").s] | first // "";
      # A finding declined and raised again was not answered by the next round
      # reading an unchanged tree: declining is no cheaper than fixing, so the
      # reviewer stops on cap.
      def reraised($name): any(rests("Round: " + $name + " ")[]; test("^[1-9][0-9]*: re-raised declined: "));
      # Capped with findings: Cap: spent on a tree-changing last round, which a
      # docs-only end before the cap, also `Stop: cap`, is not, nor is a
      # re-raised declined finding: no fix went unread, so no fallback stands in. The dispositioned
      # rounds must read 1..Cap exactly: a gapped, blank or overrun record is no
      # evidence of a spent cap.
      def rounds($name): [rests("Round: " + $name + " ")[] | select(test($round_re))
        | capture("^(?<n>[1-9][0-9]*):").n | tonumber] | unique;
      # The numeric Cap: of a reviewer as a one-element array, empty for `None.`.
      def cap_of($name): [$reviewers[] | select(.name == $name) | .cap | numbers];
      # `Stop: cap` that no re-raised declined finding caused.
      def cap_unraised($name): (stop($name) | word) == "cap" and (reraised($name) | not);
      def cap_spent($name): cap_unraised($name)
        and (cap_of($name) as $cap | $cap != [] and rounds($name) == [range(1; $cap[0] + 1)]);
      # A docs-only end: `Stop: cap` on rounds reading 1..k, k short of any Cap:.
      def docs_only_end($name): cap_unraised($name)
        and (rounds($name) as $rounds | ($rounds | length) as $k | cap_of($name) as $cap
             | $k > 0 and $rounds == [range(1; $k + 1)] and ($cap == [] or $k < $cap[0]));
      # The head the last local review of a `Past-cap` or `Docs-only` kind read
      # with its tree unchanged: the sha, before the review part the line names.
      def local_stamp($kind; $name): rests($kind + ": " + $name + ": tree unchanged at ") | last // ""
        | (capture("^(?<s>[0-9a-f]{7,64})(: |$)").s // "");
      # A primary whose last stop leaves its fixes to a fallback: it never
      # reviewed, did not land, or spent its Cap: with findings.
      def owes_fallback($name): (stop($name) | IN("not reviewed", "not landed")) or cap_spent($name);
'

# A `Suite: <name>: <pass|flaky|break> at <sha>[: <note>]` rest, read the one way
# both `gate clean` and `gate summary`'s audit section read it: an array of rests
# in, each suite's last line out as {n, w, s, t}, t the rest as written, and
# at_head($h) on one of them saying whether its stamp is that head (either one a
# prefix of the other). No single quote may appear below: the string is spliced
# into a quoted program.
# shellcheck disable=SC2034 # read by run-file-clean-gate.sh and run-file-gate-summary.sh
SHIP_SUITES='
      def suites_last: [.[] | capture("^(?<n>.+?): (?<w>pass|flaky|break) at (?<s>[0-9a-f]{7,64})(: |$)") as $c
        | $c + {t: .}] | group_by(.n) | map(last);
      def at_head($h): .s as $s | ($h | startswith($s)) or ($s | startswith($h));'
