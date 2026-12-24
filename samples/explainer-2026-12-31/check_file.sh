# Loudness and true peak of any finished file: read input_i and input_tp at the end of the output.
ffmpeg -hide_banner -nostats -i "$1" -vn -af loudnorm=print_format=json -f null -
