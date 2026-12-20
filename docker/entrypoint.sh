#!/usr/bin/env bash
# Start the book server (port 8000) and JupyterLab (port 8888).
# Any arguments replace this, e.g. `docker run -it IMAGE bash` or `... julia`.
set -euo pipefail

if [ "$#" -gt 0 ]; then
    exec "$@"
fi

BOOK=/home/physics/book
WORK=/home/physics/work

# Give the reader their own editable copy of every notebook. Existing files are
# never overwritten, so work saved in a mounted volume survives restarts.
mkdir -p "$WORK"
for nb in /home/physics/notebooks/*.ipynb; do
    [ -e "$nb" ] || continue
    [ -e "$WORK/$(basename "$nb")" ] || cp "$nb" "$WORK/"
done

python3 -m http.server 8000 --bind 0.0.0.0 --directory "$BOOK" >/dev/null 2>&1 &

cat <<MSG

  Computational Introductory Physics

    Read the book:        http://localhost:8000
    Edit and run code:    http://localhost:${JUPYTER_PORT_HINT:-8888}/lab

  Notebooks are in $WORK (mount a volume there to keep your changes).
  Stop with Ctrl-C.

MSG

# No token: this is meant for your own machine. Publish the ports on 127.0.0.1 only
# (as in the README); set JUPYTER_TOKEN to require one.
exec jupyter lab \
    --ip=0.0.0.0 --port=8888 --no-browser \
    --ServerApp.root_dir="$WORK" \
    --ServerApp.token="${JUPYTER_TOKEN:-}" \
    --ServerApp.password="" \
    --ServerApp.disable_check_xsrf=False
