# Gemini 重拍任务清单（由 cloud/gemini_pack.py 生成，勿手改；改 cloud/gemini_tasks.json 后重跑）

短剧《毛坯人生，精装朋友圈》共 22 个镜头需要重拍。素材包：`build/gemini_pack.zip`，每镜一个文件夹，里面有：
- 当前首帧和尾帧；
- 白模构图和动作参考；
- 定妆照；
- 当前成片的问题截图；
- 前后镜头的衔接帧；
- 任务卡。

## 省积分的流程（务必按顺序）
1. **先只做第 1 步（改首帧图）**。其中 7 镜标了「沿用当前首帧」，首帧本身没问题、错在视频阶段，直接跳过改图；其余 15 镜首帧本身就画错了（发型、体型、多出来的人、背景、连戏），必须先改，全部镜头的图一起交回。Claude 会用人脸相似度和人工检查逐张验收：人数、发型、衣着、眼镜、背景。
2. **只有验收通过的图才做第 2 步（图生视频）**。每镜先生成 1 条；不合格时，Claude 会写明具体哪一帧哪里错，再改提示词重试。
3. 视频生成 8 秒即可。比镜头短的部分 Claude 会裁掉，比镜头长的会在 1.25 倍以内慢放。声音会被替换，不用管配乐。

## 通用规则（每条提示词都已包含，修改时不要删）
- 角色外形以定妆照为准，下面的英文角色描述一字不改地复用。
- **陈瑶永远戴细边金色圆框眼镜**；林晓明显偏胖、短碎发（不是锅盖头）、不留胡子。
- 不出现字幕、文字、水印；不多人、不多手；不换衣服；镜头内不切换场景。
- 有台词的镜头，角色要用普通话亲口说出任务卡里的原句（不能改成画外音）。

## 角色描述（英文，复用）
| 角色 | 描述 |
|---|---|
| 林晓 | `Lin Xiao: a chubby Chinese male college student about 20, clearly overweight with a round full face and double chin, short black hair with a short textured fringe and short sides (NOT a thick bowl cut), clean-shaven (no beard, no stubble), no glasses, wearing a dark charcoal-grey hoodie and dark blue jeans` |
| 周明远 | `Zhou Mingyuan: a slim Chinese male student about 21, messy fluffy black hair with bangs, no glasses, wearing an olive-green chunky knit crew-neck sweater and khaki cargo trousers` |
| 陈瑶 | `Chen Yao: a slim Chinese male student about 20, short neat black hair slightly parted (NOT a mushroom cut), always wearing thin gold round metal-framed glasses (never black thick frames, never without glasses), white button-up shirt, black trousers` |
| 王老师 | `Teacher Wang: a Chinese man in his mid 40s, short black side-parted hair, light-blue dress shirt, navy tie, dark grey trousers, warm and attentive expression` |
| 林母 | `Lin's mother: a Chinese woman in her late 40s, shoulder-length straight black hair, beige knit sweater, warm smile` |

## 交回方式
文件放进一个文件夹，命名：
- `<镜头id>_kf.png`（首帧）
- `<镜头id>_end.png`（尾帧，有要求的才交）
- `<镜头id>.mp4`，分段的用 `_A` / `_B`

## 总览
| # | 优先级 | 镜头 | 成片位置 | 内容 | 长度 |
|---|---|---|---|---|---|
| 1 | P1 | `s01_01_0001` | 0:02.5 | 开场：上铺熟睡的林晓，手机不停亮 | 53 帧 / 2.2 秒 |
| 2 | P1 | `s01_01_0054` | 0:04.7 | 林晓躺着拿手机：「漂亮，点赞破百了。」 | 120 帧 / 5.0 秒 |
| 3 | P1 | `s03_02_0001` | 2:15.5 | 林母视频通话（口型必须对上） | 250 帧 / 10.4 秒 |
| 4 | P1 | `s04_00_0362` | 2:50.8 | 图书馆闭馆：门外叹气，转身坐到门前石阶 | 119 帧 / 5.0 秒 |
| 5 | P1 | `s04_00_0589` | 3:00.3 | 石阶上打字：「周末图书馆沉浸式学习八小时，充实！」 | 99 帧 / 4.1 秒 |
| 6 | P1 | `s05_01_0001` | 3:06.6 | 食堂：林晓边排队边刷手机 | 67 帧 / 2.8 秒 |
| 7 | P1 | `s07_06_0848` | 6:21.7 | 夜晚跑道：周明远走前几步回头说话 | 138 帧 / 5.8 秒 |
| 8 | P1 | `s08_01_0001` | 6:29.6 | 心理活动室全景：王老师开场讲话 | 225 帧 / 9.4 秒 |
| 9 | P1 | `s08_01_2274` | 8:04.3 | 林晓起身：「那……我也说一个。」 | 155 帧 / 6.5 秒 |
| 10 | P1 | `s09_01_1019` | 9:08.1 | 给妈妈打电话：「妈，跟你说个事儿……我这学期，挂了一门课。」 | 122 帧 / 5.1 秒 |
| 11 | P2 | `s06_01_0178` | 3:55.9 | 宿舍黄昏：陈瑶给趴在桌上的林晓放一杯水 | 82 帧 / 3.4 秒 |
| 12 | P2 | `s06_01_0446` | 4:07.0 | 宿舍：林晓抬头哭诉「陈瑶，你不懂……」 | 180 帧 / 7.5 秒 |
| 13 | P2 | `s06_01_0790` | 4:21.4 | 宿舍：陈瑶从凳子上站起，林晓双手捂脸 | 109 帧 / 4.5 秒 |
| 14 | P2 | `s08_01_0226` | 6:39.0 | 三人坐成一排沉默 | 62 帧 / 2.6 秒 |
| 15 | P2 | `s08_01_0288` | 6:41.6 | 王老师坐下讲自己的体检经历（18.6 秒，分两段） | 447 帧 / 18.6 秒 |
| 16 | P2 | `s09_01_0442` | 8:44.1 | 宿舍夜：林晓翻过手机惊讶地回头 | 106 帧 / 4.4 秒 |
| 17 | P3 | `s01_01_0676` | 0:30.6 | 林晓匆忙刷牙 | 82 帧 / 3.4 秒 |
| 18 | P3 | `s02_01_0606` | 1:34.2 | 图书馆：林晓坐低了举手机拍桌面「把纸抽拿走」 | 95 帧 / 4.0 秒 |
| 19 | P3 | `s02_01_0852` | 1:44.5 | 图书馆：林晓蹲在桌边小声说话 | 169 帧 / 7.0 秒 |
| 20 | P3 | `s02_01_1116` | 1:55.5 | 图书馆：林晓反复拿起手机刷新 | 86 帧 / 3.6 秒 |
| 21 | P3 | `s05_01_0727` | 3:36.9 | 食堂：林晓转身低头快步走向远处出口 | 226 帧 / 9.4 秒 |
| 22 | P3 | `s10_00_0860` | 9:49.0 | 片尾：三人勾肩搭背走远 | 256 帧 / 10.7 秒 |

## 待定（本地换脸后再判断）
- `s10_00_0001`：9:14 草坪远景三人：等本地重新换脸后再判断，仍认不出再加入任务
- `s10_00_0502`：9:35 三人自拍合影：同上
- `s04_00_0001`：2:37 图书馆外广场远景：人太小认不出，可选（机位推近重拍）


## 逐镜头任务卡

### 1. `s01_01_0001`　开场：上铺熟睡的林晓，手机不停亮　（优先级 P1）

- **成片位置**：0:02.5 起，**53 帧 = 2.2 秒**（24fps）
- **首帧处理**：✏️ 先重画首帧，验收后再做视频
- **用户原话**：「第1-2秒，为什么床上有林晓床下有林晓，而且这个林晓我不认识」
- **问题**：画面里出现两个林晓（床上一个、床下一个），长相也不像。
- **画面人数**：画面里只有林晓 1 个人
- **镜头运动**：固定机位（轻微手持感），不推不移
- **必须保持**：人始终躺在上铺；只有 1 个人
- **衔接下一镜**：下一镜 s01_01_0054 林晓半醒着躺在床上伸手拿手机——这一镜结束时必须还躺着
- **台词**：无（只有环境声；生成的声音会被替换，不用管）

**第 1 步　重画首帧图**（首帧本身就画错了，必须先改好、交 Claude 验收后再做视频）：重画首帧：宿舍上铺特写，林晓侧躺熟睡（盖着被子，穿深灰 T 恤），枕边的手机屏幕亮着。床下、画面其他地方不能有人。

```text
Close-up on the top bunk of a Chinese university dorm in the morning: Lin Xiao: a chubby Chinese male college student about 20, clearly overweight with a round full face and double chin, short black hair with a short textured fringe and short sides (NOT a thick bowl cut), clean-shaven (no beard, no stubble), no glasses, wearing a dark charcoal-grey hoodie and dark blue jeans lies asleep on his side under a light blanket, wearing a dark grey T-shirt instead of the hoodie; beside his pillow a smartphone screen is glowing with a notification. Only ONE person in the whole image. Soft morning sunlight through the curtains, loft bed rails, wooden desk below out of focus.
photorealistic live-action film still, shot on cinema camera, natural lighting, realistic skin texture, contemporary Chinese university campus, 2020s. no text, no subtitles, no captions, no watermark, no logo, no extra people, no duplicate person, no extra hands or limbs, no sudden scene change, no cuts, no morphing, no clothing change. 16:9, 1344x768 or larger.
```

