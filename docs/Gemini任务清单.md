# Gemini 重拍任务清单（由 cloud/gemini_pack.py 生成，勿手改；改 cloud/gemini_tasks.json 后重跑）

短剧《毛坯人生，精装朋友圈》要重拍 **25 个镜头，共 31 条视频**（长镜头按台词停顿拆成两三条）。

每张任务卡都已逐镜核对过以下内容：
- 白模动作和站位（谁在左、谁在右、做什么动作）；
- 定妆照；
- 前后镜头的连戏；
- 台词原文和真实配音时长。

素材包：`build/gemini_pack.zip`，每镜一个文件夹，文件编号如下。

| 文件 | 用途 |
|---|---|
| `01_当前首帧.png` | 现在用的写实首帧（大多数镜头的改图底图） |
| `02_当前尾帧.png` | 现在用的尾帧（有的话） |
| `03_白模首帧…png`、`04_白模尾帧.png` | 白模的构图和站位，是标准答案 |
| `05_白模动作参考.mp4` | 白模动作；工具支持参考视频时可以上传 |
| `06_当前成片的问题(4帧).jpg` | 现在成片里出错的样子（只看，不上传） |
| `07_前一镜末帧…jpg`、`08_后一镜首帧…jpg` | 连戏参考 |
| `定妆照/` | 出场角色的标准长相 |
| `任务卡.md` | 本镜的全部提示词和要求 |

## ⚠ 风险说明（和避坑清单第 1 条硬性规定的冲突）
避坑清单规定视频阶段只用「白模姿态/深度逐帧控制」的模型。11-26 那版用纯图生视频，全片动作飘忽、整片作废。Gemini 的视频模型也是图生视频，没有白模控制，这个风险由用户知情后决定承担。

提示词里已经做了这些降低风险的措施：
- 每条片段都很短（≤8 秒，多数 3～5 秒）；
- 运镜改成固定或小幅移动；
- 会移动的镜头配尾帧（第 74 条）；
- 写死人数（第 71 条：编辑常常「加人」）；
- 要求背景、衣着和首帧一致（第 59 条）；
- 画面里每个人都写清外形（第 60 条）；
- 不写「face clearly visible」（第 121 条）。

每条视频交回后，Claude 都会逐帧查跳变（seam_check）、换脸审查（swap_audit）、对口型（嘴型与音量相关系数），合格的才进成片。

## 省积分的流程（务必按顺序）
1. **先只做第 1 步（改首帧图），图片比视频便宜得多。**
   - 19 镜要重画首帧：首帧本身画错了，比如发型、体型、多出来的人、背景、连戏。
   - 6 镜标了「✅ 沿用」：首帧本身没问题，跳过这一步。
   - 所有改好的图一起交回，Claude 逐张验收：人脸相似度、人数、发型、衣着、眼镜、背景、左右站位。
2. **只有验收通过的图才做第 2 步（图生视频）**，每条先生成 1 次。
   - 如果平台有「快速 / Fast」档，建议先用它出一条，确认动作、人物、背景都对，再决定要不要用高质量档。
   - 不合格时，Claude 会写明哪一秒哪里错、提示词怎么改，再重试。
3. **视频长度和声音**
   - 每条生成 8 秒即可。比镜头短的部分 Claude 会裁掉；比镜头长的会在 1.2 倍以内慢放。
   - 视频里的声音会被替换成我们自己的配音，但**有台词的镜头必须让角色用普通话说出原句**，这样嘴型才对得上。
4. **分段镜头**（A/B、B1/B2）：后一段的首帧 = 前一段视频的最后一帧，按顺序生成。前一段不合格就不要做后一段。

## 通用规则（每条提示词都已包含，修改时不要删）
- 角色外形以定妆照为准，下面的英文角色描述一字不改地复用。
- **陈瑶永远戴细边金色圆框眼镜**（不是黑粗框，也不能中途摘掉）。
- **林晓明显偏胖**：短碎刘海、两侧短（不是厚锅盖头），不留胡子，深灰连帽卫衣。
- **周明远**：清瘦，蓬松刘海，橄榄绿粗针毛衣。
- 不出现字幕、文字、水印；不多人、不多手；不换衣服；镜头内不切换场景；背景不变形。
- 镜头运动按任务卡写的来。大幅运镜是之前出错的主因，宁可固定机位。

## 角色描述（英文，复用）
| 角色 | 描述 |
|---|---|
| 林晓 | `Lin Xiao, a Chinese male college student about 20, clearly overweight with a round full face and a soft double chin, short black hair with a short textured fringe and short sides (not a thick bowl cut), clean-shaven, no glasses, wearing a dark charcoal-grey hoodie and dark blue jeans` |
| 林晓（睡觉） | `Lin Xiao, a Chinese male college student about 20, clearly overweight with a round full face and a soft double chin, short black hair with a short textured fringe and short sides (slightly messy from sleep), clean-shaven, no glasses, wearing a plain dark grey T-shirt` |
| 周明远 | `Zhou Mingyuan, a slim Chinese male student about 21, messy fluffy black hair with bangs that do not cover his eyes, no glasses, wearing an olive-green chunky-knit crew-neck sweater and khaki cargo trousers` |
| 陈瑶 | `Chen Yao, a slim Chinese male student about 20, short neat black hair slightly parted (not a mushroom cut), always wearing thin gold round metal-framed glasses, white button-up shirt, black trousers` |
| 王老师 | `Teacher Wang, a Chinese man in his mid 40s, short black side-parted hair, light-blue dress shirt, navy tie, dark grey trousers` |
| 林母 | `Lin's mother, a Chinese woman in her late 40s, chin-length voluminous wavy black hair, red lipstick, black V-neck top` |
| 同学甲 | `a male classmate about 20, short black hair, slim, navy-blue T-shirt and blue jeans` |
| 同学乙 | `a female classmate about 20, long black hair in a low ponytail, beige cable-knit sweater` |

## 交回方式
文件放进一个文件夹，按任务卡里写的名字命名，例如：
- `s01_01_0054_kf.png`（首帧）
- `s04_00_0362_end.png`（尾帧）
- `s08_01_0288_kf_B.png`（B 段首帧）
- `s03_02_0001_A.mp4`、`s03_02_0001_B.mp4`（分段视频）

## 总览
| # | 优先级 | 首帧 | 镜头 | 成片位置 | 内容 | 长度 / 视频条数 |
|---|---|---|---|---|---|---|
| 1 | P1 | ✏️重画 | `s01_01_0001` | 0:02.5 | 开场：上铺熟睡的林晓，枕边手机不停亮 | 2.2 秒 / 1 条 |
| 2 | P1 | ✏️重画 | `s01_01_0054` | 0:04.7 | 林晓在床上拿手机：「漂亮，点赞破百了。」 | 5.0 秒 / 1 条 |
| 3 | P1 | ✏️重画 | `s03_02_0001` | 2:15.5 | 林母视频通话（口型必须对上，分 A/B 两段） | 10.4 秒 / 2 条 |
| 4 | P1 | ✏️重画 | `s04_00_0362` | 2:50.8 | 图书馆闭馆：门外叹气，转身坐到门前石阶 | 5.0 秒 / 1 条 |
| 5 | P1 | ✏️重画 | `s04_00_0589` | 3:00.3 | 石阶上打字：「周末图书馆沉浸式学习八小时，充实！」 | 4.1 秒 / 1 条 |
| 6 | P1 | ✏️重画 | `s05_01_0001` | 3:06.6 | 食堂：林晓边排队边刷手机，身后是周明远 | 2.8 秒 / 1 条 |
| 7 | P1 | ✅沿用 | `s07_06_0848` | 6:21.7 | 夜晚跑道：周明远走前几步，回头说「朋友圈就是个橱窗」 | 5.8 秒 / 1 条 |
| 8 | P1 | ✏️重画 | `s08_01_0001` | 6:29.6 | 心理活动室全景：王老师开场讲话（台词 8.6 秒，分 A/B 两段） | 9.4 秒 / 2 条 |
| 9 | P1 | ✏️重画 | `s08_01_2274` | 8:04.3 | 林晓起身：「那……我也说一个。」 | 6.5 秒 / 1 条 |
| 10 | P1 | ✏️重画 | `s09_01_1019` | 9:08.1 | 给妈妈打电话：「妈，跟你说个事儿……我这学期，挂了一门课。」 | 5.1 秒 / 1 条 |
| 11 | P2 | ✏️重画 | `s06_01_0178` | 3:55.9 | 宿舍黄昏：陈瑶给趴在桌上的林晓放一杯水 | 3.4 秒 / 1 条 |
| 12 | P2 | ✏️重画 | `s06_01_0260` | 3:59.3 | 宿舍黄昏：陈瑶走过来拉椅子坐下安慰「别看了……」 | 7.8 秒 / 1 条 |
| 13 | P2 | ✏️重画 | `s06_01_0446` | 4:07.0 | 宿舍：林晓抬头哭诉「陈瑶，你不懂……」 | 7.5 秒 / 1 条 |
| 14 | P2 | ✏️重画 | `s06_01_0790` | 4:21.4 | 宿舍：陈瑶从凳子上站起，伸手搭在捂脸的林晓肩上 | 4.5 秒 / 1 条 |
| 15 | P2 | ✏️重画 | `s08_01_0226` | 6:39.0 | 三人坐成一排沉默 | 2.6 秒 / 1 条 |
| 16 | P2 | ✏️重画 | `s08_01_0288` | 6:41.6 | 王老师坐下讲体检经历（18.6 秒：A1 + A2 + B1 + B2 四段） | 18.6 秒 / 4 条 |
| 17 | P2 | ✅沿用 | `s09_01_0442` | 8:44.1 | 宿舍夜：林晓翻过手机，惊讶地看向另一张床 | 4.4 秒 / 1 条 |
| 18 | P3 | ✅沿用 | `s01_01_0676` | 0:30.6 | 林晓在门边匆忙刷牙 | 3.4 秒 / 1 条 |
| 19 | P3 | ✅沿用 | `s02_01_0606` | 1:34.2 | 图书馆：林晓走到窗边蹲下，举手机拍桌面「把纸抽拿走」 | 4.0 秒 / 1 条 |
| 20 | P3 | ✅沿用 | `s02_01_0852` | 1:44.5 | 图书馆：林晓蹲在桌边小声问陈瑶 | 7.0 秒 / 1 条 |
| 21 | P3 | ✅沿用 | `s02_01_1116` | 1:55.5 | 图书馆：林晓反复拿起手机刷新 | 3.6 秒 / 1 条 |
| 22 | P3 | ✏️重画 | `s05_01_0727` | 3:36.9 | 食堂：林晓低头快步走向右侧的门 | 9.4 秒 / 1 条 |
| 23 | P3 | ✏️重画 | `s08_01_0735` | 7:00.2 | 三人坐成一排一起笑（同学甲乙在画外笑） | 3.1 秒 / 1 条 |
| 24 | P3 | ✏️重画 | `s09_01_0685` | 8:54.2 | 宿舍夜：林晓看着手机评论红着眼睛笑（0.9 秒） | 0.9 秒 / 1 条 |
| 25 | P3 | ✏️重画 | `s10_00_0860` | 9:49.0 | 片尾：三人勾肩搭背走远（10.7 秒，分 A/B 两段） | 10.7 秒 / 2 条 |

## 待定（本地换脸后再判断）
- `s01_01_0411`：0:19 林晓爬下梯子（用户：「脸一直在飘」）。转身镜头，正脸只露约 1 秒；本轮换脸审查不合格（换上的脸认不出）。等侧脸还原和新成片复核：仍飘/认不出就加入
- `s02_01_0221`：1:18 图书馆穿过阅览室（用户：「人脸渲染失败」）。生成时脸就糊，换脸找不到脸。新成片复核仍糊就加入（跟拍 44.7，要配尾帧）
- `s03_01_0001`：2:01 躺床举手机（用户：「这个林晓我不认识」）。仰躺、脸朝上，换脸审查无可验正脸。新成片复核仍不像就加入
- `s03_01_0152`：2:07 同上
- `s03_01_0181`：2:08 躺床看到通知坐起来（用户：「人脸替换失败」）。本轮审查不合格（55% 达标）。等新成片复核
- `s03_01_0244`：2:11 书桌前叹气、接视频电话（用户：「只成功了一帧，同时人脸抽动」）。侧脸为主，侧脸还原后看还抽不抽
- `s05_01_0440`：3:24 同学甲端餐盘走来（用户：「脸部模糊」）。本轮审查不合格（相似度 0.39）。新成片复核仍糊就加入（跟拍 35.5，要配尾帧）
- `s01_01_0577`：0:26 陈瑶在远处书桌前（用户：「这段换脸也是失败的」）。人小，发型普查疑似没戴眼镜。多人镜头正在用新规则重换，复核后决定
- `s02_01_0701`：1:38 陈瑶抬头看窗边（修改清单第 8 条后半：背景书架、地面和上一镜 0606 对不上）。0606 重拍后再对比，接不上再加入
- `s10_00_0001`：9:14 草坪远景三人（用户：「人物形象出现严重问题」）。等换脸审查
- `s10_00_0502`：9:35 三人自拍合影（用户：「人物形象出现严重不符」）。等换脸审查
- `s04_00_0001`：2:37 图书馆外广场远景（用户：「这个认不出是林晓」）。人太小，可选（机位推近重拍）


