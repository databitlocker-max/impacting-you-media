set -e
c=$1; P=/home/claude/impacting-you-media/posts; L=/home/claude/impacting-you-media/story-reel/examples/case27_lockerbie
D=$(ffprobe -v error -show_entries format=duration -of csv=p=0 $P/impacting_you_case$c.mp4); E=$(python3 -c "print(round($D-0.6,3))")
ffmpeg -loglevel error -y -i $P/impacting_you_case$c.mp4 -i $L/ec_both.mp4 -i end_norm.wav -loop 1 -t 1 -framerate 30 -i final/impacting_you_case${c}_thumb.jpg -filter_complex \
"[0:v]trim=start=0.1:end=$E,setpts=PTS-STARTPTS,fps=30,format=yuv420p[a];[0:a]atrim=start=0.1:end=$E,asetpts=PTS-STARTPTS,aresample=48000,aformat=channel_layouts=stereo[aa];\
[1:v]scale=886:1574:flags=lanczos,pad=1080:1920:97:176:color=0x09090c,setsar=1,fps=30,format=yuv420p[e];[2:a]aformat=channel_layouts=stereo[ea];\
[a][aa][e][ea]concat=n=2:v=1:a=1[v0][ao];[3:v]scale=1080:1920,setsar=1[t];[v0][t]overlay=0:0:enable='lt(t,0.1)',format=yuv420p[v]" \
-map "[v]" -map "[ao]" -c:v libx264 -preset veryfast -crf 21 -profile:v high -pix_fmt yuv420p -c:a aac -b:a 192k -movflags +faststart final/impacting_you_case${c}_v5.mp4
echo $c done $(ffprobe -v error -show_entries format=duration -of csv=p=0 final/impacting_you_case${c}_v5.mp4) $(du -m final/impacting_you_case${c}_v5.mp4|cut -f1)MB