**第 2 步　图生视频**（首帧 = 第 1 步通过验收的图）：

```text
The phone beside the sleeping young man lights up again and again with notifications; he frowns and stirs slightly in his sleep but stays lying down with eyes closed. Static camera with very subtle handheld breathing. Only one person throughout. The whole action happens within the first 2.2 seconds; after that the people hold still naturally.
Camera: 固定机位（轻微手持感），不推不移. no text, no subtitles, no captions, no watermark, no logo, no extra people, no duplicate person, no extra hands or limbs, no sudden scene change, no cuts, no morphing, no clothing change. 16:9, 24 fps.
```

**交付文件名**：`s01_01_0001_kf.png`、`s01_01_0001.mp4`


---

### 2. `s01_01_0054`　林晓躺着拿手机：「漂亮，点赞破百了。」　（优先级 P1）

- **成片位置**：0:04.7 起，**120 帧 = 5.0 秒**（24fps）
- **首帧处理**：✏️ 先重画首帧，验收后再做视频
- **用户原话**：「刚才林晓还在床上，怎么说「点赞破百了」的时候就变成在地上站着了？」
- **问题**：首帧把林晓画成站在床边（应该躺在上铺）；换脸也不像。
- **画面人数**：只有林晓 1 人
- **镜头运动**：固定机位
- **必须保持**：从头到尾躺在床上；被子、床栏和上一镜一致
- **衔接上一镜**：接上一镜（s01_01_0001）的上铺，同一套床品
- **台词**（必须由画面里的角色用普通话亲口说，字一个不能改；之后 Claude 会换成我们自己的配音并对齐口型）：
  - 约第 2.8 秒起，**林晓**（刚睡醒，压低声音，忍不住得意地偷笑）：「漂亮，点赞破百了。」

**第 1 步　重画首帧图**（首帧本身就画错了，必须先改好、交 Claude 验收后再做视频）：重画首帧：和上一镜同一张上铺、同样的被子和枕头，林晓侧躺、半睁眼，伸手去摸枕边亮着的手机。机位比上一镜稍远（中近景），能看到他上半身和床栏。

```text
Medium close-up beside the top bunk in the same dorm, morning light: Lin Xiao: a chubby Chinese male college student about 20, clearly overweight with a round full face and double chin, short black hair with a short textured fringe and short sides (NOT a thick bowl cut), clean-shaven (no beard, no stubble), no glasses, wearing a dark charcoal-grey hoodie and dark blue jeans lies on his side in bed under the blanket, half awake, eyes half open, reaching out toward the glowing phone beside his pillow. He is lying down, NOT standing. Only one person.
photorealistic live-action film still, shot on cinema camera, natural lighting, realistic skin texture, contemporary Chinese university campus, 2020s. no text, no subtitles, no captions, no watermark, no logo, no extra people, no duplicate person, no extra hands or limbs, no sudden scene change, no cuts, no morphing, no clothing change. 16:9, 1344x768 or larger.
```

**第 2 步　图生视频**（首帧 = 第 1 步通过验收的图）：

```text
Still lying in bed, the young man grabs the phone, brings it close to his face, squints at the screen, then his eyes light up and he grins smugly and says quietly in Mandarin: "漂亮，点赞破百了。" then swipes up with his thumb. He never gets out of bed. Static camera. The whole action happens within the first 5.0 seconds; after that the people hold still naturally.
Camera: static camera. no text, no subtitles, no captions, no watermark, no logo, no extra people, no duplicate person, no extra hands or limbs, no sudden scene change, no cuts, no morphing, no clothing change. 16:9, 24 fps.
```

**交付文件名**：`s01_01_0054_kf.png`、`s01_01_0054.mp4`


---

### 3. `s03_02_0001`　林母视频通话（口型必须对上）　（优先级 P1）

- **成片位置**：2:15.5 起，**250 帧 = 10.4 秒**（24fps）
- **首帧处理**：✏️ 先重画首帧，验收后再做视频
- **用户原话**：「这段口型对不上；口型那段不允许改成画外音，必须由角色亲口说出来」
- **问题**：林母侧脸、手机挡脸，口型和配音对不上（相关系数 0.09）；后半段背景变成另一个客厅。
- **画面人数**：只有林母 1 人
- **镜头运动**：手机前置摄像头视角，轻微手持晃动
- **必须保持**：全程正脸、嘴巴清楚可见；背景不换
- **口型**：两句台词都要让她用普通话亲口说（嘴型对得上这些字）。Claude 会把我们自己的配音按 Gemini 视频里的说话节奏对齐，然后量嘴型与音量的相关系数，>0.4 才收。
- **台词**（必须由画面里的角色用普通话亲口说，字一个不能改；之后 Claude 会换成我们自己的配音并对齐口型）：
  - 约第 0.3 秒起，**林母**（慈爱热情，絮絮叨叨，很高兴）：「晓晓啊，你小姨天天刷到你朋友圈，说你泡图书馆、生活又精致，让我们多跟你学学呢。」
  - 约第 7.8 秒起，**林母**（随口关心地问）：「对了，期末成绩出来了没？」

**第 1 步　重画首帧图**（首帧本身就画错了，必须先改好、交 Claude 验收后再做视频）：重画首帧：手机前置摄像头视角（视频通话画面），林母正脸看镜头，手机不在画面里挡脸；家里客厅背景，后面固定不变。造型按定妆照（及肩直发、米色毛衣），不要沿用当前首帧的短卷发和黑 V 领。

```text
Front-camera video-call view: Lin's mother: a Chinese woman in her late 40s, shoulder-length straight black hair, beige knit sweater, warm smile looks straight into the camera with a warm smile, face fully visible and well lit, framed from chest up; behind her a modest Chinese family living room in daytime (sofa, family photos, potted plant). The phone itself is NOT visible and nothing covers her face.
photorealistic live-action film still, shot on cinema camera, natural lighting, realistic skin texture, contemporary Chinese university campus, 2020s. no text, no subtitles, no captions, no watermark, no logo, no extra people, no duplicate person, no extra hands or limbs, no sudden scene change, no cuts, no morphing, no clothing change. 16:9, 1344x768 or larger.
```

**第 2 步　图生视频**（首帧 = 第 1 步通过验收的图）：

```text
Video call, she faces the camera the whole time and talks warmly and happily in Mandarin, mouth clearly visible: first "晓晓啊，你小姨天天刷到你朋友圈，说你泡图书馆、生活又精致，让我们多跟你学学呢。" then after a short pause "对了，期末成绩出来了没？" The background stays exactly the same. Slight handheld phone movement.
Camera: 手机前置摄像头视角，轻微手持晃动. no text, no subtitles, no captions, no watermark, no logo, no extra people, no duplicate person, no extra hands or limbs, no sudden scene change, no cuts, no morphing, no clothing change. 16:9, 24 fps.
```

**交付文件名**：`s03_02_0001_kf.png`、`s03_02_0001.mp4`


---

### 4. `s04_00_0362`　图书馆闭馆：门外叹气，转身坐到门前石阶　（优先级 P1）

- **成片位置**：2:50.8 起，**119 帧 = 5.0 秒**（24fps）
- **首帧处理**：✏️ 先重画首帧，验收后再做视频
- **用户原话**：「图书馆闭馆了怎么又进室内落座了？」
- **问题**：转身后背景变成室内大厅（应该一直在室外）。
- **画面人数**：只有林晓 1 人
- **镜头运动**：缓慢横摇跟随
- **必须保持**：全程室外；门始终关着
- **衔接下一镜**：下一镜 s04_00_0589 是他坐在石阶上打字的特写，背景要接上（室外、身后是图书馆外墙/玻璃门）
- **台词**：无（只有环境声；生成的声音会被替换，不用管）

**第 1 步　重画首帧图**（首帧本身就画错了，必须先改好、交 Claude 验收后再做视频）：首帧：图书馆外，紧闭的玻璃门前（门上贴着闭馆通知），林晓背对或侧对镜头站在门口；白天室外阳光。另出一张尾帧：同一地点，他坐在门前室外的石阶上掏出手机。

```text
Medium shot OUTSIDE a Chinese university library on a sunny afternoon: Lin Xiao: a chubby Chinese male college student about 20, clearly overweight with a round full face and double chin, short black hair with a short textured fringe and short sides (NOT a thick bowl cut), clean-shaven (no beard, no stubble), no glasses, wearing a dark charcoal-grey hoodie and dark blue jeans stands in front of the closed glass entrance doors with a closure notice taped on them; stone steps lead down from the doors; outdoor daylight.
photorealistic live-action film still, shot on cinema camera, natural lighting, realistic skin texture, contemporary Chinese university campus, 2020s. no text, no subtitles, no captions, no watermark, no logo, no extra people, no duplicate person, no extra hands or limbs, no sudden scene change, no cuts, no morphing, no clothing change. 16:9, 1344x768 or larger.
```