## 逐镜头任务卡

### 1. `s01_01_0001`　开场：上铺熟睡的林晓，枕边手机不停亮　（优先级 P1）

- **首帧处理**：✏️ 先做第 1 步改图，交 Claude 验收后再做视频
- **成片位置**：0:02.5 起，**53 帧 = 2.2 秒**（24fps）；生成 1 条视频
- **用户原话**：「第1-2秒，为什么床上有林晓床下有林晓，而且这个林晓我不认识」
- **问题**：画面里出现两个林晓（床上一个、床下一个），长相也不像定稿。
- **画面人数**：只有林晓 1 人（只露出头和肩）
- **镜头运动**：固定（轻微手持感）
- **必须保持**：全程只有 1 个人，一直躺着
- **衔接下一镜**：下一镜 s01_01_0054 林晓在同一张上铺半坐起身拿手机，结尾必须还躺在床上

**第 1 步　改首帧图**：以白模首帧为构图参考：上铺床边的墙，枕边立着一部亮屏手机，林晓的后脑和肩膀在画面右下角（他侧躺着睡，背对镜头）。床下、画面其他地方都不能有人。

首帧 — 上传顺序（提示词里的 image 1、image 2… 按这个顺序）：image 1 = `03_白模首帧(构图和站位参考).png`；image 2 = `定妆照/林晓_lin.jpg`

```text
Create a photorealistic close-up following the composition of image 1 (grey 3D layout): the wall beside a top bunk in a Chinese university dorm in the morning; a smartphone standing beside the pillow with its screen glowing; in the lower right corner the back of the head and shoulder of Lin Xiao (a Chinese male college student about 20, clearly overweight with a round full face and a soft double chin, short black hair with a short textured fringe and short sides (slightly messy from sleep), clean-shaven, no glasses, wearing a plain dark grey T-shirt), lying asleep on his side facing away from the camera, under a light blanket. Use image 2 only for his hair and build. Only ONE person in the whole image, nobody below the bed. Soft morning sunlight through curtains.
People: exactly 1 person in the image; do not add anyone - only edit or replace the existing people.
Style: Photorealistic live-action film, shot on a cinema camera, natural lighting, realistic skin texture, contemporary Chinese university, 2020s. 16:9, at least 1344x768.
Avoid: subtitles, captions, any on-screen text, watermark, logo, extra people, a duplicate of any character, extra hands or limbs, characters swapping clothes or positions, hairstyle changes, glasses appearing or disappearing, sudden scene change, cuts, morphing background.
```
交回：`s01_01_0001_kf.png`


**第 2 步　图生视频**（2.2 秒有效，生成 8 秒即可）：首帧 = 第 1 步验收通过的图（`s01_01_0001_kf.png`）

```text
Shot: static close-up with very subtle handheld breathing.
Action: the phone screen beside the pillow lights up again and again with notifications; the sleeping young man frowns slightly and stirs, but stays lying down facing away, eyes closed.
Setting: top bunk in a Chinese university dorm, soft morning sunlight through the curtains.
Audio: quiet room tone and soft notification buzzes.
Timing: everything above happens within the first 2.2 seconds; after that the people stay natural and still until the end.
People: exactly 1 person throughout; nobody enters or leaves the frame.
Consistency: the location, lighting and everyone's hair, glasses and clothes stay exactly as in the first frame.
Style: Photorealistic live-action film, shot on a cinema camera, natural lighting, realistic skin texture, contemporary Chinese university, 2020s. 16:9, 24 fps.
Avoid: subtitles, captions, any on-screen text, watermark, logo, extra people, a duplicate of any character, extra hands or limbs, characters swapping clothes or positions, hairstyle changes, glasses appearing or disappearing, sudden scene change, cuts, morphing background.
```
交回：`s01_01_0001.mp4`

---

### 2. `s01_01_0054`　林晓在床上拿手机：「漂亮，点赞破百了。」　（优先级 P1）

- **首帧处理**：✏️ 先做第 1 步改图，交 Claude 验收后再做视频
- **成片位置**：0:04.7 起，**120 帧 = 5.0 秒**（24fps）；生成 1 条视频
- **用户原话**：「刚才林晓还在床上，怎么说「点赞破百了」的时候就变成在地上站着了？」
- **问题**：首帧把林晓画成站在床边的地上（应该在上铺床上）。
- **画面人数**：只有林晓 1 人
- **镜头运动**：固定
- **必须保持**：一直在床上；被子、床栏与上一镜一致
- **衔接上一镜**：接上一镜 s01_01_0001 的同一张上铺（素材包 07_前一镜末帧）

**第 1 步　改首帧图**：以当前首帧为底图，把林晓改成在上铺床上半坐起身（腿上盖着被子，背靠墙，床栏在画面里），穿深灰 T 恤；长相、体型按定妆照。背景是同一间宿舍的上铺。

首帧 — 上传顺序（提示词里的 image 1、image 2… 按这个顺序）：image 1 = `01_当前首帧.png`；image 2 = `定妆照/林晓_lin.jpg`

```text
Edit image 1. Keep the dorm room, camera angle and morning light. Change: the young man is now IN BED on the top bunk, half sitting up with a blanket over his legs, leaning against the wall, bed rail visible in the foreground; he is Lin Xiao (a Chinese male college student about 20, clearly overweight with a round full face and a soft double chin, short black hair with a short textured fringe and short sides (slightly messy from sleep), clean-shaven, no glasses, wearing a plain dark grey T-shirt), matching image 2 for face, hair and build. He is not standing on the floor. Only one person.
People: exactly 1 person in the image; do not add anyone - only edit or replace the existing people.
Style: Photorealistic live-action film, shot on a cinema camera, natural lighting, realistic skin texture, contemporary Chinese university, 2020s. 16:9, at least 1344x768.
Avoid: subtitles, captions, any on-screen text, watermark, logo, extra people, a duplicate of any character, extra hands or limbs, characters swapping clothes or positions, hairstyle changes, glasses appearing or disappearing, sudden scene change, cuts, morphing background.
```
交回：`s01_01_0054_kf.png`


**第 2 步　图生视频**（5.0 秒有效，生成 8 秒即可）：首帧 = 第 1 步验收通过的图（`s01_01_0054_kf.png`）

```text
Shot: static medium close-up beside the top bunk.
Action: still sitting up in bed, the young man picks up the glowing phone and brings it close to his face, squints at the screen; at about 2.8s his eyes light up and he grins smugly.
Dialogue: at about 2.8s he says quietly in Mandarin: "漂亮，点赞破百了。" then swipes up with his thumb. He never gets out of bed.
Setting: Chinese university dorm, morning sunlight.
Audio: his quiet voice, room tone.
Timing: everything above happens within the first 5.0 seconds; after that the people stay natural and still until the end.
People: exactly 1 person throughout; nobody enters or leaves the frame.
Consistency: the location, lighting and everyone's hair, glasses and clothes stay exactly as in the first frame.
Style: Photorealistic live-action film, shot on a cinema camera, natural lighting, realistic skin texture, contemporary Chinese university, 2020s. 16:9, 24 fps.
Avoid: subtitles, captions, any on-screen text, watermark, logo, extra people, a duplicate of any character, extra hands or limbs, characters swapping clothes or positions, hairstyle changes, glasses appearing or disappearing, sudden scene change, cuts, morphing background.
```
交回：`s01_01_0054.mp4`

---

### 3. `s03_02_0001`　林母视频通话（口型必须对上，分 A/B 两段）　（优先级 P1）

- **首帧处理**：✏️ 先做第 1 步改图，交 Claude 验收后再做视频
- **成片位置**：2:15.5 起，**250 帧 = 10.4 秒**（24fps）；生成 2 条视频（A、B）
- **用户原话**：「这段口型对不上；口型那段不允许改成画外音，必须由角色亲口说出来」
- **问题**：原片林母侧脸、手机挡脸，嘴型和配音对不上；后半段背景换成另一个客厅。造型（卷发、黑 V 领）是对的，要保留——她在 s09_02_0001 也是这个造型。
- **画面人数**：只有林母 1 人
- **镜头运动**：前置摄像头视角，轻微手持
- **必须保持**：全程正脸、嘴巴可见；背景不换
- **分段衔接**：B 段首帧 = A 段视频的最后一帧
- **口型**：两句台词都要她用普通话亲口说。Claude 会把我们的配音对齐到视频里的说话节奏，并量嘴型与音量的相关系数（>0.4 才收）。

**第 1 步　改首帧图**：重画首帧：视频通话画面（手机前置摄像头视角），林母正脸看镜头、胸部以上，画面里看不到手机；背景是家里客厅（沙发、全家福、绿植），白天。造型和片中其他镜头一致（s09_02 她也出场）：齐下巴的蓬松卷发、红唇、黑色 V 领上衣；五官按定妆照。

首帧 — 上传顺序（提示词里的 image 1、image 2… 按这个顺序）：image 1 = `01_当前首帧.png`；image 2 = `定妆照/林母_mom.jpg`

```text
Use image 1 only as the reference for her hairstyle, clothes and the living room; create a NEW front-camera video-call frame: Lin's mother (a Chinese woman in her late 40s, chin-length voluminous wavy black hair, red lipstick, black V-neck top) looks straight into the camera with a warm smile, framed from the chest up, softly and evenly lit; behind her the same modest family living room in daytime (sofa, framed family photo, potted plant). The phone itself is not visible and nothing covers her face. Use image 2 for her face.
People: exactly 1 person in the image; do not add anyone - only edit or replace the existing people.
Style: Photorealistic live-action film, shot on a cinema camera, natural lighting, realistic skin texture, contemporary Chinese university, 2020s. 16:9, at least 1344x768.
Avoid: subtitles, captions, any on-screen text, watermark, logo, extra people, a duplicate of any character, extra hands or limbs, characters swapping clothes or positions, hairstyle changes, glasses appearing or disappearing, sudden scene change, cuts, morphing background.
```
交回：`s03_02_0001_kf.png`


**第 2 步　图生视频 · A 段**（7.4 秒有效，生成 8 秒即可）：首帧 = 第 1 步验收通过的图（`s03_02_0001_kf.png`）

```text
Shot: front-camera video-call view with slight natural handheld movement; she faces the camera the whole time, mouth clearly visible.
Dialogue: from about 0.3s she talks warmly and happily in Mandarin: "晓晓啊，你小姨天天刷到你朋友圈，说你泡图书馆、生活又精致，让我们多跟你学学呢。"
Setting: the same living room behind her, unchanged.
Audio: her voice only.
Timing: everything above happens within the first 7.4 seconds; after that the people stay natural and still until the end.
People: exactly 1 person throughout; nobody enters or leaves the frame.
Consistency: the location, lighting and everyone's hair, glasses and clothes stay exactly as in the first frame.
Style: Photorealistic live-action film, shot on a cinema camera, natural lighting, realistic skin texture, contemporary Chinese university, 2020s. 16:9, 24 fps.
Avoid: subtitles, captions, any on-screen text, watermark, logo, extra people, a duplicate of any character, extra hands or limbs, characters swapping clothes or positions, hairstyle changes, glasses appearing or disappearing, sudden scene change, cuts, morphing background.
```
交回：`s03_02_0001_A.mp4`

**第 2 步　图生视频 · B 段**（3.0 秒有效，生成 8 秒即可）：首帧 = 上一段视频的最后一帧

```text
Shot: continue exactly from the first frame (same framing, same living room).
Dialogue: after a short pause she asks casually in Mandarin, looking into the camera: "对了，期末成绩出来了没？" then waits for the answer with a gentle smile.
Audio: her voice only.
Timing: everything above happens within the first 3.0 seconds; after that the people stay natural and still until the end.
People: exactly 1 person throughout; nobody enters or leaves the frame.
Consistency: the location, lighting and everyone's hair, glasses and clothes stay exactly as in the first frame.
Style: Photorealistic live-action film, shot on a cinema camera, natural lighting, realistic skin texture, contemporary Chinese university, 2020s. 16:9, 24 fps.
Avoid: subtitles, captions, any on-screen text, watermark, logo, extra people, a duplicate of any character, extra hands or limbs, characters swapping clothes or positions, hairstyle changes, glasses appearing or disappearing, sudden scene change, cuts, morphing background.
```
交回：`s03_02_0001_B.mp4`

---

### 4. `s04_00_0362`　图书馆闭馆：门外叹气，转身坐到门前石阶　（优先级 P1）

- **首帧处理**：✏️ 先做第 1 步改图，交 Claude 验收后再做视频
- **成片位置**：2:50.8 起，**119 帧 = 5.0 秒**（24fps）；生成 1 条视频
- **用户原话**：「图书馆闭馆了怎么又进室内落座了？」
- **问题**：首帧（门外）是对的，但尾帧画成了室内，视频被拉进室内。首帧沿用当前首帧，只需重画尾帧。
- **画面人数**：只有林晓 1 人
- **镜头运动**：缓慢横摇跟随
- **必须保持**：全程室外；门始终关着
- **衔接下一镜**：下一镜 s04_00_0589 是他坐在石阶上打字的特写，背景要接上（室外、身后是图书馆外墙）

