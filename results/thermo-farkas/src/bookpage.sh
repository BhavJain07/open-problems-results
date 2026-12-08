#!/bin/sh
# usage: bookpage.sh PDF PAGE OUTPNG  -- render a scanned JANAF page, rotate, crop the table
set -e
d=$(mktemp -d)
pdftoppm -f $2 -l $2 -r 200 -png "$1" $d/p
f=$(ls $d/p*.png)
sips -r 90 $f --out $d/r.png >/dev/null
w=$(sips -g pixelWidth $d/r.png | awk '/pixelWidth/{print $2}')
h=$(sips -g pixelHeight $d/r.png | awk '/pixelHeight/{print $2}')
cw=$((w*54/100)); ch=$((h*62/100))
sips -c $ch $cw --cropOffset 0 $((w-cw)) $d/r.png --out "$3" >/dev/null
rm -rf $d