尾帧图（同一地点、同一光线、同一批人）：

```text
Same place outdoors: Lin Xiao: a chubby Chinese male college student about 20, clearly overweight with a round full face and double chin, short black hair with a short textured fringe and short sides (NOT a thick bowl cut), clean-shaven (no beard, no stubble), no glasses, wearing a dark charcoal-grey hoodie and dark blue jeans sits on the outdoor stone steps in front of the closed glass library doors, taking out his phone; sunlight, building facade behind him.
photorealistic live-action film still, shot on cinema camera, natural lighting, realistic skin texture, contemporary Chinese university campus, 2020s. no text, no subtitles, no captions, no watermark, no logo, no extra people, no duplicate person, no extra hands or limbs, no sudden scene change, no cuts, no morphing, no clothing change. 16:9.
```

**第 2 步　图生视频**（首帧 = 第 1 步通过验收的图，尾帧 = 尾帧图）：

```text
He looks at the closed doors, sighs, turns around, walks a couple of steps to the outdoor stone steps and sits down, taking out his phone. Everything stays OUTDOORS in daylight; the camera slowly pans to follow him. The whole action happens within the first 5.0 seconds; after that the people hold still naturally.
Camera: 缓慢横摇跟随. no text, no subtitles, no captions, no watermark, no logo, no extra people, no duplicate person, no extra hands or limbs, no sudden scene change, no cuts, no morphing, no clothing change. 16:9, 24 fps.
```

**交付文件名**：`s04_00_0362_kf.png`、`s04_00_0362_end.png`、`s04_00_0362.mp4`


---

### 5. `s04_00_0589`　石阶上打字：「周末图书馆沉浸式学习八小时，充实！」　（优先级 P1）

- **成片位置**：3:00.3 起，**99 帧 = 4.1 秒**（24fps）
- **首帧处理**：✏️ 先重画首帧，验收后再做视频
- **用户原话**：「下一个镜头又出来了坐到楼梯上了（且背景是室内窗框）」
- **问题**：背景是室内窗框，和上一镜接不上。
- **画面人数**：只有林晓 1 人
- **镜头运动**：轻微手持
- **必须保持**：室外背景
- **台词**（必须由画面里的角色用普通话亲口说，字一个不能改；之后 Claude 会换成我们自己的配音并对齐口型）：
  - 约第 0.3 秒起，**林晓**（一边打字一边小声念，带点心虚的轻快）：「周末图书馆沉浸式学习八小时，充实！」

**第 1 步　重画首帧图**（首帧本身就画错了，必须先改好、交 Claude 验收后再做视频）：首帧：室外石阶上林晓的特写，低头看手机，身后是图书馆外墙和紧闭的玻璃门，阳光。

```text
Close-up of Lin Xiao: a chubby Chinese male college student about 20, clearly overweight with a round full face and double chin, short black hair with a short textured fringe and short sides (NOT a thick bowl cut), clean-shaven (no beard, no stubble), no glasses, wearing a dark charcoal-grey hoodie and dark blue jeans sitting on the outdoor stone steps of the library, looking down at his phone with a slightly guilty face, face and mouth clearly visible; behind him the library's outer wall and closed glass doors in afternoon sunlight.
photorealistic live-action film still, shot on cinema camera, natural lighting, realistic skin texture, contemporary Chinese university campus, 2020s. no text, no subtitles, no captions, no watermark, no logo, no extra people, no duplicate person, no extra hands or limbs, no sudden scene change, no cuts, no morphing, no clothing change. 16:9, 1344x768 or larger.
```

**第 2 步　图生视频**（首帧 = 第 1 步通过验收的图）：

```text
He types on his phone and quietly reads aloud in Mandarin while typing, a bit guilty but trying to sound upbeat: "周末图书馆沉浸式学习八小时，充实！" Subtle handheld close-up, background stays outdoors. The whole action happens within the first 4.1 seconds; after that the people hold still naturally.
Camera: 轻微手持. no text, no subtitles, no captions, no watermark, no logo, no extra people, no duplicate person, no extra hands or limbs, no sudden scene change, no cuts, no morphing, no clothing change. 16:9, 24 fps.
```

**交付文件名**：`s04_00_0589_kf.png`、`s04_00_0589.mp4`


---

### 6. `s05_01_0001`　食堂：林晓边排队边刷手机　（优先级 P1）

- **成片位置**：3:06.6 起，**67 帧 = 2.8 秒**（24fps）
- **首帧处理**：✏️ 先重画首帧，验收后再做视频
- **用户原话**：「这个片段又错误的渲染出了两个林晓」
- **问题**：身后排队的人被画成和林晓一样的深灰卫衣、同样体型（第二个林晓）。
- **画面人数**：林晓 + 身后 1 个排队的同学（必须一眼看出不是林晓）
- **镜头运动**：缓慢推近
- **必须保持**：身后的人始终是那个清瘦的牛仔夹克同学
- **台词**：无（只有环境声；生成的声音会被替换，不用管）

**第 1 步　重画首帧图**（首帧本身就画错了，必须先改好、交 Claude 验收后再做视频）：重画首帧：林晓站在食堂桌边双手拿手机低头刷；身后排队的同学明显不同：清瘦，白 T 恤外套浅蓝牛仔夹克，背黑色双肩包，短寸头。

```text
Medium shot in a busy Chinese university canteen: Lin Xiao: a chubby Chinese male college student about 20, clearly overweight with a round full face and double chin, short black hair with a short textured fringe and short sides (NOT a thick bowl cut), clean-shaven (no beard, no stubble), no glasses, wearing a dark charcoal-grey hoodie and dark blue jeans stands beside a canteen table holding his phone in both hands, looking down and scrolling. Behind him in the queue stands a DIFFERENT student who looks nothing like him: slim, buzz cut, white T-shirt under a light-blue denim jacket, black backpack.
photorealistic live-action film still, shot on cinema camera, natural lighting, realistic skin texture, contemporary Chinese university campus, 2020s. no text, no subtitles, no captions, no watermark, no logo, no extra people, no duplicate person, no extra hands or limbs, no sudden scene change, no cuts, no morphing, no clothing change. 16:9, 1344x768 or larger.
```

**第 2 步　图生视频**（首帧 = 第 1 步通过验收的图）：

```text
He scrolls on his phone with his thumb, absorbed; the student behind him waits in the queue and looks around. Slow push-in. The whole action happens within the first 2.8 seconds; after that the people hold still naturally.
Camera: 缓慢推近. no text, no subtitles, no captions, no watermark, no logo, no extra people, no duplicate person, no extra hands or limbs, no sudden scene change, no cuts, no morphing, no clothing change. 16:9, 24 fps.
```

**交付文件名**：`s05_01_0001_kf.png`、`s05_01_0001.mp4`


---

### 7. `s07_06_0848`　夜晚跑道：周明远走前几步回头说话　（优先级 P1）

- **成片位置**：6:21.7 起，**138 帧 = 5.8 秒**（24fps）
- **首帧处理**：✅ 沿用当前首帧，只重做视频
- **用户原话**：「这一片段又出现了严重的快进与空间扭曲 / 脸部、服饰等都出现严重意外」
- **问题**：镜头运动太大，模型中途重画场景：周明远的毛衣变成林晓的连帽衫，两人身份对调，树和跑道也在跳。
- **画面人数**：正好 2 人
- **镜头运动**：固定机位（原来跟拍幅度 53.9，太大）
- **必须保持**：两人衣服、站位不对调；背景不跳
- **台词**（必须由画面里的角色用普通话亲口说，字一个不能改；之后 Claude 会换成我们自己的配音并对齐口型）：
  - 约第 0.3 秒起，**周明远**（轻松地笑着说，语速放慢）：「朋友圈，就是个橱窗。别把它当成了家。」

**第 1 步　首帧：直接沿用素材包里的 01_当前首帧.png，不用改图**（这一镜首帧本身没问题，错误出在生成视频时；省掉改图的积分）。如需微调可参考下面的描述：

```text
Medium shot on a university running track at night under floodlights: on the left Lin Xiao: a chubby Chinese male college student about 20, clearly overweight with a round full face and double chin, short black hair with a short textured fringe and short sides (NOT a thick bowl cut), clean-shaven (no beard, no stubble), no glasses, wearing a dark charcoal-grey hoodie and dark blue jeans stands still; on the right Zhou Mingyuan: a slim Chinese male student about 21, messy fluffy black hair with bangs, no glasses, wearing an olive-green chunky knit crew-neck sweater and khaki cargo trousers stands beside him; red track with white lane lines, green field and trees behind.
photorealistic live-action film still, shot on cinema camera, natural lighting, realistic skin texture, contemporary Chinese university campus, 2020s. no text, no subtitles, no captions, no watermark, no logo, no extra people, no duplicate person, no extra hands or limbs, no sudden scene change, no cuts, no morphing, no clothing change. 16:9, 1344x768 or larger.
```

**第 2 步　图生视频**（首帧 = 第 1 步通过验收的图）：

