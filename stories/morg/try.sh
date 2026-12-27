#!/bin/bash
# try.sh <out> <width> <samples> <step> shots... : drafts, sheet at <out>.jpg
O=$1 W=$2 S=$3 K=$4; shift 4; bash ../kit/draft.sh $W $S $O $K "$@"; python3 ../kit/look.py $O $O.jpg 6 "$@"
