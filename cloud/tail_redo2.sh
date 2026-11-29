#!/bin/bash
# 第二批补拍（11-29 用户：「你仔细看他的嘴」）：等 tail_redo.sh 做完（DONE_TAIL），重拍 s06_01_0260（Pika，前半段侧身时只出声不动嘴）、s03_01_0244（叹气闭嘴），0260 补口型；0244 不再用口型版
OUT=/root/v11_out; S=/root/v11_upload/scripts; PACK=/root/v11cloud/cloud_pack; PYC=/root/miniconda3/envs/comfyui/bin/python
while [ ! -f $OUT/DONE_TAIL ]; do sleep 30; done
echo "$(date +%T) 第二批开始" >> $OUT/tail_redo2.log
for t in s06_01_0260 s03_01_0244; do mv $OUT/fun/$t.mp4 $OUT/old_trial/${t}_mouth.mp4 2>/dev/null; mv $OUT/lips/$t.mp4 $OUT/old_trial/lips_${t}_mouth.mp4 2>/dev/null; done
cd $S && $PYC video_h3.py $PACK --res 1344x768 --out $OUT/fun --hybrid --approved $OUT/kf_ok.txt --only s06_01_0260,s03_01_0244 >> $OUT/tail_redo2.log 2>&1
curl -s -X POST http://127.0.0.1:8188/free -H 'Content-Type: application/json' -d '{"unload_models":true,"free_memory":true}' >/dev/null; sleep 5
bash $S/lipsync.sh run $PACK s06_01_0260 >> $OUT/tail_redo2.log 2>&1
echo "$(date +%T) 第二批完成" >> $OUT/tail_redo2.log
touch $OUT/DONE_TAIL2
