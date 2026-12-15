#!/bin/sh
# Checks which forms of the `## Process` import line Claude Code expands
# (ADR-PY-S01 § The process is a file the instructions import). Expected: live yes, span no, html no.
# Exits 0 only then; a live import that does not expand means the check itself did not work (claude
# missing, signed out, or failed), so it is a failure, never a pass.
# Usage: sh import-off-check.sh   (needs `claude` signed in; makes a temp dir and removes its files)
set -u
command -v claude >/dev/null 2>&1 || { echo "error: claude not found"; exit 2; }
T=$(mktemp -d)
for v in live span html; do
  mkdir -p "$T/$v/docs"
  echo "Process marker: token-$v-$(openssl rand -hex 4)" > "$T/$v/docs/process-said.md"
done
printf '## Process\n@docs/process-said.md\n'             > "$T/live/CLAUDE.md"
printf '## Process\n`@docs/process-said.md`\n'           > "$T/span/CLAUDE.md"
printf '## Process\n<!-- @docs/process-said.md -->\n'    > "$T/html/CLAUDE.md"
claude --version
rc=0
for v in live span html; do
  out=$(cd "$T/$v" && echo "Without using any tools: quote verbatim any line in your context that contains the words 'Process marker'. If there is none, answer exactly NONE." \
    | claude -p --model haiku --tools= 2>/dev/null) || out=""
  tok=$(sed 's/^Process marker: //' "$T/$v/docs/process-said.md")
  case "$out" in *"$tok"*) r=expanded ;; *) r=not-expanded ;; esac
  echo "$v: $r"
  if [ "$v" = live ] && [ "$r" != expanded ]; then echo "control failed: the live import did not expand"; rc=1; fi
  if [ "$v" != live ] && [ "$r" = expanded ]; then echo "off form expanded: $v"; rc=1; fi
done
for v in live span html; do
  rm -f "$T/$v/docs/process-said.md" "$T/$v/CLAUDE.md"; rmdir "$T/$v/docs" "$T/$v"
done
rmdir "$T"
exit $rc