```text
Zhou walks a few steps ahead, then turns back to face the camera and says calmly in Mandarin to Lin, who stands still on the left. Both keep their own clothes the whole time. Static camera, the background does not change. Zhou says in Mandarin: "朋友圈，就是个橱窗。别把它当成了家。" The whole action happens within the first 5.8 seconds; after that the people hold still naturally.
Camera: 固定机位（原来跟拍幅度 53.9，太大）. no text, no subtitles, no captions, no watermark, no logo, no extra people, no duplicate person, no extra hands or limbs, no sudden scene change, no cuts, no morphing, no clothing change. 16:9, 24 fps.
```

**交付文件名**：`s07_06_0848_kf.png`、`s07_06_0848.mp4`


---

### 8. `s08_01_0001`　心理活动室全景：王老师开场讲话　（优先级 P1）

- **成片位置**：6:29.6 起，**225 帧 = 9.4 秒**（24fps）
- **首帧处理**：✏️ 先重画首帧，验收后再做视频
- **用户原话**：「这个片段对人物的渲染出现严重失误，无论是身材服饰还是脸部和头型」
- **问题**：全景人太小；林晓被画成清瘦、深蓝 T 恤；陈瑶蘑菇头。
- **画面人数**：王老师站着 + 围坐的学生：从左到右 同学乙（女）、林晓、周明远、陈瑶，共 5 人
- **镜头运动**：非常缓慢推近
- **必须保持**：人数、座位、衣着全程不变
- **口型**：王老师这段台词（见台词表）由他说；全景人小，口型要求不高，但嘴要在动
- **台词**（必须由画面里的角色用普通话亲口说，字一个不能改；之后 Claude 会换成我们自己的配音并对齐口型）：
  - 约第 0.3 秒起，**王老师**（温和亲切，笑着说）：「最近年级群挺热闹的。今天没有讲座，没有点名。大家来聊聊，你们朋友圈里，绝对没发过的事情。谁先来？」

**第 1 步　重画首帧图**（首帧本身就画错了，必须先改好、交 Claude 验收后再做视频）：重画首帧：机位比现在推近一点（人物更大），座位从左到右写死：女生同学乙、林晓（胖、深灰连帽衫）、周明远（橄榄绿毛衣、蓬松头发）、陈瑶（白衬衫、圆框眼镜）；王老师站在中间偏右、面向学生。

```text
Wide-medium shot of a small classroom used for a sharing session, chairs in a circle, green chalkboard, soft daylight: Teacher Wang (Teacher Wang: a Chinese man in his mid 40s, short black side-parted hair, light-blue dress shirt, navy tie, dark grey trousers, warm and attentive expression) stands in the middle smiling and talking; seated from left to right: a female student with long black hair in a white top, Lin Xiao: a chubby Chinese male college student about 20, clearly overweight with a round full face and double chin, short black hair with a short textured fringe and short sides (NOT a thick bowl cut), clean-shaven (no beard, no stubble), no glasses, wearing a dark charcoal-grey hoodie and dark blue jeans, Zhou Mingyuan: a slim Chinese male student about 21, messy fluffy black hair with bangs, no glasses, wearing an olive-green chunky knit crew-neck sweater and khaki cargo trousers, Chen Yao: a slim Chinese male student about 20, short neat black hair slightly parted (NOT a mushroom cut), always wearing thin gold round metal-framed glasses (never black thick frames, never without glasses), white button-up shirt, black trousers. Exactly these five people.
photorealistic live-action film still, shot on cinema camera, natural lighting, realistic skin texture, contemporary Chinese university campus, 2020s. no text, no subtitles, no captions, no watermark, no logo, no extra people, no duplicate person, no extra hands or limbs, no sudden scene change, no cuts, no morphing, no clothing change. 16:9, 1344x768 or larger.
```

**第 2 步　图生视频**（首帧 = 第 1 步通过验收的图）：

```text
The teacher talks warmly to the seated students with open hand gestures, looking from one to another and blinking naturally; the students listen. Very slow push-in. The teacher says in Mandarin: "最近年级群挺热闹的。今天没有讲座，没有点名。大家来聊聊，你们朋友圈里，绝对没发过的事情。谁先来？"
Camera: 非常缓慢推近. no text, no subtitles, no captions, no watermark, no logo, no extra people, no duplicate person, no extra hands or limbs, no sudden scene change, no cuts, no morphing, no clothing change. 16:9, 24 fps.
```

**交付文件名**：`s08_01_0001_kf.png`、`s08_01_0001.mp4`


---

### 9. `s08_01_2274`　林晓起身：「那……我也说一个。」　（优先级 P1）

- **成片位置**：8:04.3 起，**155 帧 = 6.5 秒**（24fps）
- **首帧处理**：✅ 沿用当前首帧，只重做视频
- **用户原话**：「前后人物背景出现了不一致的地方」
- **问题**：同一镜头里背景一直变（木门出现又消失、红海报和黑板换位、新旧背景叠影），林晓从坐着突变成站着；陈瑶前半段没戴眼镜。
- **画面人数**：林晓 + 左边站着的陈瑶（右下角可露出王老师的肩）
- **镜头运动**：固定机位
- **必须保持**：背景不变、无门；陈瑶全程戴眼镜
- **台词**（必须由画面里的角色用普通话亲口说，字一个不能改；之后 Claude 会换成我们自己的配音并对齐口型）：
  - 约第 0.3 秒起，**林晓**（紧张，声音有点抖，鼓起勇气）：「那……我也说一个。上周六图书馆闭馆，我发的那张，是上周的旧照片。」

**第 1 步　首帧：直接沿用素材包里的 01_当前首帧.png，不用改图**（这一镜首帧本身没问题，错误出在生成视频时；省掉改图的积分）。如需微调可参考下面的描述：

```text
Medium shot in the meeting room: Lin Xiao: a chubby Chinese male college student about 20, clearly overweight with a round full face and double chin, short black hair with a short textured fringe and short sides (NOT a thick bowl cut), clean-shaven (no beard, no stubble), no glasses, wearing a dark charcoal-grey hoodie and dark blue jeans sits on a chair about to stand up, gripping the hem of his hoodie; Chen Yao: a slim Chinese male student about 20, short neat black hair slightly parted (NOT a mushroom cut), always wearing thin gold round metal-framed glasses (never black thick frames, never without glasses), white button-up shirt, black trousers stands beside him on the left; on the wall behind them a red poster on the left and a green chalkboard on the right; no door.
photorealistic live-action film still, shot on cinema camera, natural lighting, realistic skin texture, contemporary Chinese university campus, 2020s. no text, no subtitles, no captions, no watermark, no logo, no extra people, no duplicate person, no extra hands or limbs, no sudden scene change, no cuts, no morphing, no clothing change. 16:9, 1344x768 or larger.
```

尾帧图（同一地点、同一光线、同一批人）：

```text
Same framing and same background (red poster left, chalkboard right, no door): Lin Xiao: a chubby Chinese male college student about 20, clearly overweight with a round full face and double chin, short black hair with a short textured fringe and short sides (NOT a thick bowl cut), clean-shaven (no beard, no stubble), no glasses, wearing a dark charcoal-grey hoodie and dark blue jeans is now standing, gripping the hem of his hoodie, speaking nervously; Chen Yao: a slim Chinese male student about 20, short neat black hair slightly parted (NOT a mushroom cut), always wearing thin gold round metal-framed glasses (never black thick frames, never without glasses), white button-up shirt, black trousers still stands on the left.
photorealistic live-action film still, shot on cinema camera, natural lighting, realistic skin texture, contemporary Chinese university campus, 2020s. no text, no subtitles, no captions, no watermark, no logo, no extra people, no duplicate person, no extra hands or limbs, no sudden scene change, no cuts, no morphing, no clothing change. 16:9.
```

**第 2 步　图生视频**（首帧 = 第 1 步通过验收的图，尾帧 = 尾帧图）：

```text
Lin stands up from his chair gripping the hem of his hoodie and says nervously, voice a little shaky, in Mandarin: "那……我也说一个。上周六图书馆闭馆，我发的那张，是上周的旧照片。" Chen stands still beside him. Static camera, the background never changes. The whole action happens within the first 6.5 seconds; after that the people hold still naturally.
Camera: static camera. no text, no subtitles, no captions, no watermark, no logo, no extra people, no duplicate person, no extra hands or limbs, no sudden scene change, no cuts, no morphing, no clothing change. 16:9, 24 fps.
```

**交付文件名**：`s08_01_2274_kf.png`、`s08_01_2274_end.png`、`s08_01_2274.mp4`


---

### 10. `s09_01_1019`　给妈妈打电话：「妈，跟你说个事儿……我这学期，挂了一门课。」　（优先级 P1）

