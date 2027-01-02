#!/bin/sh
# (without a sound: whoever works at the computer should not hear it)
# plays the parts of the first evening and a morning side by side:  sh tests/part.sh FOLDER [parts]     with STAGE=neon before it: a beginning and a day in the city
G="$HOME/Downloads/Godot_v4.8-stable_win64.exe/Godot_v4.8-stable_win64_console.exe"
OUT="$1"; shift
SCENE=res://game/game.tscn; [ "$STAGE" = neon ] && SCENE=res://neon/neon.tscn
[ $# -eq 0 ] && if [ "$STAGE" = neon ]; then set -- start day shops house; else set -- land oswin comet day; fi
for p in "$@"; do
	mkdir -p "$OUT/$p"
	( if [ "$p" = day ] || [ "$p" = start ] || [ "$p" = shops ] || [ "$p" = house ] || [ "$p" = moment ] || [ "$p" = party ]; then a="--$p=$OUT/$p"; else a="--evening=$OUT/$p --from=$p"; fi
	timeout 100 "$G" --audio-driver Dummy --path "$(dirname "$0")/.." $SCENE -- $a > "$OUT/$p.txt" 2>&1; echo "=== $p: ended with $?"; grep -vE "^$|^Godot|^Vulkan" "$OUT/$p.txt" | head -40 ) &
done
wait
