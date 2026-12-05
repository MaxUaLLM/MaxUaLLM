#!/usr/bin/env bash
# Rewrites the block between RECENT_PRS markers in README.md with the
# owner's most recently merged pull requests to repositories they don't own.
set -euo pipefail

owner="${OWNER:?OWNER is required}"
limit="${LIMIT:-8}"

list="$(gh api -X GET search/issues \
  -f q="is:pr is:merged author:${owner} -user:${owner}" \
  -f sort=updated -f order=desc -f per_page="${limit}" \
  --jq '.items[]
        | (.repository_url | sub("^https://api.github.com/repos/"; "")) as $repo
        | (.title | gsub("[\\[\\]<>|]"; "")) as $title
        | "- [`\($repo)#\(.number)`](\(.html_url)) \($title)"')"

if [ -z "$list" ]; then
  list="nothing merged yet, the first patches are in review."
fi

LIST="$list" python3 - <<'PY'
import os, re
path = "README.md"
text = open(path, encoding="utf-8").read()
block = "<!--RECENT_PRS:start-->\n" + os.environ["LIST"] + "\n<!--RECENT_PRS:end-->"
new = re.sub(r"<!--RECENT_PRS:start-->.*?<!--RECENT_PRS:end-->", lambda _: block, text, flags=re.S)
if new != text:
    open(path, "w", encoding="utf-8").write(new)
PY
