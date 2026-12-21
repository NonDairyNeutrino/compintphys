#!/usr/bin/env bash
# Render the whole book, executing the chapters in parallel.
#
# `quarto render` runs the chapters one after another, but each chapter is an
# independent Julia session. This renders each page on its own (one Quarto process
# and one private Julia server per page, up to $JOBS at a time), which fills
# `_freeze/`; the final `quarto render` then assembles the book from the frozen
# results, so it executes nothing that is already up to date.
#
#   scripts/render_parallel.sh            # JOBS defaults to the number of CPUs, at most 8
#   JOBS=3 scripts/render_parallel.sh
#
# Needs the same tools as `quarto render`. Pages whose results are already frozen
# (unchanged since the last render) finish immediately, so reruns stay cheap.
set -euo pipefail
cd "$(dirname "$0")/.."

cpus=$(nproc 2>/dev/null || echo 2)
JOBS=${JOBS:-$(( cpus > 8 ? 8 : cpus ))}
log_dir=$(mktemp -d)
trap 'rm -rf "$log_dir"' EXIT

render_one() {
    local f=$1 name rt start=$SECONDS
    name=$(basename "${f%.qmd}")
    rt=$(mktemp -d)   # a private Quarto Julia server for this page
    if XDG_RUNTIME_DIR=$rt quarto render "$f" --to html >"$log_dir/$name.log" 2>&1; then
        echo "done   $name ($(( SECONDS - start )) s)"
    else
        echo "FAILED $name; last lines of its log:" >&2
        tail -n 25 "$log_dir/$name.log" >&2
        return 1
    fi
    rm -rf "$rt"
}
export -f render_one
export log_dir

echo "Executing pages with up to $JOBS at a time..."
start_all=$SECONDS
printf '%s\n' index.qmd chapters/[0-9]*.qmd appendices/julia-primer.qmd \
    | xargs -P "$JOBS" -I{} bash -c 'render_one {}'

echo "Pages executed in $(( SECONDS - start_all )) s."
echo "Assembling the book from the frozen results..."
quarto render --to html
