#!/usr/bin/env bash
# PartyGrid Android LAN setup. Runs only on Termux; no root required.
set -euo pipefail
umask 077
if [[ -z "${PREFIX:-}" ]] || ! command -v pkg >/dev/null; then
  echo "Open Termux and run this file with bash."; exit 1
fi
base="$HOME/.local/share/partygrid-lan"
repo="$base/repo"
url="https://github.com/Samandar962571/partygrid.git"
bin="$PREFIX/bin/partygrid"
if [[ -e "$bin" ]] && ! grep -q 'PartyGrid LAN managed launcher' "$bin"; then
  echo "A different partygrid command already exists. Setup will not overwrite it."
  exit 1
fi
missing=()
command -v git >/dev/null || missing+=(git)
command -v python >/dev/null || missing+=(python)
if (( ${#missing[@]} )); then
  pkg update -y
  pkg install -y "${missing[@]}"
fi
mkdir -p "$base"
if [[ ! -e "$repo" ]]; then
  git clone --depth 1 --branch main "$url" "$repo"
else
  [[ "$(git -C "$repo" remote get-url origin)" = "$url" ]] || {
    echo "Unexpected repository found. No files changed."; exit 1;
  }
fi
[[ -f "$repo/server.py" && -f "$repo/src/partygrid/lan_server.py" ]] || {
  echo "PartyGrid files missing. Setup stopped."; exit 1;
}
# The canonical launcher is maintained alongside the game in the repository.
if [[ ! -f "$repo/installers/launcher.py" ]]; then
  if [[ -f "$base/server.json" ]]; then
    echo "Stop the old server first using partygrid stop, then rerun setup."; exit 1
  fi
  git -C "$repo" pull --ff-only origin main
fi
[[ -f "$repo/installers/launcher.py" ]] || { echo "Installer files not yet published."; exit 1; }
cp "$repo/installers/launcher.py" "$base/launcher.py"
# Install in Termux's actual command path. This replaces only our launcher.
{
  printf '#!%s/bin/bash\n' "$PREFIX"
  printf '%s\n' '# PartyGrid LAN managed launcher' 'exec python "$HOME/.local/share/partygrid-lan/launcher.py" "$@"'
} > "$bin"
chmod 700 "$bin"
# Remove only the exact earlier alias we suggested; preserve other shell settings.
python - <<'PY'
from pathlib import Path
p = Path.home() / ".bashrc"
old = "alias partygrid='cd ~/partygrid-v10-package/partygrid-v10-review && python server.py'"
if p.is_file() and not p.is_symlink():
    lines = p.read_text().splitlines(keepends=True)
    result = [line for line in lines if line.rstrip("\r\n") != old]
    if result != lines:
        p.write_text("".join(result))
PY
echo "Setup complete! In a new Termux session, type: partygrid"
echo "Same command again = stop. Optional: partygrid status / partygrid update"
