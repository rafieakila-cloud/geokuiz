#!/usr/bin/env bash
# Pasang Quiz Geografi Bot di WSL (untuk testing / polling)
# Untuk cloud, lihat README.md bagian deploy Render.

set -euo pipefail

SRC="$(cd "$(dirname "${BASH_SOURCE[0]}")" && pwd)"
DST="$HOME/.geokuiz-app"
BIN="$HOME/.local/bin"

echo "==> Memasang Geokuiz dari: $SRC"

mkdir -p "$DST/geokuiz" "$BIN" "$HOME/.geokuiz"

cp "$SRC/main.py" "$DST/main.py"
cp "$SRC/server.py" "$DST/server.py"
cp "$SRC/render.yaml" "$DST/render.yaml"
cp "$SRC/requirements.txt" "$DST/requirements.txt"
cp "$SRC/README.md" "$DST/README.md"
for file in "$SRC"/geokuiz/*.py; do
    cp "$file" "$DST/geokuiz/"
done
find "$DST" -type d -name __pycache__ -exec rm -rf {} + 2>/dev/null || true

cat > "$BIN/geokuiz" <<'WRAPPER'
#!/usr/bin/env bash
exec python3 "$HOME/.geokuiz-app/main.py" "$@"
WRAPPER
chmod +x "$BIN/geokuiz"

for rc in "$HOME/.bashrc" "$HOME/.profile" "$HOME/.bash_profile"; do
    [ -f "$rc" ] || continue
    if ! grep -Fq '.local/bin' "$rc" 2>/dev/null; then
        printf '\n# CLI lokal\nexport PATH="$HOME/.local/bin:$PATH"\n' >> "$rc"
    fi
done

if "$BIN/geokuiz" bantuan > /dev/null 2>&1; then
    echo "✔ Geokuiz terpasang di: $BIN/geokuiz"
else
    echo "❌ Cek instalasi gagal." >&2
    exit 1
fi

echo "✔ Config: $HOME/.geokuiz"
echo
echo "Coba: geokuiz setup | geokuiz check"
echo "Deploy cloud (tanpa laptop): ikutin README.md"