**第 1 步　改首帧图**：首帧沿用 01_当前首帧.png（门外，背影），不用改。只需新画尾帧（见下）。

尾帧（另出一张） — 上传顺序（提示词里的 image 1、image 2… 按这个顺序）：image 1 = `01_当前首帧.png`；image 2 = `定妆照/林晓_lin.jpg`

```text
Edit image 1 (the current first frame) into the END of the same scene, keeping it OUTDOORS: Lin Xiao (a Chinese male college student about 20, clearly overweight with a round full face and a soft double chin, short black hair with a short textured fringe and short sides (not a thick bowl cut), clean-shaven, no glasses, wearing a dark charcoal-grey hoodie and dark blue jeans) now sits on the outdoor stone steps in front of the closed glass library doors, taking out his phone; behind him the library's outer wall and building windows in afternoon sunlight. Match image 2 for his face, hair and build.
People: exactly 1 person in the image; do not add anyone - only edit or replace the existing people.
Style: Photorealistic live-action film, shot on a cinema camera, natural lighting, realistic skin texture, contemporary Chinese university, 2020s. 16:9, at least 1344x768.
Avoid: subtitles, captions, any on-screen text, watermark, logo, extra people, a duplicate of any character, extra hands or limbs, characters swapping clothes or positions, hairstyle changes, glasses appearing or disappearing, sudden scene change, cuts, morphing background.
```
交回：`s04_00_0362_end.png`（首帧沿用 `01_当前首帧.png`，只交尾帧）


**第 2 步　图生视频**（5.0 秒有效，生成 8 秒即可）：首帧 = `01_当前首帧.png`；尾帧 = `s04_00_0362_end.png`（工具支持首尾帧时上传；不支持就只用首帧，提示词已写明结尾画面）

```text
Shot: camera slowly pans to follow him; everything stays OUTDOORS in daylight.
Action: he looks at the closed glass doors with a closure notice, sighs, turns around, walks a couple of steps to the outdoor stone steps and sits down, taking out his phone.
Setting: outside a Chinese university library on a sunny afternoon; the doors stay closed.
Audio: a sigh, outdoor ambience.
Timing: everything above happens within the first 5.0 seconds; after that the people stay natural and still until the end.
People: exactly 1 person throughout; nobody enters or leaves the frame.
Consistency: the location, lighting and everyone's hair, glasses and clothes stay exactly as in the first frame and the end frame.
Style: Photorealistic live-action film, shot on a cinema camera, natural lighting, realistic skin texture, contemporary Chinese university, 2020s. 16:9, 24 fps.
Avoid: subtitles, captions, any on-screen text, watermark, logo, extra people, a duplicate of any character, extra hands or limbs, characters swapping clothes or positions, hairstyle changes, glasses appearing or disappearing, sudden scene change, cuts, morphing background.
```
交回：`s04_00_0362.mp4`

---

### 5. `s04_00_0589`　石阶上打字：「周末图书馆沉浸式学习八小时，充实！」　（优先级 P1）

- **首帧处理**：✏️ 先做第 1 步改图，交 Claude 验收后再做视频
- **成片位置**：3:00.3 起，**99 帧 = 4.1 秒**（24fps）；生成 1 条视频
- **用户原话**：「下一个镜头又出来了坐到楼梯上了（且背景是室内窗框）」
- **问题**：首帧背景是室内窗框，和上一镜的室外接不上。
- **画面人数**：只有林晓 1 人
- **镜头运动**：轻微手持
- **必须保持**：室外背景

**第 1 步　改首帧图**：以当前首帧为底图（低头看手机的特写），只把背景改成室外：身后是图书馆外墙和紧闭的玻璃门，午后阳光；人物、表情、构图不变。

首帧 — 上传顺序（提示词里的 image 1、image 2… 按这个顺序）：image 1 = `01_当前首帧.png`

```text
Edit image 1. Keep the young man, his pose, expression and the close-up framing exactly. Change only the background: it is now OUTDOORS behind him - the library's stone outer wall and closed glass doors in warm afternoon sunlight (slightly out of focus). Match image 2 for his face and hair.
People: exactly 1 person in the image; do not add anyone - only edit or replace the existing people.
Style: Photorealistic live-action film, shot on a cinema camera, natural lighting, realistic skin texture, contemporary Chinese university, 2020s. 16:9, at least 1344x768.
Avoid: subtitles, captions, any on-screen text, watermark, logo, extra people, a duplicate of any character, extra hands or limbs, characters swapping clothes or positions, hairstyle changes, glasses appearing or disappearing, sudden scene change, cuts, morphing background.
```
交回：`s04_00_0589_kf.png`


**第 2 步　图生视频**（4.1 秒有效，生成 8 秒即可）：首帧 = 第 1 步验收通过的图（`s04_00_0589_kf.png`）

```text
Shot: close-up, subtle handheld.
Action: sitting on the outdoor steps he types on his phone, a little guilty but trying to sound upbeat.
Dialogue: from about 0.3s he quietly reads aloud while typing, in Mandarin: "周末图书馆沉浸式学习八小时，充实！"
Setting: outdoors in front of the library, afternoon sunlight.
Audio: his quiet voice, light outdoor ambience.
Timing: everything above happens within the first 4.1 seconds; after that the people stay natural and still until the end.
People: exactly 1 person throughout; nobody enters or leaves the frame.
Consistency: the location, lighting and everyone's hair, glasses and clothes stay exactly as in the first frame.
Style: Photorealistic live-action film, shot on a cinema camera, natural lighting, realistic skin texture, contemporary Chinese university, 2020s. 16:9, 24 fps.
Avoid: subtitles, captions, any on-screen text, watermark, logo, extra people, a duplicate of any character, extra hands or limbs, characters swapping clothes or positions, hairstyle changes, glasses appearing or disappearing, sudden scene change, cuts, morphing background.
```
交回：`s04_00_0589.mp4`

---

### 6. `s05_01_0001`　食堂：林晓边排队边刷手机，身后是周明远　（优先级 P1）

- **首帧处理**：✏️ 先做第 1 步改图，交 Claude 验收后再做视频
- **成片位置**：3:06.6 起，**67 帧 = 2.8 秒**（24fps）；生成 1 条视频
- **用户原话**：「这个片段又错误的渲染出了两个林晓」
- **问题**：身后排队的人被画成和林晓一样的深灰卫衣、同样体型（第二个林晓）。白模里身后是周明远，下一镜 s05_01_0068 背景里也是他。
- **画面人数**：林晓（前）+ 身后排队的周明远，共 2 人
- **镜头运动**：缓慢推近
- **必须保持**：身后始终是穿橄榄绿毛衣的周明远
- **衔接下一镜**：下一镜 s05_01_0068 林晓特写，背景里虚化的是周明远

**第 1 步　改首帧图**：以当前首帧为底图，只把身后那个人改成周明远：清瘦、蓬松刘海、橄榄绿毛衣、卡其裤（看定妆照），和林晓一眼能分开；林晓不动。

首帧 — 上传顺序（提示词里的 image 1、image 2… 按这个顺序）：image 1 = `01_当前首帧.png`；image 2 = `定妆照/林晓_lin.jpg`；image 3 = `定妆照/周明远_zhou.jpg`

```text
Edit image 1. Keep the canteen, the camera angle and the young man in front (Lin Xiao (a Chinese male college student about 20, clearly overweight with a round full face and a soft double chin, short black hair with a short textured fringe and short sides (not a thick bowl cut), clean-shaven, no glasses, wearing a dark charcoal-grey hoodie and dark blue jeans)) exactly. Change only the person standing behind him in the queue: he is now Zhou Mingyuan (a slim Chinese male student about 21, messy fluffy black hair with bangs that do not cover his eyes, no glasses, wearing an olive-green chunky-knit crew-neck sweater and khaki cargo trousers), clearly different from the young man in front. Use the reference images for both faces.
People: exactly 2 people in the image; do not add anyone - only edit or replace the existing people.
Style: Photorealistic live-action film, shot on a cinema camera, natural lighting, realistic skin texture, contemporary Chinese university, 2020s. 16:9, at least 1344x768.
Avoid: subtitles, captions, any on-screen text, watermark, logo, extra people, a duplicate of any character, extra hands or limbs, characters swapping clothes or positions, hairstyle changes, glasses appearing or disappearing, sudden scene change, cuts, morphing background.
```
交回：`s05_01_0001_kf.png`


**第 2 步　图生视频**（2.8 秒有效，生成 8 秒即可）：首帧 = 第 1 步验收通过的图（`s05_01_0001_kf.png`）

```text
Shot: slow push-in, medium shot.
Action: the chubby young man in the dark grey hoodie scrolls on his phone with his thumb, absorbed; behind him the slim young man in the olive-green sweater waits in the queue and glances around.
Setting: busy Chinese university canteen, white tables and red stools, daylight.
Audio: canteen ambience.
Timing: everything above happens within the first 2.8 seconds; after that the people stay natural and still until the end.
People: exactly 2 people throughout; nobody enters or leaves the frame.
Consistency: the location, lighting and everyone's hair, glasses and clothes stay exactly as in the first frame.
Style: Photorealistic live-action film, shot on a cinema camera, natural lighting, realistic skin texture, contemporary Chinese university, 2020s. 16:9, 24 fps.
Avoid: subtitles, captions, any on-screen text, watermark, logo, extra people, a duplicate of any character, extra hands or limbs, characters swapping clothes or positions, hairstyle changes, glasses appearing or disappearing, sudden scene change, cuts, morphing background.
```
交回：`s05_01_0001.mp4`

---

### 7. `s07_06_0848`　夜晚跑道：周明远走前几步，回头说「朋友圈就是个橱窗」　（优先级 P1）

- **首帧处理**：✅ 沿用当前首帧（错误出在视频阶段），直接做第 2 步
- **成片位置**：6:21.7 起，**138 帧 = 5.8 秒**（24fps）；生成 1 条视频
- **用户原话**：「这一片段又出现了严重的快进与空间扭曲 / 脸部、服饰等都出现严重意外」
- **问题**：镜头运动太大，模型中途重画场景：周明远的毛衣变成林晓的连帽衫，两人身份对调。首帧没问题。
- **画面人数**：正好 2 人
- **镜头运动**：基本固定，极轻微移动
- **必须保持**：两人衣服不对调；背景不跳

**第 1 步**：跳过，首帧直接用素材包里的 `01_当前首帧.png`。


**第 2 步　图生视频**（5.8 秒有效，生成 8 秒即可）：首帧 = `01_当前首帧.png`；尾帧 = `02_当前尾帧.png`（已核对可用；工具支持首尾帧时上传）

```text
Shot: steady camera with only a slight drift; no fast moves.
Action: the slim young man in the olive-green sweater walks a few steps ahead along the track, then turns back to face his friend and the camera and speaks calmly; the chubby young man in the dark grey hoodie stays where he is, ending in the right foreground seen from behind. Each keeps his own clothes the whole time.
Dialogue: from about 0.3s the slim young man says in Mandarin: "朋友圈，就是个橱窗。别把它当成了家。"
Setting: university running track at night under floodlights, trees and stands behind; the background does not change.
Audio: his calm voice, night ambience.
Timing: everything above happens within the first 5.8 seconds; after that the people stay natural and still until the end.
People: exactly 2 people throughout; nobody enters or leaves the frame.
Consistency: the location, lighting and everyone's hair, glasses and clothes stay exactly as in the first frame and the end frame.
Style: Photorealistic live-action film, shot on a cinema camera, natural lighting, realistic skin texture, contemporary Chinese university, 2020s. 16:9, 24 fps.
Avoid: subtitles, captions, any on-screen text, watermark, logo, extra people, a duplicate of any character, extra hands or limbs, characters swapping clothes or positions, hairstyle changes, glasses appearing or disappearing, sudden scene change, cuts, morphing background.
```
交回：`s07_06_0848.mp4`

---

### 8. `s08_01_0001`　心理活动室全景：王老师开场讲话（台词 8.6 秒，分 A/B 两段）　（优先级 P1）

- **首帧处理**：✏️ 先做第 1 步改图，交 Claude 验收后再做视频
- **成片位置**：6:29.6 起，**225 帧 = 9.4 秒**（24fps）；生成 2 条视频（A、B）
- **用户原话**：「这个片段对人物的渲染出现严重失误，无论是身材服饰还是脸部和头型」
- **问题**：林晓被王老师整个挡住；同学乙衣服不对（应为米色麻花毛衣）；人物太小、长相都不像。
- **画面人数**：6 人：围坐的同学乙、同学甲、周明远、陈瑶、林晓 + 站着的王老师
- **镜头运动**：非常缓慢推近
- **必须保持**：人数、座位、衣着全程不变；林晓不被挡住
- **分段衔接**：B 段首帧 = A 段视频的最后一帧

