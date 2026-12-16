#!/usr/bin/env bash
# Render Manim scenes into lightweight H.264 MP4s under assets/animations/
# Usage: ./animations/render.sh [slug ...]
set -euo pipefail
ROOT="$(cd "$(dirname "$0")/.." && pwd)"
ANIM_DIR="$ROOT/animations"
OUT_DIR="$ROOT/assets/animations"
MEDIA="${MANIM_MEDIA_DIR:-/tmp/manim_foundations_media}"
RES="${RES:-960,540}"
FPS="${FPS:-15}"

mkdir -p "$OUT_DIR"

render_one() {
  local slug="$1"
  local script="$ANIM_DIR/$slug/scene.py"
  local scene
  scene=$(grep -oP '^class \K\w+(?=\(Scene\))' "$script" | head -1)
  echo "== Rendering $slug ($scene)"
  PYTHONPATH="$ANIM_DIR/common:${PYTHONPATH:-}" \
    manim --progress_bar none -r "$RES" --fps "$FPS" \
    --media_dir "$MEDIA/$slug" -o "$slug" "$script" "$scene" >/dev/null
  local raw_mp4
  raw_mp4=$(find "$MEDIA/$slug/videos" -name "${slug}.mp4" | head -1)
  # Re-encode with faststart + yuv420p for instant universal browser playback
  ffmpeg -v error -y -i "$raw_mp4" \
    -c:v libx264 -pix_fmt yuv420p -crf 24 -preset medium -movflags +faststart -an \
    "$OUT_DIR/${slug}.mp4"
  # Also generate crisp poster thumbnail near end so video never shows a black empty box at 0:00
  ffmpeg -v error -y -sseof -1.2 -i "$OUT_DIR/${slug}.mp4" -frames:v 1 -q:v 4 "$OUT_DIR/${slug}.jpg"
  ls -lh "$OUT_DIR/${slug}.mp4" "$OUT_DIR/${slug}.jpg" | awk '{print "   OK:", $5, $NF}'
}

if [[ $# -gt 0 ]]; then
  for s in "$@"; do render_one "$s"; done
else
  for d in "$ANIM_DIR"/*/; do
    [[ "$(basename "$d")" == "common" ]] && continue
    [[ -f "$d/scene.py" ]] && render_one "$(basename "$d")"
  done
fi
