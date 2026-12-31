#!/bin/sh
set -eu
printf '%s\n' '移除 G 啟動器及已安裝版本指標，保留 SQLite 與版本備份。輸入 UNINSTALL 確認：'
IFS= read -r answer
[ "$answer" = UNINSTALL ] || { echo "Cancelled."; exit 0; }
base="$HOME/.g-akasha"
[ -d "$base" ] && [ ! -L "$base" ] || exit 1
mkdir "$base/install.lock" || exit 1
trap 'rmdir "$base/install.lock"' EXIT HUP INT TERM
if [ -e "$HOME/G" ] || [ -L "$HOME/G" ]; then
    [ ! -L "$HOME/G" ] && [ -f "$base/current/G" ] && cmp -s "$HOME/G" "$base/current/G" || { echo "Existing launcher not recognized; no removal." >&2; exit 1; }
    rm "$HOME/G"
fi
for p in current previous; do
    if [ -L "$base/$p" ]; then rm "$base/$p"; fi
done
echo "Uninstalled launcher. Private memory and release cache preserved in ~/.g-akasha."