**第 1 步　改首帧图**：以当前首帧为底图，镜头稍推近；座位从左到右写死：同学乙（女，马尾，米色麻花毛衣）、同学甲（男，深蓝 T 恤）、周明远、陈瑶、林晓（坐在王老师右侧，能看清，不被挡住）；王老师站在圈中间偏右，面向学生。

首帧 — 上传顺序（提示词里的 image 1、image 2… 按这个顺序）：image 1 = `01_当前首帧.png`；image 2 = `定妆照/同学乙_classB.jpg`；image 3 = `定妆照/同学甲_classA.jpg`；image 4 = `定妆照/周明远_zhou.jpg`；image 5 = `定妆照/陈瑶_chen.jpg`；image 6 = `定妆照/林晓_lin.jpg`；image 7 = `定妆照/王老师_wang.jpg`

```text
Edit image 1. Keep the classroom (green chalkboard, cork board, red poster, chairs in a circle, daylight), but move the camera slightly closer so the people are larger. Seated from left to right: a female classmate about 20, long black hair in a low ponytail, beige cable-knit sweater; a male classmate about 20, short black hair, slim, navy-blue T-shirt and blue jeans; Zhou Mingyuan (a slim Chinese male student about 21, messy fluffy black hair with bangs that do not cover his eyes, no glasses, wearing an olive-green chunky-knit crew-neck sweater and khaki cargo trousers); Chen Yao (a slim Chinese male student about 20, short neat black hair slightly parted (not a mushroom cut), always wearing thin gold round metal-framed glasses, white button-up shirt, black trousers); Lin Xiao (a Chinese male college student about 20, clearly overweight with a round full face and a soft double chin, short black hair with a short textured fringe and short sides (not a thick bowl cut), clean-shaven, no glasses, wearing a dark charcoal-grey hoodie and dark blue jeans), sitting to the right of the teacher, fully visible and not blocked. Standing in the middle of the circle, slightly right of centre: Teacher Wang (a Chinese man in his mid 40s, short black side-parted hair, light-blue dress shirt, navy tie, dark grey trousers), facing the students and smiling. Exactly these six people. Use the reference images for each face.
People: exactly 6 people in the image; do not add anyone - only edit or replace the existing people.
Style: Photorealistic live-action film, shot on a cinema camera, natural lighting, realistic skin texture, contemporary Chinese university, 2020s. 16:9, at least 1344x768.
Avoid: subtitles, captions, any on-screen text, watermark, logo, extra people, a duplicate of any character, extra hands or limbs, characters swapping clothes or positions, hairstyle changes, glasses appearing or disappearing, sudden scene change, cuts, morphing background.
```
交回：`s08_01_0001_kf.png`


**第 2 步　图生视频 · A 段**（4.2 秒有效，生成 8 秒即可）：首帧 = 第 1 步验收通过的图（`s08_01_0001_kf.png`）

```text
Shot: very slow push-in.
Action: the teacher talks warmly to the seated students with open hand gestures, looking from one to another and blinking naturally; the seated students listen: from left to right a young woman with a ponytail in a beige sweater, a young man in a navy T-shirt, a slim young man in an olive-green sweater, a slim young man with glasses in a white shirt, and a chubby young man in a dark grey hoodie.
Dialogue: from about 0.3s the teacher says in Mandarin: "最近年级群挺热闹的。今天没有讲座，没有点名。"
Audio: his voice, quiet room tone.
Timing: everything above happens within the first 4.2 seconds; after that the people stay natural and still until the end.
People: exactly 6 people throughout; nobody enters or leaves the frame.
Consistency: the location, lighting and everyone's hair, glasses and clothes stay exactly as in the first frame.
Style: Photorealistic live-action film, shot on a cinema camera, natural lighting, realistic skin texture, contemporary Chinese university, 2020s. 16:9, 24 fps.
Avoid: subtitles, captions, any on-screen text, watermark, logo, extra people, a duplicate of any character, extra hands or limbs, characters swapping clothes or positions, hairstyle changes, glasses appearing or disappearing, sudden scene change, cuts, morphing background.
```
交回：`s08_01_0001_A.mp4`

**第 2 步　图生视频 · B 段**（5.1 秒有效，生成 8 秒即可）：首帧 = 上一段视频的最后一帧

```text
Shot: continue from the first frame, very slow push-in.
Action: the teacher keeps talking, opening his hands to invite them, then looks around waiting.
Dialogue: right from the start, in Mandarin: "大家来聊聊，你们朋友圈里，绝对没发过的事情。谁先来？"
Audio: his voice, quiet room tone.
Timing: everything above happens within the first 5.1 seconds; after that the people stay natural and still until the end.
People: exactly 6 people throughout; nobody enters or leaves the frame.
Consistency: the location, lighting and everyone's hair, glasses and clothes stay exactly as in the first frame.
Style: Photorealistic live-action film, shot on a cinema camera, natural lighting, realistic skin texture, contemporary Chinese university, 2020s. 16:9, 24 fps.
Avoid: subtitles, captions, any on-screen text, watermark, logo, extra people, a duplicate of any character, extra hands or limbs, characters swapping clothes or positions, hairstyle changes, glasses appearing or disappearing, sudden scene change, cuts, morphing background.
```
交回：`s08_01_0001_B.mp4`

---

### 9. `s08_01_2274`　林晓起身：「那……我也说一个。」　（优先级 P1）

- **首帧处理**：✏️ 先做第 1 步改图，交 Claude 验收后再做视频
- **成片位置**：8:04.3 起，**155 帧 = 6.5 秒**（24fps）；生成 1 条视频
- **用户原话**：「前后人物背景出现了不一致的地方」
- **问题**：同一镜头里背景一直在变（门出现又消失、海报黑板换位、新旧背景叠影），林晓从坐着突变成站着；陈瑶前半段没戴眼镜。
- **画面人数**：林晓 + 左边站着的陈瑶（右边缘露出王老师的肩，浅蓝衬衫）
- **镜头运动**：固定
- **必须保持**：背景不变、没有门；陈瑶全程戴眼镜

**第 1 步　改首帧图**：首帧以当前首帧为底图（构图对：陈瑶站左，林晓坐中，红海报在林晓身后，黑板在右），只确认陈瑶戴细边金色圆框眼镜、林晓长相按定妆照。尾帧直接用 02_当前尾帧.png（已核对：背景、站位、眼镜都对），不用重画。

首帧 — 上传顺序（提示词里的 image 1、image 2… 按这个顺序）：image 1 = `01_当前首帧.png`；image 2 = `定妆照/陈瑶_chen.jpg`；image 3 = `定妆照/林晓_lin.jpg`

```text
Edit image 1 only where needed: the standing young man on the left is Chen Yao (a slim Chinese male student about 20, short neat black hair slightly parted (not a mushroom cut), always wearing thin gold round metal-framed glasses, white button-up shirt, black trousers), wearing thin gold round glasses; the seated young man is Lin Xiao (a Chinese male college student about 20, clearly overweight with a round full face and a soft double chin, short black hair with a short textured fringe and short sides (not a thick bowl cut), clean-shaven, no glasses, wearing a dark charcoal-grey hoodie and dark blue jeans). Keep the composition, the red poster behind him and the green chalkboard on the right. Use the reference images for faces.
People: exactly 3 people in the image; do not add anyone - only edit or replace the existing people.
Style: Photorealistic live-action film, shot on a cinema camera, natural lighting, realistic skin texture, contemporary Chinese university, 2020s. 16:9, at least 1344x768.
Avoid: subtitles, captions, any on-screen text, watermark, logo, extra people, a duplicate of any character, extra hands or limbs, characters swapping clothes or positions, hairstyle changes, glasses appearing or disappearing, sudden scene change, cuts, morphing background.
```
交回：`s08_01_2274_kf.png`


**第 2 步　图生视频**（6.5 秒有效，生成 8 秒即可）：首帧 = 第 1 步验收通过的图（`s08_01_2274_kf.png`）；尾帧 = `02_当前尾帧.png`（已核对可用；工具支持首尾帧时上传）

```text
Shot: static camera; the background never changes.
Action: the chubby young man stands up from his chair gripping the hem of his hoodie and speaks nervously, voice a little shaky; halfway he scratches the back of his head; the young man in the white shirt and glasses stands still on the left.
Dialogue: from about 0.3s, in Mandarin: "那……我也说一个。上周六图书馆闭馆，我发的那张，是上周的旧照片。"
Setting: the same classroom, red poster and green chalkboard stay in place.
Audio: his voice, room tone.
Timing: everything above happens within the first 6.5 seconds; after that the people stay natural and still until the end.
People: exactly 3 people throughout; nobody enters or leaves the frame.
Consistency: the location, lighting and everyone's hair, glasses and clothes stay exactly as in the first frame and the end frame.
Style: Photorealistic live-action film, shot on a cinema camera, natural lighting, realistic skin texture, contemporary Chinese university, 2020s. 16:9, 24 fps.
Avoid: subtitles, captions, any on-screen text, watermark, logo, extra people, a duplicate of any character, extra hands or limbs, characters swapping clothes or positions, hairstyle changes, glasses appearing or disappearing, sudden scene change, cuts, morphing background.
```
交回：`s08_01_2274.mp4`

---

### 10. `s09_01_1019`　给妈妈打电话：「妈，跟你说个事儿……我这学期，挂了一门课。」　（优先级 P1）

- **首帧处理**：✏️ 先做第 1 步改图，交 Claude 验收后再做视频
- **成片位置**：9:08.1 起，**122 帧 = 5.1 秒**（24fps）；生成 1 条视频
- **用户原话**：「上一个片段还是耳边举着手机，下个片段不但场景发生了变化而且手机又变为眼前托着了，此外后面的片段角色的右手渲染在了肩膀上」
- **问题**：和上一镜（s09_01_0918 贴耳打电话）连戏断了：背景换了、手机拿到胸前；还多出一只手。
- **画面人数**：只有林晓 1 人，只有他自己的两只手
- **镜头运动**：轻微手持
- **必须保持**：手机一直贴耳；背景与上一镜一致；没有多余的手

**第 1 步　改首帧图**：以素材包 07_前一镜末帧 为底图（同样的上铺木板和暖色灯光），保持右手把手机贴在右耳；表情改成紧张、犹豫；左手放在腿上；不出现第三只手。

首帧 — 上传顺序（提示词里的 image 1、image 2… 按这个顺序）：image 1 = `07_前一镜末帧(s09_01_0918).jpg`；image 2 = `定妆照/林晓_lin.jpg`

```text
Edit image 1 (the last frame of the previous shot). Keep the background (wooden top bunk, warm lamp light), the framing and the phone held to his RIGHT ear with his right hand. Change only his expression to nervous and hesitant, eyes lowered; his left hand rests on his lap out of frame. Only his own two hands. He is Lin Xiao (a Chinese male college student about 20, clearly overweight with a round full face and a soft double chin, short black hair with a short textured fringe and short sides (not a thick bowl cut), clean-shaven, no glasses, wearing a dark charcoal-grey hoodie and dark blue jeans).
People: exactly 1 person in the image; do not add anyone - only edit or replace the existing people.
Style: Photorealistic live-action film, shot on a cinema camera, natural lighting, realistic skin texture, contemporary Chinese university, 2020s. 16:9, at least 1344x768.
Avoid: subtitles, captions, any on-screen text, watermark, logo, extra people, a duplicate of any character, extra hands or limbs, characters swapping clothes or positions, hairstyle changes, glasses appearing or disappearing, sudden scene change, cuts, morphing background.
```
交回：`s09_01_1019_kf.png`


**第 2 步　图生视频**（5.1 秒有效，生成 8 秒即可）：首帧 = 第 1 步验收通过的图（`s09_01_1019_kf.png`）

```text
Shot: close-up, subtle handheld.
Action: holding the phone to his right ear the whole time, he hesitates, swallows, then speaks nervously.
Dialogue: from about 0.3s, in Mandarin: "妈，跟你说个事儿……我这学期，挂了一门课。"
Setting: dorm at night, warm lamp, wooden bunk above.
Audio: his voice only.
Timing: everything above happens within the first 5.1 seconds; after that the people stay natural and still until the end.
People: exactly 1 person throughout; nobody enters or leaves the frame.
Consistency: the location, lighting and everyone's hair, glasses and clothes stay exactly as in the first frame.
Style: Photorealistic live-action film, shot on a cinema camera, natural lighting, realistic skin texture, contemporary Chinese university, 2020s. 16:9, 24 fps.
Avoid: subtitles, captions, any on-screen text, watermark, logo, extra people, a duplicate of any character, extra hands or limbs, characters swapping clothes or positions, hairstyle changes, glasses appearing or disappearing, sudden scene change, cuts, morphing background.
```
交回：`s09_01_1019.mp4`

---

### 11. `s06_01_0178`　宿舍黄昏：陈瑶给趴在桌上的林晓放一杯水　（优先级 P2）

