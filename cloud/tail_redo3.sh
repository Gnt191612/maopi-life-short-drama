#!/bin/bash
# 第三步（11-29）：等第二批补拍完（DONE_TAIL2），离线模式重跑之前因网络失败的 13 个口型同步，全部完成后写 DONE_ALL
OUT=/root/v11_out; S=/root/v11_upload/scripts; PACK=/root/v11cloud/cloud_pack
while [ ! -f $OUT/DONE_TAIL2 ]; do sleep 30; done
MISS=""
for x in $(cat /root/v11_upload/voice_list.txt); do [ -f $OUT/lips/$x.mp4 ] || MISS="$MISS $x"; done
echo "$(date +%T) 补口型：$MISS" >> $OUT/tail_redo3.log
curl -s -X POST http://127.0.0.1:8188/free -H 'Content-Type: application/json' -d '{"unload_models":true,"free_memory":true}' >/dev/null; sleep 5
[ -n "$MISS" ] && bash $S/lipsync.sh run $PACK $MISS >> $OUT/tail_redo3.log 2>&1
echo "$(date +%T) 完成，口型版 $(ls $OUT/lips | wc -l) 个" >> $OUT/tail_redo3.log
touch $OUT/DONE_ALL
