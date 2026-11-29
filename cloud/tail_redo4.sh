#!/bin/bash
# 第四步（11-29，用户充值 5 元）：等第三步（DONE_ALL），用「镜头基本不动」的新提示词再拍 s08_01_1461（上一版镜头自己往后拉、露出一屋子学生），补口型，写 DONE_ALL2
OUT=/root/v11_out; S=/root/v11_upload/scripts; PACK=/root/v11cloud/cloud_pack; PYC=/root/miniconda3/envs/comfyui/bin/python
while [ ! -f $OUT/DONE_ALL ]; do sleep 30; done
echo "$(date +%T) 重拍 1461" >> $OUT/tail_redo4.log
mv $OUT/fun/s08_01_1461.mp4 $OUT/old_trial/s08_01_1461_v2.mp4 2>/dev/null
mv $OUT/lips/s08_01_1461.mp4 $OUT/old_trial/lips_s08_01_1461_v2.mp4 2>/dev/null
cd $S && $PYC video_h3.py $PACK --res 1344x768 --out $OUT/fun --hybrid --approved $OUT/kf_ok.txt --only s08_01_1461 >> $OUT/tail_redo4.log 2>&1
curl -s -X POST http://127.0.0.1:8188/free -H 'Content-Type: application/json' -d '{"unload_models":true,"free_memory":true}' >/dev/null; sleep 5
bash $S/lipsync.sh run $PACK s08_01_1461 >> $OUT/tail_redo4.log 2>&1
echo "$(date +%T) 完成" >> $OUT/tail_redo4.log
touch $OUT/DONE_ALL2