- **首帧处理**：✏️ 先做第 1 步改图，交 Claude 验收后再做视频
- **成片位置**：3:55.9 起，**82 帧 = 3.4 秒**（24fps）；生成 1 条视频
- **用户原话**：「林晓的头型不对」
- **问题**：林晓被画成厚重锅盖头。
- **画面人数**：正好 2 人：林晓、陈瑶
- **镜头运动**：缓慢小幅移动
- **必须保持**：林晓发型、陈瑶眼镜全程一致

**第 1 步　改首帧图**：以当前首帧为底图（俯拍），只改：林晓的发型按定妆照（短碎刘海、两侧短），体型偏胖；陈瑶戴细边金色圆框眼镜、白衬衫。构图、灯光不变。

首帧 — 上传顺序（提示词里的 image 1、image 2… 按这个顺序）：image 1 = `01_当前首帧.png`；image 2 = `定妆照/林晓_lin.jpg`；image 3 = `定妆照/陈瑶_chen.jpg`

```text
Edit image 1. Keep the high-angle composition, the dorm and the warm desk-lamp lighting. Change only: the young man slumped at the far desk is Lin Xiao (a Chinese male college student about 20, clearly overweight with a round full face and a soft double chin, short black hair with a short textured fringe and short sides (not a thick bowl cut), clean-shaven, no glasses, wearing a dark charcoal-grey hoodie and dark blue jeans) (short textured fringe, not a bowl cut); the young man in the foreground is Chen Yao (a slim Chinese male student about 20, short neat black hair slightly parted (not a mushroom cut), always wearing thin gold round metal-framed glasses, white button-up shirt, black trousers). Use the reference images for faces.
People: exactly 2 people in the image; do not add anyone - only edit or replace the existing people.
Style: Photorealistic live-action film, shot on a cinema camera, natural lighting, realistic skin texture, contemporary Chinese university, 2020s. 16:9, at least 1344x768.
Avoid: subtitles, captions, any on-screen text, watermark, logo, extra people, a duplicate of any character, extra hands or limbs, characters swapping clothes or positions, hairstyle changes, glasses appearing or disappearing, sudden scene change, cuts, morphing background.
```
交回：`s06_01_0178_kf.png`


**第 2 步　图生视频**（3.4 秒有效，生成 8 秒即可）：首帧 = 第 1 步验收通过的图（`s06_01_0178_kf.png`）；尾帧 = `02_当前尾帧.png`（已核对可用；工具支持首尾帧时上传）

```text
Shot: high angle, slow gentle camera move.
Action: the slim young man in the white shirt walks to the desk and quietly places a glass of water beside his roommate, then stands next to him with his back to the camera; the chubby roommate stays slumped over the desk.
Setting: Chinese university dorm at dusk, one warm desk lamp, orange evening sky outside.
Audio: quiet room tone, the glass set down.
Timing: everything above happens within the first 3.4 seconds; after that the people stay natural and still until the end.
People: exactly 2 people throughout; nobody enters or leaves the frame.
Consistency: the location, lighting and everyone's hair, glasses and clothes stay exactly as in the first frame and the end frame.
Style: Photorealistic live-action film, shot on a cinema camera, natural lighting, realistic skin texture, contemporary Chinese university, 2020s. 16:9, 24 fps.
Avoid: subtitles, captions, any on-screen text, watermark, logo, extra people, a duplicate of any character, extra hands or limbs, characters swapping clothes or positions, hairstyle changes, glasses appearing or disappearing, sudden scene change, cuts, morphing background.
```
交回：`s06_01_0178.mp4`

---

### 12. `s06_01_0260`　宿舍黄昏：陈瑶走过来拉椅子坐下安慰「别看了……」　（优先级 P2）

- **首帧处理**：✏️ 先做第 1 步改图，交 Claude 验收后再做视频
- **成片位置**：3:59.3 起，**186 帧 = 7.8 秒**（24fps）；生成 1 条视频
- **用户原话**：「（同场 s06_01_0178 / 0446 用户报过「林晓的头型不对」；这一镜是全片发型普查时发现的同类问题）」
- **问题**：林晓又是厚刘海锅盖头，夹在 0178 和 0446 中间，不一起修会前后不一致；首帧里陈瑶的眼镜看不清。现有尾帧是对的（陈瑶戴眼镜坐下）。
- **画面人数**：正好 2 人：陈瑶（主体），林晓在画面右侧（趴在桌上，结尾只露一部分）
- **镜头运动**：小幅跟随（原来跟拍幅度 38.5，太大）
- **必须保持**：陈瑶全程戴眼镜；林晓短碎发
- **衔接上一镜**：同场 0178 / 0446 也在重拍，三镜林晓发型要一致

**第 1 步　改首帧图**：以当前首帧为底图，只改：陈瑶戴细边金色圆框眼镜；右边林晓的头发改成定妆照的短碎发。尾帧直接用 02_当前尾帧.png。

首帧 — 上传顺序（提示词里的 image 1、image 2… 按这个顺序）：image 1 = `01_当前首帧.png`；image 2 = `定妆照/陈瑶_chen.jpg`；image 3 = `定妆照/林晓_lin.jpg`

```text
Edit image 1. Keep the dorm, the bunk beds, the warm lamp light and the framing. Change only: the young man in the white shirt is Chen Yao (a slim Chinese male student about 20, short neat black hair slightly parted (not a mushroom cut), always wearing thin gold round metal-framed glasses, white button-up shirt, black trousers); the young man slumped on the right is Lin Xiao (a Chinese male college student about 20, clearly overweight with a round full face and a soft double chin, short black hair with a short textured fringe and short sides (not a thick bowl cut), clean-shaven, no glasses, wearing a dark charcoal-grey hoodie and dark blue jeans) (short textured fringe, not a bowl cut). Use the reference images for faces.
People: exactly 2 people in the image; do not add anyone - only edit or replace the existing people.
Style: Photorealistic live-action film, shot on a cinema camera, natural lighting, realistic skin texture, contemporary Chinese university, 2020s. 16:9, at least 1344x768.
Avoid: subtitles, captions, any on-screen text, watermark, logo, extra people, a duplicate of any character, extra hands or limbs, characters swapping clothes or positions, hairstyle changes, glasses appearing or disappearing, sudden scene change, cuts, morphing background.
```
交回：`s06_01_0260_kf.png`


**第 2 步　图生视频**（7.8 秒有效，生成 8 秒即可）：首帧 = 第 1 步验收通过的图（`s06_01_0260_kf.png`）；尾帧 = `02_当前尾帧.png`（已核对可用；工具支持首尾帧时上传）

```text
Shot: medium shot, the camera moves only slightly with him.
Action: the slim young man in the white shirt and glasses walks past the bunk bed, pulls a chair over and sits down facing the camera, leaning forward and looking gently at his roommate just off-screen to the right.
Dialogue: from about 0.3s, calm and gentle, in Mandarin: "别看了。我已经帮你跟那几个起哄的人说过了，大家就是图个乐，过两天就没人记得了。"
Setting: Chinese university dorm at dusk, warm desk lamp.
Audio: his voice, room tone.
People: exactly 2 people throughout; nobody enters or leaves the frame.
Consistency: the location, lighting and everyone's hair, glasses and clothes stay exactly as in the first frame and the end frame.
Style: Photorealistic live-action film, shot on a cinema camera, natural lighting, realistic skin texture, contemporary Chinese university, 2020s. 16:9, 24 fps.
Avoid: subtitles, captions, any on-screen text, watermark, logo, extra people, a duplicate of any character, extra hands or limbs, characters swapping clothes or positions, hairstyle changes, glasses appearing or disappearing, sudden scene change, cuts, morphing background.
```
交回：`s06_01_0260.mp4`

---

### 13. `s06_01_0446`　宿舍：林晓抬头哭诉「陈瑶，你不懂……」　（优先级 P2）

- **首帧处理**：✏️ 先做第 1 步改图，交 Claude 验收后再做视频
- **成片位置**：4:07.0 起，**180 帧 = 7.5 秒**（24fps）；生成 1 条视频
- **用户原话**：「林晓的头型不对」
- **问题**：锅盖头。
- **画面人数**：只有林晓 1 人
- **镜头运动**：轻微手持
- **必须保持**：短碎发；男生脸型

**第 1 步　改首帧图**：以当前首帧为底图（趴在桌上只露头顶），把头发改成定妆照的短碎发（不是厚锅盖）。

首帧 — 上传顺序（提示词里的 image 1、image 2… 按这个顺序）：image 1 = `01_当前首帧.png`；image 2 = `定妆照/林晓_lin.jpg`

```text
Edit image 1. Keep the framing and warm lamp light. Change only his hair to match the reference image of Lin Xiao (a Chinese male college student about 20, clearly overweight with a round full face and a soft double chin, short black hair with a short textured fringe and short sides (not a thick bowl cut), clean-shaven, no glasses, wearing a dark charcoal-grey hoodie and dark blue jeans): short black hair with a short textured fringe and short sides, not a thick bowl cut.
People: exactly 1 person in the image; do not add anyone - only edit or replace the existing people.
Style: Photorealistic live-action film, shot on a cinema camera, natural lighting, realistic skin texture, contemporary Chinese university, 2020s. 16:9, at least 1344x768.
Avoid: subtitles, captions, any on-screen text, watermark, logo, extra people, a duplicate of any character, extra hands or limbs, characters swapping clothes or positions, hairstyle changes, glasses appearing or disappearing, sudden scene change, cuts, morphing background.
```
交回：`s06_01_0446_kf.png`


**第 2 步　图生视频**（7.5 秒有效，生成 8 秒即可）：首帧 = 第 1 步验收通过的图（`s06_01_0446_kf.png`）

```text
Shot: close-up, subtle handheld.
Action: his head is down on the desk; he slowly lifts his head and looks toward the right, eyes puffy and wet from crying, natural skin and natural eye colour; after speaking he lowers his head again.
Dialogue: from about 0.3s, voice hoarse and choked, in Mandarin: "陈瑶，你不懂。我在大家眼里，现在就是一个彻头彻尾的笑话，一个虚伪的人。"
Setting: dorm at dusk, warm desk lamp.
Audio: his voice only.
Timing: everything above happens within the first 7.5 seconds; after that the people stay natural and still until the end.
People: exactly 1 person throughout; nobody enters or leaves the frame.
Consistency: the location, lighting and everyone's hair, glasses and clothes stay exactly as in the first frame.
Style: Photorealistic live-action film, shot on a cinema camera, natural lighting, realistic skin texture, contemporary Chinese university, 2020s. 16:9, 24 fps.
Avoid: subtitles, captions, any on-screen text, watermark, logo, extra people, a duplicate of any character, extra hands or limbs, characters swapping clothes or positions, hairstyle changes, glasses appearing or disappearing, sudden scene change, cuts, morphing background.
```
交回：`s06_01_0446.mp4`

---

### 14. `s06_01_0790`　宿舍：陈瑶从凳子上站起，伸手搭在捂脸的林晓肩上　（优先级 P2）

- **首帧处理**：✏️ 先做第 1 步改图，交 Claude 验收后再做视频
- **成片位置**：4:21.4 起，**109 帧 = 4.5 秒**（24fps）；生成 1 条视频
- **用户原话**：「陈瑶的头型不对」
- **问题**：陈瑶被画成厚重蘑菇头；衬衫口袋上有奇怪的黑点。
- **画面人数**：正好 2 人
- **镜头运动**：缓慢移动
- **必须保持**：白衬衫干净；眼镜不消失

**第 1 步　改首帧图**：以当前首帧为底图，只改：陈瑶短发偏分、细边金色圆框眼镜、干净的白衬衫（去掉黑点）；林晓短碎发、偏胖。

首帧 — 上传顺序（提示词里的 image 1、image 2… 按这个顺序）：image 1 = `01_当前首帧.png`；image 2 = `定妆照/陈瑶_chen.jpg`；image 3 = `定妆照/林晓_lin.jpg`

```text
Edit image 1. Keep the composition and lamp light. Change only: the young man on the stool is Chen Yao (a slim Chinese male student about 20, short neat black hair slightly parted (not a mushroom cut), always wearing thin gold round metal-framed glasses, white button-up shirt, black trousers) with a clean white shirt without any marks; the young man at the desk is Lin Xiao (a Chinese male college student about 20, clearly overweight with a round full face and a soft double chin, short black hair with a short textured fringe and short sides (not a thick bowl cut), clean-shaven, no glasses, wearing a dark charcoal-grey hoodie and dark blue jeans). Use the reference images for faces.
People: exactly 2 people in the image; do not add anyone - only edit or replace the existing people.
Style: Photorealistic live-action film, shot on a cinema camera, natural lighting, realistic skin texture, contemporary Chinese university, 2020s. 16:9, at least 1344x768.
Avoid: subtitles, captions, any on-screen text, watermark, logo, extra people, a duplicate of any character, extra hands or limbs, characters swapping clothes or positions, hairstyle changes, glasses appearing or disappearing, sudden scene change, cuts, morphing background.
```
交回：`s06_01_0790_kf.png`


**第 2 步　图生视频**（4.5 秒有效，生成 8 秒即可）：首帧 = 第 1 步验收通过的图（`s06_01_0790_kf.png`）；尾帧 = `02_当前尾帧.png`（已核对可用；工具支持首尾帧时上传）

