#!/usr/bin/env bash
set -euo pipefail

INSTALL_PLUGIN=0
PYTHON_BIN="${PYTHON_BIN:-python3}"

for arg in "$@"; do
  case "$arg" in
    --install-plugin) INSTALL_PLUGIN=1 ;;
    *) echo "Unknown option: $arg (supported: --install-plugin)" >&2; exit 1 ;;
  esac
done

SCRIPT_DIR="$(cd "$(dirname "${BASH_SOURCE[0]}")" && pwd)"
REPO_ROOT="$(cd "$SCRIPT_DIR/.." && pwd)"
VENV_DIR="$REPO_ROOT/.venv"
VENV_PY="$VENV_DIR/bin/python"

echo "=== Antigravity Flow + HyperFrames E-Com Setup (macOS / Linux) ==="

echo ""
echo "[1/4] Checking core dependencies..."
for cmd in node ffmpeg "$PYTHON_BIN"; do
  if command -v "$cmd" >/dev/null 2>&1; then
    VER="$("$cmd" --version 2>&1 | head -n 1 || true)"
    echo "  [OK] $cmd: $VER"
  else
    echo "  [MISSING] $cmd not found on PATH."
  fi
done

echo ""
echo "[2/4] Setting up Python virtual environment (.venv)..."
if [ ! -x "$VENV_PY" ]; then
  "$PYTHON_BIN" -m venv "$VENV_DIR"
fi
"$VENV_PY" -m pip install --upgrade pip >/dev/null
"$VENV_PY" -m pip install -r "$REPO_ROOT/requirements.txt"
echo "  [OK] Python venv ready: $VENV_PY"

echo ""
echo "[3/4] Checking Antigravity companions and CJK font..."
FLOW_PLUGIN="$HOME/.gemini/config/plugins/antigravity-flow"
if [ -d "$FLOW_PLUGIN" ]; then
  echo "  [OK] antigravity-flow plugin found."
else
  echo "  [INFO] antigravity-flow plugin not found at $FLOW_PLUGIN"
  echo "         Install from: https://github.com/WeZZard/antigravity-flow"
fi

if [ -f "$HOME/Library/Fonts/NotoSansSC-VF.ttf" ] || [ -f "/Library/Fonts/NotoSansSC-VF.ttf" ] || [ -f "/usr/share/fonts/opentype/noto/NotoSansCJK-Regular.ttc" ]; then
  echo "  [OK] Noto Sans CJK font detected."
else
  echo "  [INFO] NotoSansSC-VF.ttf not detected in standard font paths."
  echo "         Download from: https://fonts.google.com/noto/specimen/Noto+Sans+SC"
  echo "         Or set env AGY_ECOM_FONT=/path/to/your-cjk-font.ttf"
fi

if [ "$INSTALL_PLUGIN" -eq 1 ]; then
  echo ""
  echo "[4/4] Installing plugin into Antigravity global plugins..."
  STANDALONE_SKILL="$HOME/.gemini/config/skills/antigravity-flow-hyperframes-ecom"
  if [ -d "$STANDALONE_SKILL" ]; then
    echo "  [WARN] Existing standalone skill detected at: $STANDALONE_SKILL"
    echo "         Remove or archive it to avoid duplicate skill discovery."
  fi
  TARGET_DIR="$HOME/.gemini/config/plugins/antigravity-flow-hyperframes-ecom"
  mkdir -p "$TARGET_DIR"
  cp -f "$REPO_ROOT/plugin.json" "$TARGET_DIR/"
  cp -f "$REPO_ROOT/README.md" "$TARGET_DIR/"
  cp -R "$REPO_ROOT/assets" "$TARGET_DIR/"
  cp -R "$REPO_ROOT/skills" "$TARGET_DIR/"
  echo "  [OK] Plugin installed at: $TARGET_DIR"
  echo "  [TIP] Add to your shell rc: export AGY_ECOM_PYTHON=\"$VENV_PY\""
else
  echo ""
  echo "[4/4] Skipped plugin copy (pass --install-plugin to install into ~/.gemini/config/plugins/)."
  echo "  [TIP] Add to your shell rc: export AGY_ECOM_PYTHON=\"$VENV_PY\""
fi
