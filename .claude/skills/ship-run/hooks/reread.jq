# What counts as re-reading a ship run's records after a compaction, over a
# Claude Code session transcript slurped into an array. One definition for
# hooks/compaction-reread.sh, which holds a run's next run-file call until the
# re-reads happen, and scripts/live-run-checks.sh in the source repo, which
# checks they did.

def text: if type == "string" then . else [.[]? | .text? // empty] | join("\n") end;

# A read is a Read of a path ending <p>, or a Bash read command (Ship reads
# references with `sed -n`) whose arguments, before any separator, end one in
# <p>; a sed or awk -i edit, or a redirect into <p>, is a write, not a read.
# <p> is matched as text: the Run file's state folder can hold any character.
def reads($p): .message.content[]? | select(.type? == "tool_use")
  | (.name == "Read" and ((.input.file_path? // "") | endswith($p)))
    or (.name == "Bash" and ((.input.command? // "")
      | test("(^|[\n;&|(])\\s*((cat|head|tail|grep|less)\\s|(sed|awk)\\s(?!([^\n;&|]*\\s)?-i))[^\n;&|>]*" + ($p | gsub("(?<c>[\\\\.^$|?*+()\\[\\]{}])"; "\\\(.c)")) + "([\\s;&|)\"']|$)")));

# The indexes of the transcript's compact boundaries, in order.
def boundaries: [to_entries[] | select(.value.type == "system" and .value.subtype == "compact_boundary") | .key];

# The last value <field> found, matching <pattern>, on a tool result line before
# index $b that is one JSON object in run-file.sh's own output shape (the
# runtime can append notes on later lines): `.run_file` for the Run file,
# `.read // .opened.read` for the last flip's reference. A grep line, or a
# fixture line nesting those keys deeper, is no flip.
def printed(field; $pattern; $b): [.[:$b][] | select(.type == "user") | .message.content[]?
  | select(.type? == "tool_result") | .content | text | split("\n")[] | fromjson? | objects | field | strings
  | select(test("^(" + $pattern + ")$"))] | last;
def run_file_before($b): printed(.run_file; ".+"; $b);
def flip_read_before($b): printed(.read // .opened?.read; "reference/[A-Za-z0-9._-]+\\.md"; $b);

# After index $b, a tool call read <p>.
def read_after($p; $b): any(.[$b + 1:][] | select(.type == "assistant"); reads($p));
# After index $b, the compaction re-attached <p> with its content, which brings
# it into the summarised context as a read would.
def attached_after($p; $b): any(.[$b + 1:][]; .type == "attachment" and .attachment.type? == "file"
  and ((.attachment.filename? // "") | endswith($p)) and (.attachment.content? != null));