```text
Shot: medium shot, slow camera move.
Action: the slim young man in the white shirt stands up from the stool, turns toward his roommate and gently rests a hand on his shoulder; the chubby roommate keeps covering his face with both hands.
Setting: dorm at dusk, warm lamp light.
Audio: quiet room tone.
Timing: everything above happens within the first 4.5 seconds; after that the people stay natural and still until the end.
People: exactly 2 people throughout; nobody enters or leaves the frame.
Consistency: the location, lighting and everyone's hair, glasses and clothes stay exactly as in the first frame and the end frame.
Style: Photorealistic live-action film, shot on a cinema camera, natural lighting, realistic skin texture, contemporary Chinese university, 2020s. 16:9, 24 fps.
Avoid: subtitles, captions, any on-screen text, watermark, logo, extra people, a duplicate of any character, extra hands or limbs, characters swapping clothes or positions, hairstyle changes, glasses appearing or disappearing, sudden scene change, cuts, morphing background.
```
交回：`s06_01_0790.mp4`

---

### 15. `s08_01_0226`　三人坐成一排沉默　（优先级 P2）

- **首帧处理**：✏️ 先做第 1 步改图，交 Claude 验收后再做视频
- **成片位置**：6:39.0 起，**62 帧 = 2.6 秒**（24fps）；生成 1 条视频
- **用户原话**：「脸部和头型渲染的不对劲」
- **问题**：林晓不够胖、长相不像；陈瑶偏锅盖头；周明远头发遮眼。
- **画面人数**：3 个学生 + 左边缘露出王老师半个身子（浅蓝衬衫）
- **镜头运动**：几乎不动
- **必须保持**：三人位置和外形不变

**第 1 步　改首帧图**：以当前首帧为底图，只按定妆照改三人：左 周明远、中 陈瑶（细边圆框眼镜）、右 林晓（明显偏胖）。构图、背景不变。

首帧 — 上传顺序（提示词里的 image 1、image 2… 按这个顺序）：image 1 = `01_当前首帧.png`；image 2 = `定妆照/周明远_zhou.jpg`；image 3 = `定妆照/陈瑶_chen.jpg`；image 4 = `定妆照/林晓_lin.jpg`

```text
Edit image 1. Keep the room, the chairs and the framing. Change only the three seated students, from left to right: Zhou Mingyuan (a slim Chinese male student about 21, messy fluffy black hair with bangs that do not cover his eyes, no glasses, wearing an olive-green chunky-knit crew-neck sweater and khaki cargo trousers); Chen Yao (a slim Chinese male student about 20, short neat black hair slightly parted (not a mushroom cut), always wearing thin gold round metal-framed glasses, white button-up shirt, black trousers); Lin Xiao (a Chinese male college student about 20, clearly overweight with a round full face and a soft double chin, short black hair with a short textured fringe and short sides (not a thick bowl cut), clean-shaven, no glasses, wearing a dark charcoal-grey hoodie and dark blue jeans). Keep the partial figure in a light-blue shirt at the left edge. Use the reference images for faces.
People: exactly 4 people in the image; do not add anyone - only edit or replace the existing people.
Style: Photorealistic live-action film, shot on a cinema camera, natural lighting, realistic skin texture, contemporary Chinese university, 2020s. 16:9, at least 1344x768.
Avoid: subtitles, captions, any on-screen text, watermark, logo, extra people, a duplicate of any character, extra hands or limbs, characters swapping clothes or positions, hairstyle changes, glasses appearing or disappearing, sudden scene change, cuts, morphing background.
```
交回：`s08_01_0226_kf.png`


**第 2 步　图生视频**（2.6 秒有效，生成 8 秒即可）：首帧 = 第 1 步验收通过的图（`s08_01_0226_kf.png`）

```text
Shot: almost static, very slight arc.
Action: they sit in awkward silence; the chubby young man on the right looks down rubbing his hands, the others glance at each other.
Audio: silence, room tone.
Timing: everything above happens within the first 2.6 seconds; after that the people stay natural and still until the end.
People: exactly 4 people throughout; nobody enters or leaves the frame.
Consistency: the location, lighting and everyone's hair, glasses and clothes stay exactly as in the first frame.
Style: Photorealistic live-action film, shot on a cinema camera, natural lighting, realistic skin texture, contemporary Chinese university, 2020s. 16:9, 24 fps.
Avoid: subtitles, captions, any on-screen text, watermark, logo, extra people, a duplicate of any character, extra hands or limbs, characters swapping clothes or positions, hairstyle changes, glasses appearing or disappearing, sudden scene change, cuts, morphing background.
```
交回：`s08_01_0226.mp4`

---

### 16. `s08_01_0288`　王老师坐下讲体检经历（18.6 秒：A1 + A2 + B1 + B2 四段）　（优先级 P2）

- **首帧处理**：✏️ 先做第 1 步改图，交 Claude 验收后再做视频
- **成片位置**：6:41.6 起，**447 帧 = 18.6 秒**（24fps）；生成 4 条视频（A1、A2、B1、B2）
- **用户原话**：「眼神空洞迟钝 / 脸部模糊和林晓渲染的我不认识 / 这个片段的人物更是根本认不出来」
- **问题**：前段王老师眼神发直；后段林晓长络腮胡、陈瑶黑粗框眼镜、陈瑶坐到右边（白模里后段只有林晓和王老师）。
- **画面人数**：A 段开头：王老师近景，背景左边坐着陈瑶；拉开后及 B 段：左 林晓（坐着）、中 王老师（坐着），右边一把空椅子
- **镜头运动**：A1 近景；A2 缓慢拉开成两人中景；B 段固定
- **必须保持**：林晓无胡子；陈瑶只在 A 段开头的背景里，不坐到右边
- **分段衔接**：A2 首帧 = A1 视频的最后一帧；B1 首帧 = 第 1 步画的 B 图；B2 首帧 = B1 视频的最后一帧

**第 1 步　改首帧图**：出两张首帧：A＝以 01_当前首帧 为底图，王老师眼神有神、正在拉椅子坐下，背景左侧坐着陈瑶（细边圆框眼镜）；B＝以 02_当前尾帧 为底图（已核对：林晓坐左、老师坐中、右边空椅子），只按定妆照修正两人长相，确认林晓没有胡子。

A 段首帧 — 上传顺序（提示词里的 image 1、image 2… 按这个顺序）：image 1 = `01_当前首帧.png`；image 2 = `定妆照/王老师_wang.jpg`；image 3 = `定妆照/陈瑶_chen.jpg`

```text
Edit image 1. Keep the room and framing. Teacher Wang (a Chinese man in his mid 40s, short black side-parted hair, light-blue dress shirt, navy tie, dark grey trousers) is pulling a chair over to sit down in the circle, eyes alive and warm, looking at the students; behind him on the left sits Chen Yao (a slim Chinese male student about 20, short neat black hair slightly parted (not a mushroom cut), always wearing thin gold round metal-framed glasses, white button-up shirt, black trousers); at the right edge only part of a dark grey hoodie is visible.
People: exactly 3 people in the image; do not add anyone - only edit or replace the existing people.
Style: Photorealistic live-action film, shot on a cinema camera, natural lighting, realistic skin texture, contemporary Chinese university, 2020s. 16:9, at least 1344x768.
Avoid: subtitles, captions, any on-screen text, watermark, logo, extra people, a duplicate of any character, extra hands or limbs, characters swapping clothes or positions, hairstyle changes, glasses appearing or disappearing, sudden scene change, cuts, morphing background.
```
B 段首帧 — 上传顺序（提示词里的 image 1、image 2… 按这个顺序）：image 1 = `02_当前尾帧.png`；image 2 = `定妆照/林晓_lin.jpg`；image 3 = `定妆照/王老师_wang.jpg`

```text
Edit image 1. Keep the room, the chalkboard, the chairs and the framing exactly. Only make the two people match the reference images: on the left Lin Xiao (a Chinese male college student about 20, clearly overweight with a round full face and a soft double chin, short black hair with a short textured fringe and short sides (not a thick bowl cut), clean-shaven, no glasses, wearing a dark charcoal-grey hoodie and dark blue jeans) sitting on a chair (clean-shaven, no beard); in the centre Teacher Wang (a Chinese man in his mid 40s, short black side-parted hair, light-blue dress shirt, navy tie, dark grey trousers) sitting on a chair. The chair on the right stays empty.
People: exactly 2 people in the image; do not add anyone - only edit or replace the existing people.
Style: Photorealistic live-action film, shot on a cinema camera, natural lighting, realistic skin texture, contemporary Chinese university, 2020s. 16:9, at least 1344x768.
Avoid: subtitles, captions, any on-screen text, watermark, logo, extra people, a duplicate of any character, extra hands or limbs, characters swapping clothes or positions, hairstyle changes, glasses appearing or disappearing, sudden scene change, cuts, morphing background.
```
交回：`s08_01_0288_kf.png`、`s08_01_0288_kf_B.png`


**第 2 步　图生视频 · A1 段**（4.2 秒有效，生成 8 秒即可）：首帧 = 第 1 步验收通过的图（`s08_01_0288_kf.png`）

```text
Shot: medium close-up on the teacher.
Action: the teacher pulls the chair over, sits down and begins sharing calmly and sincerely, eyes alive, blinking naturally; behind him on the left sits the young man with glasses.
Dialogue: from about 0.3s, in Mandarin: "那我先来。我朋友圈里都是各种工作通知和宣传。"
Audio: his voice, room tone.
Timing: everything above happens within the first 4.2 seconds; after that the people stay natural and still until the end.
Consistency: the location, lighting and everyone's hair, glasses and clothes stay exactly as in the first frame.
Style: Photorealistic live-action film, shot on a cinema camera, natural lighting, realistic skin texture, contemporary Chinese university, 2020s. 16:9, 24 fps.
Avoid: subtitles, captions, any on-screen text, watermark, logo, extra people, a duplicate of any character, extra hands or limbs, characters swapping clothes or positions, hairstyle changes, glasses appearing or disappearing, sudden scene change, cuts, morphing background.
```
交回：`s08_01_0288_A1.mp4`

**第 2 步　图生视频 · A2 段**（4.6 秒有效，生成 8 秒即可）：首帧 = 上一段视频的最后一帧

```text
Shot: continue from the first frame; the camera slowly pulls back to a medium two-shot: the chubby young man in the dark grey hoodie seated on the left, the teacher seated in the centre, an empty chair on the right.
Action: the teacher keeps talking sincerely, his gaze moving between the students.
Dialogue: from about 0.3s, in Mandarin: "我没发过的是——我今年年初体检，查出一个小结节。"
Audio: his voice, room tone.
Timing: everything above happens within the first 4.6 seconds; after that the people stay natural and still until the end.
People: exactly 3 people throughout; nobody enters or leaves the frame.
Consistency: the location, lighting and everyone's hair, glasses and clothes stay exactly as in the first frame.
Style: Photorealistic live-action film, shot on a cinema camera, natural lighting, realistic skin texture, contemporary Chinese university, 2020s. 16:9, 24 fps.
Avoid: subtitles, captions, any on-screen text, watermark, logo, extra people, a duplicate of any character, extra hands or limbs, characters swapping clothes or positions, hairstyle changes, glasses appearing or disappearing, sudden scene change, cuts, morphing background.
```
交回：`s08_01_0288_A2.mp4`

**第 2 步　图生视频 · B1 段**（6.9 秒有效，生成 8 秒即可）：首帧 = 第 1 步的 B 段首帧（`s08_01_0288_kf_B.png`）

```text
Shot: static two-shot, continue from the first frame.
Action: the teacher keeps talking sincerely about his health scare, hands resting on his knees; Lin listens quietly and scratches his head once. Nobody changes seats.
Dialogue: from about 0.3s, in Mandarin: "等复查的那两周，我天天睡不着，把该交代的事在心里过了好几遍。"
Audio: his voice, room tone.
Timing: everything above happens within the first 6.9 seconds; after that the people stay natural and still until the end.
People: exactly 3 people throughout; nobody enters or leaves the frame.
Consistency: the location, lighting and everyone's hair, glasses and clothes stay exactly as in the first frame.
Style: Photorealistic live-action film, shot on a cinema camera, natural lighting, realistic skin texture, contemporary Chinese university, 2020s. 16:9, 24 fps.
Avoid: subtitles, captions, any on-screen text, watermark, logo, extra people, a duplicate of any character, extra hands or limbs, characters swapping clothes or positions, hairstyle changes, glasses appearing or disappearing, sudden scene change, cuts, morphing background.
```
交回：`s08_01_0288_B1.mp4`

**第 2 步　图生视频 · B2 段**（3.0 秒有效，生成 8 秒即可）：首帧 = 上一段视频的最后一帧

