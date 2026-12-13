#!/usr/bin/env bash
set -euo pipefail
ROOT="$(cd "$(dirname "$0")/.." && pwd)"
NAME="${1:-}"
if [[ $# -ne 1 || ! "$NAME" =~ ^[[:alnum:]][[:alnum:]_-]*$ ]]; then
  echo "usage: $0 SHORT_NAME (letters, digits, underscore, hyphen; start with a letter or digit)" >&2
  exit 1
fi
DIR="$ROOT/papers/$NAME"
if [[ -e "$DIR" ]]; then
  echo "exists: $DIR" >&2
  exit 1
fi
# Check all source templates before creating a dossier.
for template in A B C; do
  [[ -r "$ROOT/templates/$template.md" ]] || { echo "missing template: $template" >&2; exit 1; }
done
mkdir "$DIR"
TODAY="$(date +%F)"
for pair in 'A:A-解剖' 'B:B-压力测试' 'C:C-判决书'; do
  source_name="${pair%%:*}"
  target_name="${pair#*:}"
  sed -e "s/^paper_id:.*/paper_id: \"$NAME\"/" \
      -e "s/{{YYYY-MM-DD}}/$TODAY/g" \
      -e 's|(../docs/|(../../docs/|g' \
      "$ROOT/templates/$source_name.md" > "$DIR/$target_name.md"
done
cat > "$DIR/README.md" <<EOF
# $NAME

- A: [A-解剖.md](A-解剖.md)
- B: [B-压力测试.md](B-压力测试.md)
- C: [C-判决书.md](C-判决书.md)
EOF
echo "created $DIR"