- **成片位置**：9:08.1 起，**122 帧 = 5.1 秒**（24fps）
- **首帧处理**：✏️ 先重画首帧，验收后再做视频
- **用户原话**：「上一个片段还是耳边举着手机，下个片段不但场景发生了变化而且手机又变为眼前托着了，此外后面的片段角色的右手渲染在了肩膀上」
- **问题**：和上一镜（s09_01_0918 贴耳打电话）连戏断了：背景换了、手机拿到眼前；还多出一只搭在肩上的手。
- **画面人数**：只有林晓 1 人，只有两只手
- **镜头运动**：轻微手持
- **必须保持**：手机一直贴耳；背景和上一镜一致；没有多余的手
- **衔接上一镜**：上一镜 s09_01_0918 的最后一帧在素材包里（前一镜末帧.jpg），照它的背景和姿势画
- **台词**（必须由画面里的角色用普通话亲口说，字一个不能改；之后 Claude 会换成我们自己的配音并对齐口型）：
  - 约第 0.3 秒起，**林晓**（紧张，停顿，终于说出口）：「妈，跟你说个事儿……我这学期，挂了一门课。」

**第 1 步　重画首帧图**（首帧本身就画错了，必须先改好、交 Claude 验收后再做视频）：首帧必须接上一镜：同样的上铺木板和暖色灯光背景，右手把手机贴在右耳；左手放在腿上；不出现第三只手。

```text
Close-up continuing the previous shot: Lin Xiao: a chubby Chinese male college student about 20, clearly overweight with a round full face and double chin, short black hair with a short textured fringe and short sides (NOT a thick bowl cut), clean-shaven (no beard, no stubble), no glasses, wearing a dark charcoal-grey hoodie and dark blue jeans sits under the wooden top bunk in warm lamp light, holding his phone to his RIGHT ear with his right hand, his left hand resting on his lap, nervous; same background as the previous shot (wooden bunk board, warm light).
photorealistic live-action film still, shot on cinema camera, natural lighting, realistic skin texture, contemporary Chinese university campus, 2020s. no text, no subtitles, no captions, no watermark, no logo, no extra people, no duplicate person, no extra hands or limbs, no sudden scene change, no cuts, no morphing, no clothing change. 16:9, 1344x768 or larger.
```

**第 2 步　图生视频**（首帧 = 第 1 步通过验收的图）：

```text
Still holding the phone to his right ear, he hesitates, then says nervously in Mandarin: "妈，跟你说个事儿……我这学期，挂了一门课。" He keeps the phone at his ear the whole time. Only his own two hands. Subtle handheld camera. The whole action happens within the first 5.1 seconds; after that the people hold still naturally.
Camera: 轻微手持. no text, no subtitles, no captions, no watermark, no logo, no extra people, no duplicate person, no extra hands or limbs, no sudden scene change, no cuts, no morphing, no clothing change. 16:9, 24 fps.
```

**交付文件名**：`s09_01_1019_kf.png`、`s09_01_1019.mp4`


---

### 11. `s06_01_0178`　宿舍黄昏：陈瑶给趴在桌上的林晓放一杯水　（优先级 P2）

- **成片位置**：3:55.9 起，**82 帧 = 3.4 秒**（24fps）
- **首帧处理**：✏️ 先重画首帧，验收后再做视频
- **用户原话**：「林晓的头型不对」
- **问题**：林晓被画成厚重锅盖头。
- **画面人数**：正好 2 人：林晓、陈瑶
- **镜头运动**：缓慢小幅移动
- **必须保持**：林晓发型、陈瑶眼镜全程一致
- **台词**：无（只有环境声；生成的声音会被替换，不用管）

**第 1 步　重画首帧图**（首帧本身就画错了，必须先改好、交 Claude 验收后再做视频）：沿用当前首帧构图（俯拍），只改林晓发型为定妆照的短碎发；陈瑶戴细边金色圆框眼镜、白衬衫。

```text
High-angle shot inside a dorm at dusk lit by one warm desk lamp: Lin Xiao: a chubby Chinese male college student about 20, clearly overweight with a round full face and double chin, short black hair with a short textured fringe and short sides (NOT a thick bowl cut), clean-shaven (no beard, no stubble), no glasses, wearing a dark charcoal-grey hoodie and dark blue jeans sits slumped over the far desk under the loft bed; in the foreground Chen Yao: a slim Chinese male student about 20, short neat black hair slightly parted (NOT a mushroom cut), always wearing thin gold round metal-framed glasses (never black thick frames, never without glasses), white button-up shirt, black trousers walks toward that desk holding a glass of water, his back half to the camera.
photorealistic live-action film still, shot on cinema camera, natural lighting, realistic skin texture, contemporary Chinese university campus, 2020s. no text, no subtitles, no captions, no watermark, no logo, no extra people, no duplicate person, no extra hands or limbs, no sudden scene change, no cuts, no morphing, no clothing change. 16:9, 1344x768 or larger.
```

**第 2 步　图生视频**（首帧 = 第 1 步通过验收的图）：

```text
Chen walks over and quietly places the glass of water on the desk beside Lin, then stands beside him; Lin stays slumped. Slow gentle camera move. The whole action happens within the first 3.4 seconds; after that the people hold still naturally.
Camera: 缓慢小幅移动. no text, no subtitles, no captions, no watermark, no logo, no extra people, no duplicate person, no extra hands or limbs, no sudden scene change, no cuts, no morphing, no clothing change. 16:9, 24 fps.
```

**交付文件名**：`s06_01_0178_kf.png`、`s06_01_0178.mp4`


---

### 12. `s06_01_0446`　宿舍：林晓抬头哭诉「陈瑶，你不懂……」　（优先级 P2）

- **成片位置**：4:07.0 起，**180 帧 = 7.5 秒**（24fps）
- **首帧处理**：✏️ 先重画首帧，验收后再做视频
- **用户原话**：「林晓的头型不对」
- **问题**：锅盖头。
- **画面人数**：只有林晓 1 人
- **镜头运动**：轻微手持
- **必须保持**：发型短碎发
- **台词**（必须由画面里的角色用普通话亲口说，字一个不能改；之后 Claude 会换成我们自己的配音并对齐口型）：
  - 约第 0.3 秒起，**林晓**（哽咽，声音嘶哑，带着哭腔）：「陈瑶，你不懂。我在大家眼里，现在就是一个彻头彻尾的笑话，一个虚伪的人。」

**第 1 步　重画首帧图**（首帧本身就画错了，必须先改好、交 Claude 验收后再做视频）：首帧：林晓趴在桌上只露出头顶（短碎发，不是锅盖头），暖色台灯。

```text
Close-up of Lin Xiao: a chubby Chinese male college student about 20, clearly overweight with a round full face and double chin, short black hair with a short textured fringe and short sides (NOT a thick bowl cut), clean-shaven (no beard, no stubble), no glasses, wearing a dark charcoal-grey hoodie and dark blue jeans alone with his head down on the desk, at first only the top of his short black hair visible, warm desk lamp light, dorm at dusk.
photorealistic live-action film still, shot on cinema camera, natural lighting, realistic skin texture, contemporary Chinese university campus, 2020s. no text, no subtitles, no captions, no watermark, no logo, no extra people, no duplicate person, no extra hands or limbs, no sudden scene change, no cuts, no morphing, no clothing change. 16:9, 1344x768 or larger.
```

**第 2 步　图生视频**（首帧 = 第 1 步通过验收的图）：

```text
He slowly lifts his head and looks toward the right, eyes puffy and wet from crying, and says in a hoarse, choked voice in Mandarin: "陈瑶，你不懂。我在大家眼里，现在就是一个彻头彻尾的笑话，一个虚伪的人。" then lowers his head again. Subtle handheld camera.
Camera: 轻微手持. no text, no subtitles, no captions, no watermark, no logo, no extra people, no duplicate person, no extra hands or limbs, no sudden scene change, no cuts, no morphing, no clothing change. 16:9, 24 fps.
```

**交付文件名**：`s06_01_0446_kf.png`、`s06_01_0446.mp4`


---

### 13. `s06_01_0790`　宿舍：陈瑶从凳子上站起，林晓双手捂脸　（优先级 P2）

- **成片位置**：4:21.4 起，**109 帧 = 4.5 秒**（24fps）
- **首帧处理**：✏️ 先重画首帧，验收后再做视频
- **用户原话**：「陈瑶的头型不对」
- **问题**：陈瑶被画成厚重蘑菇头；衬衫口袋上有奇怪的黑点。
- **画面人数**：正好 2 人
- **镜头运动**：缓慢移动
- **必须保持**：白衬衫干净；陈瑶眼镜不消失
- **台词**：无（只有环境声；生成的声音会被替换，不用管）

**第 1 步　重画首帧图**（首帧本身就画错了，必须先改好、交 Claude 验收后再做视频）：沿用当前首帧构图，陈瑶改成短发、细边金色圆框眼镜、干净白衬衫；林晓短碎发。