```text
Shot: static two-shot, continue from the first frame.
Action: the teacher gives a small relieved laugh and smiles; Lin looks up at him.
Dialogue: in Mandarin, with a light laugh at the start: "好在上周复查，是良性的。"
Audio: his voice, room tone.
Timing: everything above happens within the first 3.0 seconds; after that the people stay natural and still until the end.
People: exactly 3 people throughout; nobody enters or leaves the frame.
Consistency: the location, lighting and everyone's hair, glasses and clothes stay exactly as in the first frame.
Style: Photorealistic live-action film, shot on a cinema camera, natural lighting, realistic skin texture, contemporary Chinese university, 2020s. 16:9, 24 fps.
Avoid: subtitles, captions, any on-screen text, watermark, logo, extra people, a duplicate of any character, extra hands or limbs, characters swapping clothes or positions, hairstyle changes, glasses appearing or disappearing, sudden scene change, cuts, morphing background.
```
交回：`s08_01_0288_B2.mp4`

---

### 17. `s09_01_0442`　宿舍夜：林晓翻过手机，惊讶地看向另一张床　（优先级 P2）

- **首帧处理**：✅ 沿用当前首帧（错误出在视频阶段），直接做第 2 步
- **成片位置**：8:44.1 起，**106 帧 = 4.4 秒**（24fps）；生成 1 条视频
- **用户原话**：「头型与人物形象不一致」
- **问题**：首帧是后脑勺（没问题），转过头后被画成锅盖头、女性化的脸。
- **画面人数**：只有林晓 1 人
- **镜头运动**：轻微手持
- **必须保持**：男生、短碎发
- **上传说明**：视频这一步如工具支持参考图，请把林晓定妆照一起上传，防止转头后长相跑偏

**第 1 步**：跳过，首帧直接用素材包里的 `01_当前首帧.png`。


**第 2 步　图生视频**（4.4 秒有效，生成 8 秒即可）：首帧 = `01_当前首帧.png`

```text
Shot: close-up, subtle handheld.
Action: he flips his phone over and turns his head in surprise toward the other bed; when his face turns into view he is a chubby young MAN with short black hair and a short textured fringe (not a bowl cut), round full face.
Dialogue: from about 0.3s, with disbelief, in Mandarin: "你……居然点赞了？你不是互联网失踪人口吗？"
Setting: Chinese university dorm at night, warm desk lamp, wooden bunk.
Audio: his voice, room tone.
Timing: everything above happens within the first 4.4 seconds; after that the people stay natural and still until the end.
People: exactly 1 person throughout; nobody enters or leaves the frame.
Consistency: the location, lighting and everyone's hair, glasses and clothes stay exactly as in the first frame.
Style: Photorealistic live-action film, shot on a cinema camera, natural lighting, realistic skin texture, contemporary Chinese university, 2020s. 16:9, 24 fps.
Avoid: subtitles, captions, any on-screen text, watermark, logo, extra people, a duplicate of any character, extra hands or limbs, characters swapping clothes or positions, hairstyle changes, glasses appearing or disappearing, sudden scene change, cuts, morphing background.
```
交回：`s09_01_0442.mp4`

---

### 18. `s01_01_0676`　林晓在门边匆忙刷牙　（优先级 P3）

- **首帧处理**：✅ 沿用当前首帧（错误出在视频阶段），直接做第 2 步
- **成片位置**：0:30.6 起，**82 帧 = 3.4 秒**（24fps）；生成 1 条视频
- **用户原话**：「牙刷穿模了」
- **问题**：牙刷穿过脸颊（穿模）。首帧本身没问题。
- **画面人数**：只有林晓 1 人
- **镜头运动**：缓慢推近
- **必须保持**：牙刷始终在嘴里
- **备选**：如果试了两次都穿模，这一镜可以剪掉（3.4 秒、无台词），告诉 Claude 即可，不要继续花积分

**第 1 步**：跳过，首帧直接用素材包里的 `01_当前首帧.png`。


**第 2 步　图生视频**（3.4 秒有效，生成 8 秒即可）：首帧 = `01_当前首帧.png`

```text
Shot: slow gentle push-in, medium shot by the wall near the dorm door.
Action: the young man brushes his teeth in a hurry with a natural back-and-forth motion, the toothbrush always inside his mouth (never passing through his cheek), a little white foam at his lips; his other hand ruffles his messy hair; he looks anxious about being late.
Setting: Chinese university dorm in the morning.
Audio: brushing sound, room tone.
Timing: everything above happens within the first 3.4 seconds; after that the people stay natural and still until the end.
People: exactly 1 person throughout; nobody enters or leaves the frame.
Consistency: the location, lighting and everyone's hair, glasses and clothes stay exactly as in the first frame.
Style: Photorealistic live-action film, shot on a cinema camera, natural lighting, realistic skin texture, contemporary Chinese university, 2020s. 16:9, 24 fps.
Avoid: subtitles, captions, any on-screen text, watermark, logo, extra people, a duplicate of any character, extra hands or limbs, characters swapping clothes or positions, hairstyle changes, glasses appearing or disappearing, sudden scene change, cuts, morphing background.
```
交回：`s01_01_0676.mp4`

---

### 19. `s02_01_0606`　图书馆：林晓走到窗边蹲下，举手机拍桌面「把纸抽拿走」　（优先级 P3）

- **首帧处理**：✅ 沿用当前首帧（错误出在视频阶段），直接做第 2 步
- **成片位置**：1:34.2 起，**95 帧 = 4.0 秒**（24fps）；生成 1 条视频
- **用户原话**：「凭空变出了凳子 / 这一段空间漂移」
- **问题**：跟拍时窗前凭空多出一张小边桌，空间也在漂。首帧、尾帧都没问题，用首尾帧约束。
- **画面人数**：只有林晓 1 人
- **镜头运动**：基本固定，轻微跟随
- **必须保持**：窗前不出现新家具；结尾和尾帧一致

**第 1 步**：跳过，首帧直接用素材包里的 `01_当前首帧.png`。


**第 2 步　图生视频**（4.0 秒有效，生成 8 秒即可）：首帧 = `01_当前首帧.png`；尾帧 = `02_当前尾帧.png`（已核对可用；工具支持首尾帧时上传）

```text
Shot: steady medium-wide shot, camera almost still, slightly following him.
Action: the young man turns and walks two steps toward the bookshelves by the window, then settles down low by the window exactly as in the end frame and holds his phone up to frame the desk, frowning. No new furniture appears.
Dialogue: right from the start he murmurs in Mandarin: "嗯……稍微有点乱，把纸抽拿走。"
Setting: bright modern Chinese university library reading room, tall bookshelves, big windows, daylight. No furniture appears or moves.
Audio: his murmur, quiet library ambience.
Timing: everything above happens within the first 4.0 seconds; after that the people stay natural and still until the end.
People: exactly 1 person throughout; nobody enters or leaves the frame.
Consistency: the location, lighting and everyone's hair, glasses and clothes stay exactly as in the first frame and the end frame.
Style: Photorealistic live-action film, shot on a cinema camera, natural lighting, realistic skin texture, contemporary Chinese university, 2020s. 16:9, 24 fps.
Avoid: subtitles, captions, any on-screen text, watermark, logo, extra people, a duplicate of any character, extra hands or limbs, characters swapping clothes or positions, hairstyle changes, glasses appearing or disappearing, sudden scene change, cuts, morphing background.
```
交回：`s02_01_0606.mp4`

---

### 20. `s02_01_0852`　图书馆：林晓蹲在桌边小声问陈瑶　（优先级 P3）

- **首帧处理**：✅ 沿用当前首帧（错误出在视频阶段），直接做第 2 步
- **成片位置**：1:44.5 起，**169 帧 = 7.0 秒**（24fps）；生成 1 条视频
- **用户原话**：「窗帘凭空拉开 / 人脸替换失败」
- **问题**：背景窗帘自己拉开。首帧构图没问题（脸之后由 Claude 本地换）。
- **画面人数**：画面里只有林晓（左下角露出陈瑶白衬衫的肩膀，看不到脸）
- **镜头运动**：轻微手持
- **必须保持**：窗帘不动；只看得到林晓一个人的脸

**第 1 步**：跳过，首帧直接用素材包里的 `01_当前首帧.png`。


**第 2 步　图生视频**（7.0 秒有效，生成 8 秒即可）：首帧 = `01_当前首帧.png`

```text
Shot: close-up, subtle handheld.
Action: the young man crouches at the edge of the library table and whispers curiously toward the person just outside the left edge of the frame (only a white shirt shoulder visible in the lower left), glancing toward the far corner of the room.
Dialogue: from about 0.3s he whispers in Mandarin: "那不是周明远学长吗？大二朋友圈天天几百个赞那个，怎么后来一条都不发了？"
Setting: library reading room, tables and chairs behind him; curtains, windows and shelves stay completely still.
Audio: his whisper, quiet library ambience.
Timing: everything above happens within the first 7.0 seconds; after that the people stay natural and still until the end.
People: exactly 1 person throughout; nobody enters or leaves the frame.
Consistency: the location, lighting and everyone's hair, glasses and clothes stay exactly as in the first frame.
Style: Photorealistic live-action film, shot on a cinema camera, natural lighting, realistic skin texture, contemporary Chinese university, 2020s. 16:9, 24 fps.
Avoid: subtitles, captions, any on-screen text, watermark, logo, extra people, a duplicate of any character, extra hands or limbs, characters swapping clothes or positions, hairstyle changes, glasses appearing or disappearing, sudden scene change, cuts, morphing background.
```
交回：`s02_01_0852.mp4`

---

### 21. `s02_01_1116`　图书馆：林晓反复拿起手机刷新　（优先级 P3）

- **首帧处理**：✅ 沿用当前首帧（错误出在视频阶段），直接做第 2 步
- **成片位置**：1:55.5 起，**86 帧 = 3.6 秒**（24fps）；生成 1 条视频
- **用户原话**：「窗帘凭空拉开」
- **问题**：窗帘自己拉开。首帧没问题。
- **画面人数**：只有林晓 1 人
- **镜头运动**：轻微手持
- **必须保持**：窗帘不动

**第 1 步**：跳过，首帧直接用素材包里的 `01_当前首帧.png`。


**第 2 步　图生视频**（3.6 秒有效，生成 8 秒即可）：首帧 = `01_当前首帧.png`

```text
Shot: medium close-up, subtle handheld.
Action: the phone beside the open book lights up; he grabs it, unlocks it and smiles, puts it down, and soon picks it up again to refresh.
Setting: library reading room; the background curtains and windows stay completely still.
Audio: quiet library ambience.
Timing: everything above happens within the first 3.6 seconds; after that the people stay natural and still until the end.
People: exactly 1 person throughout; nobody enters or leaves the frame.
Consistency: the location, lighting and everyone's hair, glasses and clothes stay exactly as in the first frame.
Style: Photorealistic live-action film, shot on a cinema camera, natural lighting, realistic skin texture, contemporary Chinese university, 2020s. 16:9, 24 fps.
Avoid: subtitles, captions, any on-screen text, watermark, logo, extra people, a duplicate of any character, extra hands or limbs, characters swapping clothes or positions, hairstyle changes, glasses appearing or disappearing, sudden scene change, cuts, morphing background.
```
交回：`s02_01_1116.mp4`

---

### 22. `s05_01_0727`　食堂：林晓低头快步走向右侧的门　（优先级 P3）

- **首帧处理**：✏️ 先做第 1 步改图，交 Claude 验收后再做视频
- **成片位置**：3:36.9 起，**226 帧 = 9.4 秒**（24fps）；生成 1 条视频
- **用户原话**：「脸部侧脸完全不对劲 / 没有渲染出来门」
- **问题**：白模里门在画面右侧墙上、靠近镜头；写实画面里那面墙只有白墙，没有门。
- **画面人数**：林晓 + 远处原地站着的几个同学（不新增人物）
- **镜头运动**：全景，缓慢向右摇
- **必须保持**：门必须存在；其他人不动

**第 1 步　改首帧图**：首帧沿用 01_当前首帧.png（食堂全景），不用改。只需新画尾帧（见下）。

尾帧（另出一张） — 上传顺序（提示词里的 image 1、image 2… 按这个顺序）：image 1 = `01_当前首帧.png`；image 2 = `定妆照/林晓_lin.jpg`

```text
Edit image 1 into the END of the same shot: the camera has panned to the right; on the right-hand wall near the camera there is a clearly visible OPEN door with daylight outside; Lin Xiao (a Chinese male college student about 20, clearly overweight with a round full face and a soft double chin, short black hair with a short textured fringe and short sides (not a thick bowl cut), clean-shaven, no glasses, wearing a dark charcoal-grey hoodie and dark blue jeans) stands in the doorway seen from behind, about to walk out. The canteen tables and red stools continue in the background. Match image 2 for his build and hair.
People: exactly 3 people in the image; do not add anyone - only edit or replace the existing people.
Style: Photorealistic live-action film, shot on a cinema camera, natural lighting, realistic skin texture, contemporary Chinese university, 2020s. 16:9, at least 1344x768.
Avoid: subtitles, captions, any on-screen text, watermark, logo, extra people, a duplicate of any character, extra hands or limbs, characters swapping clothes or positions, hairstyle changes, glasses appearing or disappearing, sudden scene change, cuts, morphing background.
```
交回：`s05_01_0727_end.png`（首帧沿用 `01_当前首帧.png`，只交尾帧）


