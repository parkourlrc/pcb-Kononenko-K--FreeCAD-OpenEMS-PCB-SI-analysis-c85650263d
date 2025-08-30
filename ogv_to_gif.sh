#!/bin/sh

# Example usage:
#     $ ./ogv_to_gif.sh input.ogv output.gif 20 640
if [ "$#" -ne 4 ]; then
  echo "Usage: $0 <input_file> <output_file> <duration_in_seconds> <resolution_x>"
  exit 1
fi

input_file="$1"
output_file="$2"
duration="$3"
resolution_x="$4"

ffmpeg -i "$input_file" -t "$duration" -filter_complex "[0:v]fps=15,scale=${resolution_x}:-1:flags=lanczos,split[s0][s1];[s0]palettegen=max_colors=128[p];[s1][p]paletteuse=dither=bayer" "$output_file"

