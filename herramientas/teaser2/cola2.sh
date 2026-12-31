#!/bin/bash
cd /home/claude/t2
[ $(ls FH | grep -c png) -lt 288 ] && python3 fin2.py h 1 12 /home/claude/t2/FH >> H.log 2>&1
python3 rueda2.py h 1536 4 1 H d3b >> H.log 2>&1
for n in d3c d3d d3e z1; do python3 rueda2.py h 1536 3 1 H $n >> H.log 2>&1; done
echo TODO-H >> H.log
for n in h1 v1 d2c d2d r1 c1 k1 a1 d2a d2b d3a d3b d3c d3d d3e z1; do python3 rueda2.py v 720 3 1 V $n >> V.log 2>&1; done
python3 fin2.py v 1 12 /home/claude/t2/FV >> V.log 2>&1
echo TODO-V >> V.log