**第 2 步　图生视频**（9.4 秒有效，生成 8 秒即可）：首帧 = `01_当前首帧.png`；尾帧 = `s05_01_0727_end.png`（工具支持首尾帧时上传；不支持就只用首帧，提示词已写明结尾画面）

```text
Shot: wide shot; the camera slowly pans right to follow him.
Action: from a small group in the middle of the hall (a slim young man with fluffy hair in an olive-green sweater, and a young woman with a ponytail in a beige sweater), the chubby young man in the dark grey hoodie turns away and walks quickly with his head down toward the open door on the right-hand wall, reaching the doorway at the end; the other two stay where they are.
Setting: large Chinese university canteen with rows of white tables and red stools.
Audio: canteen ambience, footsteps.
People: exactly 3 people throughout; nobody enters or leaves the frame.
Consistency: the location, lighting and everyone's hair, glasses and clothes stay exactly as in the first frame and the end frame.
Style: Photorealistic live-action film, shot on a cinema camera, natural lighting, realistic skin texture, contemporary Chinese university, 2020s. 16:9, 24 fps.
Avoid: subtitles, captions, any on-screen text, watermark, logo, extra people, a duplicate of any character, extra hands or limbs, characters swapping clothes or positions, hairstyle changes, glasses appearing or disappearing, sudden scene change, cuts, morphing background.
```
交回：`s05_01_0727.mp4`

---

### 23. `s08_01_0735`　三人坐成一排一起笑（同学甲乙在画外笑）　（优先级 P3）

- **首帧处理**：✏️ 先做第 1 步改图，交 Claude 验收后再做视频
- **成片位置**：7:00.2 起，**74 帧 = 3.1 秒**（24fps）；生成 1 条视频
- **用户原话**：「（同场 s08_01_0226 用户报过「脸部和头型渲染的不对劲」；这一镜同一组人、同样问题）」
- **问题**：和 0226 同一组三人：陈瑶没戴眼镜，林晓头发偏厚。
- **画面人数**：正好 3 人：左 周明远、中 陈瑶、右 林晓（同学甲、乙在画外，只有笑声）
- **镜头运动**：几乎不动
- **必须保持**：三人位置和外形不变；陈瑶戴眼镜
- **衔接上一镜**：和 0226 一起做，三人外形要一致

**第 1 步　改首帧图**：以当前首帧为底图，只改：中间陈瑶戴细边金色圆框眼镜；右边林晓发型、体型按定妆照；左边周明远按定妆照。

首帧 — 上传顺序（提示词里的 image 1、image 2… 按这个顺序）：image 1 = `01_当前首帧.png`；image 2 = `定妆照/周明远_zhou.jpg`；image 3 = `定妆照/陈瑶_chen.jpg`；image 4 = `定妆照/林晓_lin.jpg`

```text
Edit image 1. Keep the room and framing. Change only the three seated students to match the reference images, from left to right: Zhou Mingyuan (a slim Chinese male student about 21, messy fluffy black hair with bangs that do not cover his eyes, no glasses, wearing an olive-green chunky-knit crew-neck sweater and khaki cargo trousers); Chen Yao (a slim Chinese male student about 20, short neat black hair slightly parted (not a mushroom cut), always wearing thin gold round metal-framed glasses, white button-up shirt, black trousers); Lin Xiao (a Chinese male college student about 20, clearly overweight with a round full face and a soft double chin, short black hair with a short textured fringe and short sides (not a thick bowl cut), clean-shaven, no glasses, wearing a dark charcoal-grey hoodie and dark blue jeans).
People: exactly 3 people in the image; do not add anyone - only edit or replace the existing people.
Style: Photorealistic live-action film, shot on a cinema camera, natural lighting, realistic skin texture, contemporary Chinese university, 2020s. 16:9, at least 1344x768.
Avoid: subtitles, captions, any on-screen text, watermark, logo, extra people, a duplicate of any character, extra hands or limbs, characters swapping clothes or positions, hairstyle changes, glasses appearing or disappearing, sudden scene change, cuts, morphing background.
```
交回：`s08_01_0735_kf.png`


**第 2 步　图生视频**（3.1 秒有效，生成 8 秒即可）：首帧 = 第 1 步验收通过的图（`s08_01_0735_kf.png`）

```text
Shot: almost static, very slight arc.
Action: the three laugh together and relax; the slim young man in the olive-green sweater pats the arm of the young man next to him.
Audio: warm laughter, including classmates laughing off-screen.
Timing: everything above happens within the first 3.1 seconds; after that the people stay natural and still until the end.
People: exactly 3 people throughout; nobody enters or leaves the frame.
Consistency: the location, lighting and everyone's hair, glasses and clothes stay exactly as in the first frame.
Style: Photorealistic live-action film, shot on a cinema camera, natural lighting, realistic skin texture, contemporary Chinese university, 2020s. 16:9, 24 fps.
Avoid: subtitles, captions, any on-screen text, watermark, logo, extra people, a duplicate of any character, extra hands or limbs, characters swapping clothes or positions, hairstyle changes, glasses appearing or disappearing, sudden scene change, cuts, morphing background.
```
交回：`s08_01_0735.mp4`

---

### 24. `s09_01_0685`　宿舍夜：林晓看着手机评论红着眼睛笑（0.9 秒）　（优先级 P3）

- **首帧处理**：✏️ 先做第 1 步改图，交 Claude 验收后再做视频
- **成片位置**：8:54.2 起，**22 帧 = 0.9 秒**（24fps）；生成 1 条视频
- **用户原话**：「（同场 s09_01_0442 用户报过「头型与人物形象不一致」；这一镜同样问题）」
- **问题**：林晓厚刘海锅盖头、脸偏女性化。
- **画面人数**：只有林晓 1 人
- **镜头运动**：轻微手持
- **必须保持**：男生、短碎发
- **备选**：只有 0.9 秒，积分紧张可以跳过（Claude 会在本地用别的办法处理）

**第 1 步　改首帧图**：以当前首帧为底图，只把头发改成定妆照的短碎发、脸型按定妆照（男生、圆脸）；暖色灯光、构图不变。

首帧 — 上传顺序（提示词里的 image 1、image 2… 按这个顺序）：image 1 = `01_当前首帧.png`；image 2 = `定妆照/林晓_lin.jpg`

```text
Edit image 1. Keep the framing, the warm lamp light and his expression. Change only his hair and face to match the reference image of Lin Xiao (a Chinese male college student about 20, clearly overweight with a round full face and a soft double chin, short black hair with a short textured fringe and short sides (not a thick bowl cut), clean-shaven, no glasses, wearing a dark charcoal-grey hoodie and dark blue jeans): a chubby young man with a round full face, short black hair with a short textured fringe (not a bowl cut).
People: exactly 1 person in the image; do not add anyone - only edit or replace the existing people.
Style: Photorealistic live-action film, shot on a cinema camera, natural lighting, realistic skin texture, contemporary Chinese university, 2020s. 16:9, at least 1344x768.
Avoid: subtitles, captions, any on-screen text, watermark, logo, extra people, a duplicate of any character, extra hands or limbs, characters swapping clothes or positions, hairstyle changes, glasses appearing or disappearing, sudden scene change, cuts, morphing background.
```
交回：`s09_01_0685_kf.png`


**第 2 步　图生视频**（0.9 秒有效，生成 8 秒即可）：首帧 = 第 1 步验收通过的图（`s09_01_0685_kf.png`）

```text
Shot: close-up, subtle handheld.
Action: looking at his phone as comments pop up, his eyes are a little wet but he smiles.
Audio: room tone.
Timing: everything above happens within the first 0.9 seconds; after that the people stay natural and still until the end.
People: exactly 1 person throughout; nobody enters or leaves the frame.
Consistency: the location, lighting and everyone's hair, glasses and clothes stay exactly as in the first frame.
Style: Photorealistic live-action film, shot on a cinema camera, natural lighting, realistic skin texture, contemporary Chinese university, 2020s. 16:9, 24 fps.
Avoid: subtitles, captions, any on-screen text, watermark, logo, extra people, a duplicate of any character, extra hands or limbs, characters swapping clothes or positions, hairstyle changes, glasses appearing or disappearing, sudden scene change, cuts, morphing background.
```
交回：`s09_01_0685.mp4`

---

### 25. `s10_00_0860`　片尾：三人勾肩搭背走远（10.7 秒，分 A/B 两段）　（优先级 P3）

- **首帧处理**：✏️ 先做第 1 步改图，交 Claude 验收后再做视频
- **成片位置**：9:49.0 起，**256 帧 = 10.7 秒**（24fps）；生成 2 条视频（A、B）
- **用户原话**：「最后的片段人物走路姿势别扭，同时场景还是过于空旷平坦」
- **问题**：三人挤在一起走路僵硬；草坪大片空白、像白模；周明远穿成深蓝 T 恤。
- **画面人数**：正好 3 个主角（远处可以有路人）
- **镜头运动**：平缓跟随
- **必须保持**：三人衣着不变；草坪有陈设和远处路人
- **分段衔接**：B 段首帧 = A 段视频的最后一帧

**第 1 步　改首帧图**：重画首帧：三人背影并排勾肩搭背（左 陈瑶、中 林晓、右 周明远，衣服按定妆照），阳光草坪上有小路、花坛、远处散步的学生和自行车，前方是教学楼和食堂。

首帧 — 上传顺序（提示词里的 image 1、image 2… 按这个顺序）：image 1 = `定妆照/陈瑶_chen.jpg`；image 2 = `定妆照/林晓_lin.jpg`；image 3 = `定妆照/周明远_zhou.jpg`

```text
Create a medium-wide shot from behind on a sunny Chinese university lawn: three friends walk away side by side with their arms over each other's shoulders - on the left Chen Yao (a slim Chinese male student about 20, short neat black hair slightly parted (not a mushroom cut), always wearing thin gold round metal-framed glasses, white button-up shirt, black trousers), in the middle Lin Xiao (a Chinese male college student about 20, clearly overweight with a round full face and a soft double chin, short black hair with a short textured fringe and short sides (not a thick bowl cut), clean-shaven, no glasses, wearing a dark charcoal-grey hoodie and dark blue jeans), on the right Zhou Mingyuan (a slim Chinese male student about 21, messy fluffy black hair with bangs that do not cover his eyes, no glasses, wearing an olive-green chunky-knit crew-neck sweater and khaki cargo trousers). The lawn has a paved footpath, flower beds, a few students strolling and bicycles in the distance, trees, and teaching buildings and a canteen ahead under a blue sky with white clouds. Match the reference images for build and hair.
People: exactly 3 people in the image; do not add anyone - only edit or replace the existing people.
Style: Photorealistic live-action film, shot on a cinema camera, natural lighting, realistic skin texture, contemporary Chinese university, 2020s. 16:9, at least 1344x768.
Avoid: subtitles, captions, any on-screen text, watermark, logo, extra people, a duplicate of any character, extra hands or limbs, characters swapping clothes or positions, hairstyle changes, glasses appearing or disappearing, sudden scene change, cuts, morphing background.
```
交回：`s10_00_0860_kf.png`


**第 2 步　图生视频 · A 段**（5.3 秒有效，生成 8 秒即可）：首帧 = 第 1 步验收通过的图（`s10_00_0860_kf.png`）

```text
Shot: smooth gentle tracking behind them.
Action: the three walk away relaxed and natural, arm in arm, chatting and laughing, with a natural walking rhythm.
Audio: light campus ambience, birds.
Timing: everything above happens within the first 5.3 seconds; after that the people stay natural and still until the end.
People: exactly 3 people throughout; nobody enters or leaves the frame.
Consistency: the location, lighting and everyone's hair, glasses and clothes stay exactly as in the first frame.
Style: Photorealistic live-action film, shot on a cinema camera, natural lighting, realistic skin texture, contemporary Chinese university, 2020s. 16:9, 24 fps.
Avoid: subtitles, captions, any on-screen text, watermark, logo, extra people, a duplicate of any character, extra hands or limbs, characters swapping clothes or positions, hairstyle changes, glasses appearing or disappearing, sudden scene change, cuts, morphing background.
```
交回：`s10_00_0860_A.mp4`

**第 2 步　图生视频 · B 段**（5.3 秒有效，生成 8 秒即可）：首帧 = 上一段视频的最后一帧

```text
Shot: continue from the first frame; the camera slows down and lets them go.
Action: they keep walking toward the canteen building, getting gradually smaller in the frame.
Audio: light campus ambience.
Timing: everything above happens within the first 5.3 seconds; after that the people stay natural and still until the end.
People: exactly 3 people throughout; nobody enters or leaves the frame.
Consistency: the location, lighting and everyone's hair, glasses and clothes stay exactly as in the first frame.
Style: Photorealistic live-action film, shot on a cinema camera, natural lighting, realistic skin texture, contemporary Chinese university, 2020s. 16:9, 24 fps.
Avoid: subtitles, captions, any on-screen text, watermark, logo, extra people, a duplicate of any character, extra hands or limbs, characters swapping clothes or positions, hairstyle changes, glasses appearing or disappearing, sudden scene change, cuts, morphing background.
```
交回：`s10_00_0860_B.mp4`
