#!/bin/bash
# mkclip.sh name master.mp4  -> /tmp/gifs/action-name.{mp4,gif,jpg} (+ chk sheet)
n=$1; m=$2; cd /tmp/gifs
ffmpeg -v error -y -i "$m" -vf "scale=960:-2" -c:v libx264 -crf 24 -preset slow -pix_fmt yuv420p -movflags +faststart action-$n.mp4
ffmpeg -v error -y -i "$m" -vf "fps=20,scale=540:-1:flags=lanczos,palettegen=stats_mode=diff" pal-$n.png
ffmpeg -v error -y -i "$m" -i pal-$n.png -lavfi "fps=20,scale=540:-1:flags=lanczos[x];[x][1:v]paletteuse=dither=sierra2_4a" action-$n.gif
ffmpeg -v error -y -sseof -0.2 -i "$m" -frames:v 1 -vf "scale=960:-2" -q:v 3 action-$n.jpg
ffmpeg -v error -y -i action-$n.mp4 -vf "fps=2,scale=320:-1,tile=4x4" chk-$n.jpg
ls -la action-$n.*
