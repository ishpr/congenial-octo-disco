#!/usr/bin/env bash
# Build the submission zip:  ./make_zip.sh
# Includes every file git would track (committed or not) and nothing that
# .gitignore excludes, so .env, .venv, caches, the SQLite file and .git stay out.
# Then unzips it to a temp folder and checks nothing forbidden slipped in.
set -euo pipefail
cd "$(dirname "$0")"

NAME="penguin-takehome"
OUT="dist/${NAME}.zip"
STAGE="$(mktemp -d)"
trap 'rm -rf "$STAGE"' EXIT

mkdir -p dist "$STAGE/$NAME"
git ls-files --cached --others --exclude-standard | while read -r f; do
  [ -f "$f" ] || continue # tracked but deleted locally
  mkdir -p "$STAGE/$NAME/$(dirname "$f")"
  cp -p "$f" "$STAGE/$NAME/$f"
done

rm -f "$OUT"
(cd "$STAGE" && zip -qr - "$NAME") > "$OUT"

# Verify
BAD="$(unzip -Z1 "$OUT" | grep -E '(^|/)(\.git/|\.env$|\.venv/|venv/|node_modules/|__pycache__/|\.DS_Store$)|\.db$|\.pyc$' || true)"
if [ -n "$BAD" ]; then
  echo "ERROR: forbidden files in zip:"; echo "$BAD"; exit 1
fi
echo "Wrote $OUT ($(du -h "$OUT" | cut -f1), $(unzip -Z1 "$OUT" | wc -l | tr -d ' ') entries)"
echo "Test it:  rm -rf /tmp/ziptest && unzip -q $OUT -d /tmp/ziptest && /tmp/ziptest/$NAME/run.sh"
