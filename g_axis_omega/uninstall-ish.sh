#!/bin/sh
set -eu
umask 077
printf '%s\n' '移除已辨識的 G-ONLINE 啟動器及 current 連結；保留資料庫、設定、版本備份及所有舊資料。輸入 UNINSTALL：'
IFS= read -r answer
[ "$answer" = UNINSTALL ] || { echo "Cancelled."; exit 0; }
root="$HOME/.g-online"
[ -d "$root" ] && [ ! -L "$root" ] && [ -L "$root/current" ] || exit 1
mkdir "$root/install.lock" || exit 1
trap 'rmdir "$root/install.lock"' EXIT
trap 'exit 1' HUP INT TERM
[ -f "$root/current/.manifest-pin" ] && [ ! -L "$root/current/.manifest-pin" ] || exit 1
(cd "$root/current";printf '%s  SHA256SUMS\n' "$(cat .manifest-pin)"|sha256sum -c -;sha256sum -c SHA256SUMS)
[ -f "$HOME/G" ] && [ ! -L "$HOME/G" ] && cmp -s "$HOME/G" "$root/current/G" || { echo "Existing launcher not recognized; no removal." >&2; exit 1; }
rm "$HOME/G"
rm "$root/current"
echo "G-ONLINE launcher uninstalled. No old offline fallback; memory, settings and releases preserved."