```text
Medium shot in the dorm at dusk: Chen Yao: a slim Chinese male student about 20, short neat black hair slightly parted (NOT a mushroom cut), always wearing thin gold round metal-framed glasses (never black thick frames, never without glasses), white button-up shirt, black trousers sits on a stool beside the desk; Lin Xiao: a chubby Chinese male college student about 20, clearly overweight with a round full face and double chin, short black hair with a short textured fringe and short sides (NOT a thick bowl cut), clean-shaven (no beard, no stubble), no glasses, wearing a dark charcoal-grey hoodie and dark blue jeans sits at the desk under the loft bed covering his face with both hands; warm lamp light, clean white shirt without any marks.
photorealistic live-action film still, shot on cinema camera, natural lighting, realistic skin texture, contemporary Chinese university campus, 2020s. no text, no subtitles, no captions, no watermark, no logo, no extra people, no duplicate person, no extra hands or limbs, no sudden scene change, no cuts, no morphing, no clothing change. 16:9, 1344x768 or larger.
```

**第 2 步　图生视频**（首帧 = 第 1 步通过验收的图）：

```text
Chen stands up from the stool and looks at Lin with concern; Lin keeps his face covered with both hands. Slow camera move. The whole action happens within the first 4.5 seconds; after that the people hold still naturally.
Camera: 缓慢移动. no text, no subtitles, no captions, no watermark, no logo, no extra people, no duplicate person, no extra hands or limbs, no sudden scene change, no cuts, no morphing, no clothing change. 16:9, 24 fps.
```

**交付文件名**：`s06_01_0790_kf.png`、`s06_01_0790.mp4`


---

### 14. `s08_01_0226`　三人坐成一排沉默　（优先级 P2）

- **成片位置**：6:39.0 起，**62 帧 = 2.6 秒**（24fps）
- **首帧处理**：✏️ 先重画首帧，验收后再做视频
- **用户原话**：「脸部和头型渲染的不对劲」
- **问题**：林晓不够胖、长相不像；陈瑶偏锅盖头；周明远头发遮眼。
- **画面人数**：3 个学生 + 左边缘露出半个王老师
- **镜头运动**：几乎不动
- **必须保持**：三人位置和外形不变
- **台词**：无（只有环境声；生成的声音会被替换，不用管）

**第 1 步　重画首帧图**（首帧本身就画错了，必须先改好、交 Claude 验收后再做视频）：沿用当前构图，按定妆照改三人：左 周明远、中 陈瑶（圆框眼镜）、右 林晓（明显偏胖）。

```text
Medium shot of three students seated on chairs in a plain meeting room, looking at each other in silence, from left to right: Zhou Mingyuan: a slim Chinese male student about 21, messy fluffy black hair with bangs, no glasses, wearing an olive-green chunky knit crew-neck sweater and khaki cargo trousers; Chen Yao: a slim Chinese male student about 20, short neat black hair slightly parted (NOT a mushroom cut), always wearing thin gold round metal-framed glasses (never black thick frames, never without glasses), white button-up shirt, black trousers; Lin Xiao: a chubby Chinese male college student about 20, clearly overweight with a round full face and double chin, short black hair with a short textured fringe and short sides (NOT a thick bowl cut), clean-shaven (no beard, no stubble), no glasses, wearing a dark charcoal-grey hoodie and dark blue jeans looking down and rubbing his hands. A person in a light-blue shirt is partly visible at the left edge.
photorealistic live-action film still, shot on cinema camera, natural lighting, realistic skin texture, contemporary Chinese university campus, 2020s. no text, no subtitles, no captions, no watermark, no logo, no extra people, no duplicate person, no extra hands or limbs, no sudden scene change, no cuts, no morphing, no clothing change. 16:9, 1344x768 or larger.
```

**第 2 步　图生视频**（首帧 = 第 1 步通过验收的图）：

```text
They sit in awkward silence; Lin looks down rubbing his hands, the others glance at each other. Almost static camera with a very slight arc. The whole action happens within the first 2.6 seconds; after that the people hold still naturally.
Camera: 几乎不动. no text, no subtitles, no captions, no watermark, no logo, no extra people, no duplicate person, no extra hands or limbs, no sudden scene change, no cuts, no morphing, no clothing change. 16:9, 24 fps.
```

**交付文件名**：`s08_01_0226_kf.png`、`s08_01_0226.mp4`


---

### 15. `s08_01_0288`　王老师坐下讲自己的体检经历（18.6 秒，分两段）　（优先级 P2）

- **成片位置**：6:41.6 起，**447 帧 = 18.6 秒**（24fps）；A 段 = 第 0～210 帧（8.8 秒）；B 段 = 第 211～446 帧（9.8 秒）。每段生成一条 8 秒视频，Claude 会慢放到所需长度（≤1.25 倍）。
- **首帧处理**：✏️ 先重画首帧，验收后再做视频
- **用户原话**：「眼神空洞迟钝 / 脸部模糊和林晓渲染的我不认识 / 这个片段的人物更是根本认不出来」
- **问题**：前段王老师近景眼神发直、眼珠不动；后段林晓长络腮胡、陈瑶黑粗框眼镜、长相都不像；陈瑶中途换座位。
- **画面人数**：前段：王老师近景，背景可见陈瑶；后段：王老师坐中间，林晓在左（站着，双手背后），陈瑶在右
- **镜头运动**：固定或极小移动
- **必须保持**：陈瑶座位不换；林晓无胡子
- **台词**（必须由画面里的角色用普通话亲口说，字一个不能改；之后 Claude 会换成我们自己的配音并对齐口型）：
  - 约第 0.3 秒起，**王老师**（轻松地开头，后半句变得认真）：「那我先来。我朋友圈里都是各种工作通知和宣传。我没发过的是——我今年年初体检，查出一个小结节。」
  - 约第 9.1 秒起，**王老师**（真诚坦然，最后释然地笑）：「等复查的那两周，我天天睡不着，把该交代的事在心里过了好几遍。[laughter]好在上周复查，是良性的。」

**第 1 步　重画首帧图**（首帧本身就画错了，必须先改好、交 Claude 验收后再做视频）：出两张首帧：A 段王老师中近景（拉椅子坐进圈里），B 段三人中景（左林晓、中王老师、右陈瑶，林晓不留胡子、陈瑶细边圆框眼镜）。

```text
A: Medium close-up: Teacher Wang: a Chinese man in his mid 40s, short black side-parted hair, light-blue dress shirt, navy tie, dark grey trousers, warm and attentive expression pulls a chair over and sits down in the circle, face clearly visible, eyes alive; behind him on the left sits Chen Yao: a slim Chinese male student about 20, short neat black hair slightly parted (NOT a mushroom cut), always wearing thin gold round metal-framed glasses (never black thick frames, never without glasses), white button-up shirt, black trousers. | B: Medium shot in front of the green chalkboard: Teacher Wang: a Chinese man in his mid 40s, short black side-parted hair, light-blue dress shirt, navy tie, dark grey trousers, warm and attentive expression sits in the middle talking; on the left Lin Xiao: a chubby Chinese male college student about 20, clearly overweight with a round full face and double chin, short black hair with a short textured fringe and short sides (NOT a thick bowl cut), clean-shaven (no beard, no stubble), no glasses, wearing a dark charcoal-grey hoodie and dark blue jeans stands with his hands behind his back; on the right Chen Yao: a slim Chinese male student about 20, short neat black hair slightly parted (NOT a mushroom cut), always wearing thin gold round metal-framed glasses (never black thick frames, never without glasses), white button-up shirt, black trousers sits listening.
photorealistic live-action film still, shot on cinema camera, natural lighting, realistic skin texture, contemporary Chinese university campus, 2020s. no text, no subtitles, no captions, no watermark, no logo, no extra people, no duplicate person, no extra hands or limbs, no sudden scene change, no cuts, no morphing, no clothing change. 16:9, 1344x768 or larger.
```

**第 2 步　图生视频**（首帧 = 第 1 步通过验收的图）：

```text
A: The teacher sits down and starts sharing calmly and sincerely, his gaze moving between the students, blinking naturally, gentle expressions. | B: The teacher keeps talking sincerely about his health scare; Lin and Chen listen quietly; nobody changes seats. Static camera. A: he says in Mandarin: "那我先来。我朋友圈里都是各种工作通知和宣传。我没发过的是——我今年年初体检，查出一个小结节。" B: he says in Mandarin with a light laugh in the middle: "等复查的那两周，我天天睡不着，把该交代的事在心里过了好几遍。[laughter]好在上周复查，是良性的。"
Camera: 固定或极小移动. no text, no subtitles, no captions, no watermark, no logo, no extra people, no duplicate person, no extra hands or limbs, no sudden scene change, no cuts, no morphing, no clothing change. 16:9, 24 fps.
```

**交付文件名**：`s08_01_0288_kf.png`、`s08_01_0288_A / _B.mp4`


---

### 16. `s09_01_0442`　宿舍夜：林晓翻过手机惊讶地回头　（优先级 P2）

- **成片位置**：8:44.1 起，**106 帧 = 4.4 秒**（24fps）
- **首帧处理**：✅ 沿用当前首帧，只重做视频
- **用户原话**：「头型与人物形象不一致」
- **问题**：林晓又是锅盖头，脸偏女性化。
- **画面人数**：只有林晓 1 人
- **镜头运动**：轻微手持
- **必须保持**：男生、短碎发
- **台词**（必须由画面里的角色用普通话亲口说，字一个不能改；之后 Claude 会换成我们自己的配音并对齐口型）：
  - 约第 0.3 秒起，**林晓**（惊讶又惊喜）：「你……居然点赞了？你不是互联网失踪人口吗？」

