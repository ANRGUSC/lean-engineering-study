#!/usr/bin/env bash
# Build a flat, self-contained arXiv source tarball for a paper variant.
#
#   scripts/build_arxiv_tarball.sh [variant] [version]
#   (defaults: lean-adoption-2026 v1 -> dist/arxiv-lean-adoption-2026-v1.tar.gz)
#
# Steps: (1) flatten main.tex paths, (2) fresh pdflatex+bibtex build to get a
# current main.bbl, (3) pack main.tex + main.bbl + the figures actually used,
# (4) extract the tarball into a clean directory and test-compile it exactly as
# arXiv would (no .bib, no repo), failing on any error or warning.
set -euo pipefail

VARIANT="${1:-lean-adoption-2026}"
VERSION="${2:-v1}"
ROOT="$(cd "$(dirname "${BASH_SOURCE[0]}")/.." && pwd)"
SRC="$ROOT/papers/$VARIANT"
SHARED="$ROOT/papers/shared"
OUT="$ROOT/dist/arxiv-$VARIANT-$VERSION.tar.gz"
WORK="$(mktemp -d)"
trap 'rm -rf "$WORK"' EXIT

check_log() { # fail on LaTeX errors/warnings or bad boxes
  if grep -nE '^!|LaTeX Warning|Package [A-Za-z0-9]+ Warning|Overfull|Underfull' "$1"; then
    echo "ERROR: problems found in $1 (see above)" >&2; exit 1
  fi
}

# 1. Flatten paths in a copy of main.tex (the tracked source is untouched).
mkdir -p "$WORK/build" "$WORK/pack" "$WORK/verify"
sed -e 's|\\graphicspath{{\.\./shared/figures/}}|\\graphicspath{{./}}|' \
    -e 's|\\bibliography{\.\./shared/references}|\\bibliography{references}|' \
    "$SRC/main.tex" > "$WORK/build/main.tex"
grep -q '\\graphicspath{{./}}' "$WORK/build/main.tex" || { echo "ERROR: graphicspath rewrite failed" >&2; exit 1; }
grep -q '\\bibliography{references}' "$WORK/build/main.tex" || { echo "ERROR: bibliography rewrite failed" >&2; exit 1; }
if grep -n '\.\./' "$WORK/build/main.tex"; then
  echo "ERROR: main.tex still references a parent directory" >&2; exit 1
fi

mapfile -t FIGS < <(grep -oE '\\includegraphics(\[[^]]*\])?\{[^}]+\}' "$WORK/build/main.tex" | sed -E 's/.*\{([^}]+)\}/\1/' | sort -u)
for f in "${FIGS[@]}"; do cp "$SHARED/figures/$f" "$WORK/build/"; done
cp "$SHARED/references.bib" "$WORK/build/"

# 2. Fresh full build to regenerate main.bbl.
(
  cd "$WORK/build"
  pdflatex -interaction=nonstopmode -halt-on-error main.tex >/dev/null
  bibtex main >/dev/null
  if grep -n 'Warning--' main.blg; then echo "ERROR: BibTeX warnings" >&2; exit 1; fi
  pdflatex -interaction=nonstopmode -halt-on-error main.tex >/dev/null
  pdflatex -interaction=nonstopmode -halt-on-error main.tex >/dev/null
)
check_log "$WORK/build/main.log"

# 3. Pack only what arXiv needs.
cp "$WORK/build/main.tex" "$WORK/build/main.bbl" "$WORK/pack/"
for f in "${FIGS[@]}"; do cp "$WORK/build/$f" "$WORK/pack/"; done
mkdir -p "$(dirname "$OUT")"
tar -C "$WORK/pack" --sort=name --owner=0 --group=0 --numeric-owner -czf "$OUT" .

# 4. Standalone test-compile from the tarball alone.
tar -C "$WORK/verify" -xzf "$OUT"
(
  cd "$WORK/verify"
  for _ in 1 2 3; do pdflatex -interaction=nonstopmode -halt-on-error main.tex >/dev/null; done
)
check_log "$WORK/verify/main.log"
if grep -q 'Citation.*undefined\|There were undefined' "$WORK/verify/main.log"; then
  echo "ERROR: undefined citations/references in standalone build" >&2; exit 1
fi
cp "$WORK/verify/main.pdf" "${OUT%.tar.gz}-preview.pdf"

echo "== $OUT"
tar -tzvf "$OUT"
grep -E 'Output written' "$WORK/verify/main.log"
echo "bibitems: $(grep -c '\\bibitem' "$WORK/pack/main.bbl")   figures: ${#FIGS[@]}"
echo "preview:  ${OUT%.tar.gz}-preview.pdf"
echo "OK: standalone compile clean (0 errors, 0 warnings, 0 bad boxes)"
