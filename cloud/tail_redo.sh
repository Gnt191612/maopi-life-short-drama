#!/bin/bash
# 口型同步全部做完后：重拍 s07_00_0054（越轴）和 s08_01_1461（多出一屋子学生），再补做 1461 的口型（11-29）
OUT=/root/v11_out; S=/root/v11_upload/scripts; PACK=/root/v11cloud/cloud_pack; PYC=/root/miniconda3/envs/comfyui/bin/python
while [ ! -f $OUT/DONE_FULL ]; do sleep 30; done
echo "$(date +%T) 开始补拍" >> $OUT/tail_redo.log
for t in s07_00_0054 s08_01_1461; do mv $OUT/fun/$t.mp4 $OUT/old_trial/${t}_pre_tail.mp4 2>/dev/null; done
cd $S && $PYC video_h3.py $PACK --res 1344x768 --out $OUT/fun --hybrid --approved $OUT/kf_ok.txt --only s07_00_0054,s08_01_1461 >> $OUT/tail_redo.log 2>&1
ls $OUT/lips | grep s08_01_1461 | while read f; do mv $OUT/lips/$f $OUT/old_trial/lips_$f; done
curl -s -X POST http://127.0.0.1:8188/free -H 'Content-Type: application/json' -d '{"unload_models":true,"free_memory":true}' >/dev/null; sleep 5
bash $S/lipsync.sh run $PACK s08_01_1461 >> $OUT/tail_redo.log 2>&1
echo "$(date +%T) 补拍完成" >> $OUT/tail_redo.log
touch $OUT/DONE_TAIL