**第 1 步　首帧：直接沿用素材包里的 01_当前首帧.png，不用改图**（这一镜首帧本身没问题，错误出在生成视频时；省掉改图的积分）。如需微调可参考下面的描述：

```text
Close-up at night in the dorm, warm lamp light: Lin Xiao: a chubby Chinese male college student about 20, clearly overweight with a round full face and double chin, short black hair with a short textured fringe and short sides (NOT a thick bowl cut), clean-shaven (no beard, no stubble), no glasses, wearing a dark charcoal-grey hoodie and dark blue jeans lies on his bed holding his phone, about to turn his head toward the other bed.
photorealistic live-action film still, shot on cinema camera, natural lighting, realistic skin texture, contemporary Chinese university campus, 2020s. no text, no subtitles, no captions, no watermark, no logo, no extra people, no duplicate person, no extra hands or limbs, no sudden scene change, no cuts, no morphing, no clothing change. 16:9, 1344x768 or larger.
```

**第 2 步　图生视频**（首帧 = 第 1 步通过验收的图）：

```text
He flips his phone over, turns his head in surprise toward the other bed and asks in Mandarin with disbelief: "你……居然点赞了？你不是互联网失踪人口吗？" Subtle handheld camera. The whole action happens within the first 4.4 seconds; after that the people hold still naturally.
Camera: 轻微手持. no text, no subtitles, no captions, no watermark, no logo, no extra people, no duplicate person, no extra hands or limbs, no sudden scene change, no cuts, no morphing, no clothing change. 16:9, 24 fps.
```

**交付文件名**：`s09_01_0442_kf.png`、`s09_01_0442.mp4`


---

### 17. `s01_01_0676`　林晓匆忙刷牙　（优先级 P3）

- **成片位置**：0:30.6 起，**82 帧 = 3.4 秒**（24fps）
- **首帧处理**：✅ 沿用当前首帧，只重做视频
- **用户原话**：「牙刷穿模了」
- **问题**：牙刷穿过脸颊（穿模），嘴边的泡沫也不对。换脸、修图都去不掉。
- **画面人数**：只有林晓 1 人
- **镜头运动**：缓慢推近
- **必须保持**：牙刷始终在嘴里，不穿过脸
- **备选**：如果做了两次都穿模，这一镜可以直接剪掉（3.4 秒，无台词），告诉 Claude 即可
- **台词**：无（只有环境声；生成的声音会被替换，不用管）

**第 1 步　首帧：直接沿用素材包里的 01_当前首帧.png，不用改图**（这一镜首帧本身没问题，错误出在生成视频时；省掉改图的积分）。如需微调可参考下面的描述：

```text
Medium shot by the wall near the dorm door, morning: Lin Xiao: a chubby Chinese male college student about 20, clearly overweight with a round full face and double chin, short black hair with a short textured fringe and short sides (NOT a thick bowl cut), clean-shaven (no beard, no stubble), no glasses, wearing a dark charcoal-grey hoodie and dark blue jeans brushes his teeth in a hurry, the toothbrush clearly inside his mouth with a little white foam at the lips, his other hand ruffling his messy hair. Three-quarter front view so the toothbrush and mouth are clearly visible.
photorealistic live-action film still, shot on cinema camera, natural lighting, realistic skin texture, contemporary Chinese university campus, 2020s. no text, no subtitles, no captions, no watermark, no logo, no extra people, no duplicate person, no extra hands or limbs, no sudden scene change, no cuts, no morphing, no clothing change. 16:9, 1344x768 or larger.
```

**第 2 步　图生视频**（首帧 = 第 1 步通过验收的图）：

```text
He brushes his teeth quickly with a natural up-and-down motion, the toothbrush always inside his mouth (never passing through his cheek), other hand fixing his hair, looking anxious about being late. Slow gentle push-in. The whole action happens within the first 3.4 seconds; after that the people hold still naturally.
Camera: 缓慢推近. no text, no subtitles, no captions, no watermark, no logo, no extra people, no duplicate person, no extra hands or limbs, no sudden scene change, no cuts, no morphing, no clothing change. 16:9, 24 fps.
```

**交付文件名**：`s01_01_0676_kf.png`、`s01_01_0676.mp4`


---

### 18. `s02_01_0606`　图书馆：林晓坐低了举手机拍桌面「把纸抽拿走」　（优先级 P3）

- **成片位置**：1:34.2 起，**95 帧 = 4.0 秒**（24fps）
- **首帧处理**：✅ 沿用当前首帧，只重做视频
- **用户原话**：「凭空变出了凳子 / 这一段空间漂移」
- **问题**：镜头跟拍时凳子凭空出现，空间位置也在漂。
- **画面人数**：只有林晓 1 人
- **镜头运动**：改成固定机位（原来跟拍导致漂移）
- **必须保持**：凳子、桌子、书架位置全程不变
- **台词**（必须由画面里的角色用普通话亲口说，字一个不能改；之后 Claude 会换成我们自己的配音并对齐口型）：
  - 约第 0.3 秒起，**林晓**（小声嘀咕，专注挑剔）：「嗯……稍微有点乱，把纸抽拿走。」

**第 1 步　首帧：直接沿用素材包里的 01_当前首帧.png，不用改图**（这一镜首帧本身没问题，错误出在生成视频时；省掉改图的积分）。如需微调可参考下面的描述：

```text
Medium close-up in a bright modern Chinese university library reading room: Lin Xiao: a chubby Chinese male college student about 20, clearly overweight with a round full face and double chin, short black hair with a short textured fringe and short sides (NOT a thick bowl cut), clean-shaven (no beard, no stubble), no glasses, wearing a dark charcoal-grey hoodie and dark blue jeans sits on a low stool beside a long wooden table (the stool is clearly visible under him), frowning, holding up his phone horizontally to frame the desk; bookshelves and big windows behind him.
photorealistic live-action film still, shot on cinema camera, natural lighting, realistic skin texture, contemporary Chinese university campus, 2020s. no text, no subtitles, no captions, no watermark, no logo, no extra people, no duplicate person, no extra hands or limbs, no sudden scene change, no cuts, no morphing, no clothing change. 16:9, 1344x768 or larger.
```

**第 2 步　图生视频**（首帧 = 第 1 步通过验收的图）：

```text
He frowns, adjusts his phone to frame the desk, and murmurs in Mandarin: "嗯……稍微有点乱，把纸抽拿走。" Static camera, nothing new appears in the scene, furniture stays exactly in place. The whole action happens within the first 4.0 seconds; after that the people hold still naturally.
Camera: 改成固定机位（原来跟拍导致漂移）. no text, no subtitles, no captions, no watermark, no logo, no extra people, no duplicate person, no extra hands or limbs, no sudden scene change, no cuts, no morphing, no clothing change. 16:9, 24 fps.
```

**交付文件名**：`s02_01_0606_kf.png`、`s02_01_0606.mp4`


---

### 19. `s02_01_0852`　图书馆：林晓蹲在桌边小声说话　（优先级 P3）

- **成片位置**：1:44.5 起，**169 帧 = 7.0 秒**（24fps）
- **首帧处理**：✅ 沿用当前首帧，只重做视频
- **用户原话**：「窗帘凭空拉开 / 人脸替换失败」
- **问题**：背景窗帘自己拉开；脸不像。
- **画面人数**：画面里只有林晓 1 人（左边画外是陈瑶，看不到）
- **镜头运动**：轻微手持
- **必须保持**：窗帘不动；画面里只有 1 个人
- **台词**（必须由画面里的角色用普通话亲口说，字一个不能改；之后 Claude 会换成我们自己的配音并对齐口型）：
  - 约第 0.3 秒起，**林晓**（压低声音，好奇地问）：「那不是周明远学长吗？大二朋友圈天天几百个赞那个，怎么后来一条都不发了？」

**第 1 步　首帧：直接沿用素材包里的 01_当前首帧.png，不用改图**（这一镜首帧本身没问题，错误出在生成视频时；省掉改图的积分）。如需微调可参考下面的描述：

```text
Close-up in the library: Lin Xiao: a chubby Chinese male college student about 20, clearly overweight with a round full face and double chin, short black hair with a short textured fringe and short sides (NOT a thick bowl cut), clean-shaven (no beard, no stubble), no glasses, wearing a dark charcoal-grey hoodie and dark blue jeans crouches down at the edge of a wooden table and whispers toward someone just outside the left edge of the frame, tilting his chin toward the corner; the table edge in the left foreground; curtains and windows in the background stay still.
photorealistic live-action film still, shot on cinema camera, natural lighting, realistic skin texture, contemporary Chinese university campus, 2020s. no text, no subtitles, no captions, no watermark, no logo, no extra people, no duplicate person, no extra hands or limbs, no sudden scene change, no cuts, no morphing, no clothing change. 16:9, 1344x768 or larger.
```

**第 2 步　图生视频**（首帧 = 第 1 步通过验收的图）：

