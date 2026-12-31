#!/bin/sh
# plays the parts of the first evening and a morning side by side:  sh tests/part.sh FOLDER [parts]     with STAGE=neon before it: the evening of the city
G="$HOME/Downloads/Godot_v4.8-stable_win64.exe/Godot_v4.8-stable_win64_console.exe"
OUT="$1"; shift
SCENE=res://game/game.tscn; [ "$STAGE" = neon ] && SCENE=res://neon/neon.tscn
[ $# -eq 0 ] && set -- land oswin comet day
for p in "$@"; do
	mkdir -p "$OUT/$p"
	( if [ "$p" = day ]; then a="--day=$OUT/day"; else a="--evening=$OUT/$p --from=$p"; fi
	timeout 100 "$G" --path "$(dirname "$0")/.." $SCENE -- $a > "$OUT/$p.txt" 2>&1; echo "=== $p: ended with $?"; grep -vE "^$|^Godot|^Vulkan" "$OUT/$p.txt" | head -40 ) &
done
wait