```text
He whispers curiously toward the person off-screen on the left, glancing toward the corner. The background (curtains, windows, shelves) does not move or change at all. Subtle handheld camera. He whispers in Mandarin: "那不是周明远学长吗？大二朋友圈天天几百个赞那个，怎么后来一条都不发了？" The whole action happens within the first 7.0 seconds; after that the people hold still naturally.
Camera: 轻微手持. no text, no subtitles, no captions, no watermark, no logo, no extra people, no duplicate person, no extra hands or limbs, no sudden scene change, no cuts, no morphing, no clothing change. 16:9, 24 fps.
```

**交付文件名**：`s02_01_0852_kf.png`、`s02_01_0852.mp4`


---

### 20. `s02_01_1116`　图书馆：林晓反复拿起手机刷新　（优先级 P3）

- **成片位置**：1:55.5 起，**86 帧 = 3.6 秒**（24fps）
- **首帧处理**：✅ 沿用当前首帧，只重做视频
- **用户原话**：「窗帘凭空拉开」
- **问题**：窗帘自己拉开（背景变化）。
- **画面人数**：只有林晓 1 人
- **镜头运动**：轻微手持
- **必须保持**：窗帘、窗户不动
- **台词**：无（只有环境声；生成的声音会被替换，不用管）

**第 1 步　首帧：直接沿用素材包里的 01_当前首帧.png，不用改图**（这一镜首帧本身没问题，错误出在生成视频时；省掉改图的积分）。如需微调可参考下面的描述：

```text
Medium close-up: Lin Xiao: a chubby Chinese male college student about 20, clearly overweight with a round full face and double chin, short black hair with a short textured fringe and short sides (NOT a thick bowl cut), clean-shaven (no beard, no stubble), no glasses, wearing a dark charcoal-grey hoodie and dark blue jeans in a dark grey open zip hoodie over a dark grey T-shirt sits at the library table with an open book; his phone lies beside the book.
photorealistic live-action film still, shot on cinema camera, natural lighting, realistic skin texture, contemporary Chinese university campus, 2020s. no text, no subtitles, no captions, no watermark, no logo, no extra people, no duplicate person, no extra hands or limbs, no sudden scene change, no cuts, no morphing, no clothing change. 16:9, 1344x768 or larger.
```

**第 2 步　图生视频**（首帧 = 第 1 步通过验收的图）：

```text
The phone lights up, he grabs it, unlocks it and smiles, puts it down, and two seconds later picks it up again to refresh. The background curtains and windows stay completely still. Subtle handheld camera. The whole action happens within the first 3.6 seconds; after that the people hold still naturally.
Camera: 轻微手持. no text, no subtitles, no captions, no watermark, no logo, no extra people, no duplicate person, no extra hands or limbs, no sudden scene change, no cuts, no morphing, no clothing change. 16:9, 24 fps.
```

**交付文件名**：`s02_01_1116_kf.png`、`s02_01_1116.mp4`


---

### 21. `s05_01_0727`　食堂：林晓转身低头快步走向远处出口　（优先级 P3）

- **成片位置**：3:36.9 起，**226 帧 = 9.4 秒**（24fps）
- **首帧处理**：✏️ 先重画首帧，验收后再做视频
- **用户原话**：「脸部侧脸完全不对劲 / 没有渲染出来门」
- **问题**：林晓走向的大厅尽头只有白墙，没有门；侧脸换脸变形。
- **画面人数**：林晓 + 原地站着的几个同学（同学甲、乙等），没有新增人物
- **镜头运动**：固定全景（原来跟拍幅度太大）
- **必须保持**：门全程存在；其他人不动
- **台词**：无（只有环境声；生成的声音会被替换，不用管）

**第 1 步　重画首帧图**（首帧本身就画错了，必须先改好、交 Claude 验收后再做视频）：首帧：沿用当前全景构图，在大厅尽头的墙上加一扇敞开的门（门外有亮光）。另出尾帧：林晓已经走到门口、背对镜头。

```text
Wide shot of a large Chinese university canteen hall with rows of tables and red stools: Lin Xiao: a chubby Chinese male college student about 20, clearly overweight with a round full face and double chin, short black hair with a short textured fringe and short sides (NOT a thick bowl cut), clean-shaven (no beard, no stubble), no glasses, wearing a dark charcoal-grey hoodie and dark blue jeans stands with a few other students in the middle; at the far end of the hall there is a clearly visible OPEN door with daylight outside.
photorealistic live-action film still, shot on cinema camera, natural lighting, realistic skin texture, contemporary Chinese university campus, 2020s. no text, no subtitles, no captions, no watermark, no logo, no extra people, no duplicate person, no extra hands or limbs, no sudden scene change, no cuts, no morphing, no clothing change. 16:9, 1344x768 or larger.
```

尾帧图（同一地点、同一光线、同一批人）：

```text
Same wide shot: Lin Xiao: a chubby Chinese male college student about 20, clearly overweight with a round full face and double chin, short black hair with a short textured fringe and short sides (NOT a thick bowl cut), clean-shaven (no beard, no stubble), no glasses, wearing a dark charcoal-grey hoodie and dark blue jeans is now small in the frame, walking out through the open door at the far end of the hall, seen from behind; the other students stay where they were.
photorealistic live-action film still, shot on cinema camera, natural lighting, realistic skin texture, contemporary Chinese university campus, 2020s. no text, no subtitles, no captions, no watermark, no logo, no extra people, no duplicate person, no extra hands or limbs, no sudden scene change, no cuts, no morphing, no clothing change. 16:9.
```

**第 2 步　图生视频**（首帧 = 第 1 步通过验收的图，尾帧 = 尾帧图）：

```text
He turns away and walks quickly toward the open door at the far end of the hall with his head down, getting smaller in the frame; the other students stay where they are. Static wide camera.
Camera: 固定全景（原来跟拍幅度太大）. no text, no subtitles, no captions, no watermark, no logo, no extra people, no duplicate person, no extra hands or limbs, no sudden scene change, no cuts, no morphing, no clothing change. 16:9, 24 fps.
```

**交付文件名**：`s05_01_0727_kf.png`、`s05_01_0727_end.png`、`s05_01_0727.mp4`


---

### 22. `s10_00_0860`　片尾：三人勾肩搭背走远　（优先级 P3）

- **成片位置**：9:49.0 起，**256 帧 = 10.7 秒**（24fps）；10.7 秒：生成两条（第二条用第一条的最后一帧做首帧，接着往前走），各约 5.5 秒
- **首帧处理**：✏️ 先重画首帧，验收后再做视频
- **用户原话**：「最后的片段人物走路姿势别扭，同时场景还是过于空旷平坦」
- **问题**：三人挤在一起走路僵硬；草坪一大片空、像白模；周明远穿成深蓝 T 恤。
- **画面人数**：正好 3 个主角（背景可以有远处路人）
- **镜头运动**：平缓跟随
- **必须保持**：三人衣着不变；草坪有陈设和远处路人
- **台词**：无（只有环境声；生成的声音会被替换，不用管）

**第 1 步　重画首帧图**（首帧本身就画错了，必须先改好、交 Claude 验收后再做视频）：首帧：三人背影并排勾肩搭背（左陈瑶、中林晓、右周明远，衣服按定妆照），阳光草坪上有远处散步的学生、自行车、花坛、小路，远处教学楼和食堂。

```text
Medium-wide shot from behind on a sunny university lawn: three friends walk away side by side, arms over each other's shoulders: on the left Chen Yao: a slim Chinese male student about 20, short neat black hair slightly parted (NOT a mushroom cut), always wearing thin gold round metal-framed glasses (never black thick frames, never without glasses), white button-up shirt, black trousers, in the middle Lin Xiao: a chubby Chinese male college student about 20, clearly overweight with a round full face and double chin, short black hair with a short textured fringe and short sides (NOT a thick bowl cut), clean-shaven (no beard, no stubble), no glasses, wearing a dark charcoal-grey hoodie and dark blue jeans, on the right Zhou Mingyuan: a slim Chinese male student about 21, messy fluffy black hair with bangs, no glasses, wearing an olive-green chunky knit crew-neck sweater and khaki cargo trousers; the lawn has a footpath, flower beds, a few students strolling and bicycles in the distance, trees and a canteen building ahead, blue sky with white clouds.
photorealistic live-action film still, shot on cinema camera, natural lighting, realistic skin texture, contemporary Chinese university campus, 2020s. no text, no subtitles, no captions, no watermark, no logo, no extra people, no duplicate person, no extra hands or limbs, no sudden scene change, no cuts, no morphing, no clothing change. 16:9, 1344x768 or larger.
```

**第 2 步　图生视频**（首帧 = 第 1 步通过验收的图）：

```text
The three walk away relaxed and natural, arm in arm, chatting and laughing, with a natural walking rhythm, getting gradually smaller toward the canteen building. Smooth gentle tracking camera behind them.
Camera: 平缓跟随. no text, no subtitles, no captions, no watermark, no logo, no extra people, no duplicate person, no extra hands or limbs, no sudden scene change, no cuts, no morphing, no clothing change. 16:9, 24 fps.
```

**交付文件名**：`s10_00_0860_kf.png`、`s10_00_0860_A / _B.mp4`

