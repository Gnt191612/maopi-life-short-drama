# 毛坯人生，精装朋友圈 —— AI 辅助写实短剧（白模 + AI 写实化管线）

> **当前入口**　[制片与续修流程](docs/制片与续修流程.md)记录了 V28 本地工作版的素材、镜头定位、修复顺序与验收方法。V32 发布线保持独立。

> **⚠ 做视频前必读：[docs/写实化视频避坑清单.md](docs/写实化视频避坑清单.md)、[docs/模型选型.md](docs/模型选型.md)（历史模型试验和选型依据）、[docs/prompts/](docs/prompts/README.md)（全片提示词资产和写法）**——每一条都是真实返工的教训（白模陈设、手握物体、首帧遮挡、图生视频跑偏、镜头衔接……）。

大连理工大学思政课程短剧作品（约 9–10 分钟）。仓库收录了剧本、拍摄工具和制作经验。
V28 的本地修片缓存和成片需要另行交接。新剧可复用拍摄流程（见 [docs/制作新短剧指南.md](docs/制作新短剧指南.md)）。

> 讲述大学生林晓在朋友圈里经营「精装人设」、翻车、在室友与学长的帮助下学会接纳「毛坯人生」的故事。

**制作小组**：队长 郭宁桐；队员 梁钧咏、王启元、刘洋、蔡磊、仝启瀚、刘译阳　　**AI 协作**：Claude Opus 5.5（Anthropic）

## 管线总览

整条工作链条分三段：

**① 建白模**（本地 Blender）→ **② 云端渲染**（AI 写实化）→ **③ 本地慢放 + 逐帧修复**（V11～V32）

历史发布线以慢放逐帧回接为主。V28 本地续修按整镜处理并复核前后镜，保留本轮输入音轨。细节见 [docs/慢放逐帧修复流程.md](docs/慢放逐帧修复流程.md)，代码见 [repair/](repair/README.md)。

### ① 建白模 + ② 云端渲染

```
剧本（story/）──► 分场拍摄表（逐拍动作、台词、机位描述）──► 走位表
      │
标准长相照片（每个角色 AI 出候选，人挑一张：characters/<cid>/<cid>.png）
      │ 关键点标注 → 脸型拟合 → 照片贴脸 → 照着照片做发型 → 身体与服装
      ▼
角色白模（MakeHuman/MPFB，blender/build_cast.py）  场景白模（blender/build_sets.py）
配音（Spark-TTS 设计音色 + IndexTTS2 情绪配音；对比中：MOSS-TTSD 对话配音）  口型（Rhubarb）  动作（姿态库 + CMU 动捕）
      │
      ▼  Blender 自动拍摄引擎（机位、180° 轴线、遮挡规避、景深）── run_all.py
白模画面 + 深度图 + 骨架图（每个片段）
      │  cloud/pack_for_cloud.py：按镜头切任务 + 高清首帧
      ▼  云端（仙宫云 ComfyUI 镜像）
每个镜头：首帧白模 → Krea2「二转三」写实关键帧 → MiniMax H3 + Fun ControlNet（白模姿态/深度逐帧控制）→ LatentSync 对口型
      │  （2026-11-27 起；11-26 版用 Wan2.2 图生视频、没有动作控制，全片飘忽作废，见 docs/模型选型.md）
      │
      ▼  本地 cloud/make_final.ps1（FaceFusion 统一五官、手机屏幕合成、调色贴字）
片头（Claude 娘讲解 + 场记板）＋ 写实正片（配音、字幕、配乐）──► V10 成片
```

人物的长相、位置、动作、道具、口型都由白模锁定，AI 只负责最后的「写实化」，所以不会出现角色漂移和道具变形。

### ③ 本地慢放 + 逐帧修复

```
上一版成片 ──► 全片复核（0.08 倍分段极慢播放、切点/闪帧、跳动/身份、口型相关性）
      │
      ▼  候选帧 0.01～0.005 倍逐帧确认，对照未经处理的同期原拍（build/cloud_out/final_fun/real）
补片：同期局部接回 / 邻帧脸部接入 / 换脸补片 / 远景重构图 / 沿真实动作延长镜头
      │  定稿清单（片段 mkv + 单帧局部 PNG）
      ▼  repair/V17/制作 master17.build：只重编码改动段，其余复用缓存镜头
新版成片 + 成片核验（14650 帧时间戳逐帧一致、28615 个音轨包哈希全部一致、完整解码）
      │
      ▼  Release film-v<nn>：成片 + 逐帧审片页（0.01 倍慢放、4 倍放大）+ 镜头表 + 修改说明
```

历史发布记录见 V32（[V31-V32修改说明](docs/V31-V32修改说明.md)）。V28 发布在 Release `film-v28`（[修改说明](docs/V28修改说明.md)）。

## 一、从零安装（只需一次）

需要：Windows 10/11 或 Linux，NVIDIA 显卡（本地 8GB 即可；写实化在云端跑），约 60GB 硬盘，能访问 GitHub。

```powershell
git clone https://github.com/Gnt191612/maopi-life-short-drama.git
cd maopi-life-short-drama
powershell -ExecutionPolicy Bypass -File setup\setup_windows.ps1          # Linux：bash setup/setup_linux.sh
powershell -ExecutionPolicy Bypass -File setup\get_mh_community.ps1       # MakeHuman 社区服装包 + 发型包（重建人物时需要）
```
- `setup_windows.ps1` 先下载固定资产包（GitHub Release，地址在 `setup/assets_release.txt`：定稿角色、场景、配音、配乐），
  再把外部工具装进仓库内的 `.tools/`（不改系统）：Blender 4.5.16 LTS、MPFB 2.0.18、MakeHuman CC0 素材、Rhubarb、ffmpeg、
  Noto Sans SC 字体、CMU 动捕片段，并 `pip install -r setup/requirements.txt`。
- 可选：`-WithTTS`（配音模型，改台词/重新配音时才需要，约 10GB；Windows 另见 `setup/setup_tts_windows.ps1`）。
- 网络受限先设代理：`$env:HTTPS_PROXY="http://127.0.0.1:7890"`。

## 二、白模预演（本地，免费）

```powershell
$env:V11_PREVIEW='1'; python run_all.py          # 实时引擎预览画质，全片约 2~3 小时；输出 build/previs_preview/
python run_all.py                                 # 正式画质（Cycles）
$env:V11_ONLY='s03_00,s03_01'; python run_all.py  # 只拍指定片段
```
自动完成：口型 → 逐片段搭景、动画、机位 → 渲染白模画面与深度图 → 每场及全片预演（配音、字幕、配乐）。中断后重跑会跳过已完成部分。
**导演原则：全片没有旁白**——网友评论、来电、朋友圈都显示在手机屏幕上（`story/lines.py` 的 `SCREEN`）。

## 三、人物（已定稿；改人物或做新角色时看这里）

人物全部集中在**人物库 `characters/`**（同事新增/优化人物看 [characters/README.md](characters/README.md)）。详细流程：[docs/人物定妆与建模.md](docs/人物定妆与建模.md)。一轮精修：
```powershell
powershell -ExecutionPolicy Bypass -File blender\tests\identity_round.ps1 -Cid mom -Tag r1 [-Body] [-Back]
```
建模 → 贴标准长相照片 → 出「照片 / 带皮肤 / 素模」对比图（`build/face_fit/`）。人物定稿后：
```powershell
powershell -ExecutionPolicy Bypass -File cloud\prep_trial.ps1 -Segs <要拍的片段>   # 重建到 assets/cast + 重拍 + 打包
```

## 四、云端写实化与成片

**现行方案（2026-11-27）：MiniMax H3 + 白模姿态/深度逐帧控制 + LatentSync 对口型，选型理由见 [docs/模型选型.md](docs/模型选型.md)。**
平台：仙宫云，社区镜像「Moss/Krea2 超写实人像 + Wan2.2/MiniMaxH3」+ RTX 4090D 48G（约 ¥2.89/时）；SSH 地址在控制台「SSH」里看，本机密钥 ~/.ssh/xiangongyun_ed25519（公钥登记到平台）。
```powershell
# 1) 本地（免费）：重拍全片 + 高清首帧 + 打包
powershell -ExecutionPolicy Bypass -File cloud\prep_trial.ps1 -SkipCast -Segs <全部片段>
# 2) 开机后：先看磁盘和镜像里的模型（只看不删），再试跑 3 个代表镜头，新旧并排确认效果
powershell -ExecutionPolicy Bypass -File cloud\trial_h3.ps1 -Step report
powershell -ExecutionPolicy Bypass -File cloud\trial_h3.ps1 -Step trial      # 结果在 build\review\trial_compare\
# 3) 确认合格后全片：云端排好整条流程 → 本地后台边跑边取回替换 → 关机 → 合成 + 审查
powershell -ExecutionPolicy Bypass -File cloud\full_fun.ps1 -Step start
powershell -ExecutionPolicy Bypass -File cloud\full_fun.ps1 -Step pull
powershell -ExecutionPolicy Bypass -File cloud\full_fun.ps1 -Step final
```
成片：`build/final/毛坯人生，精装朋友圈_成片.mp4`。审查工具：`drift_review.py`（跑偏）、`cast_sheet.py`（角色一致）、`dialog_audit.py`（台词对齐）、`av_sync_check.py`（口型与配音同步）。
**云端按时计费：一个阶段跑完、下一步不是马上要跑就关机；关机时间跟着任务走，没做完不关。**

已弃用的做法（图生视频、锚点模式、双参考编辑、旧的会话/取回/看门狗脚本）在 [cloud/_obsolete/](cloud/_obsolete/README.md)，只作教训保留，不要再用。

## 五、片头

`blender/intro_compose.py`：背景为大连理工大学官网「校园风光」雪中雕像照（本地修补去掉行人）+ 官网校徽；
Claude 娘绿幕讲解视频抠像叠加；场记板写片名、队长、队员与开源地址。
**Claude 娘的形象和音色单独成库：[mascot/claude_girl/](mascot/claude_girl/README.md)**（立绘、绿幕视频、音色参考音、`say.py` 用她的声音念任意台词），以后的作品可以直接引用。

## 目录结构

| 目录 | 内容 | 入库 |
|---|---|---|
| `story/` | 剧本、分场拍摄表、台词表、走位表、配乐表 | 是 |
| `blender/` | 角色/场景搭建、拍摄引擎、脸型拟合、照片贴脸、片头合成 | 是 |
| `blender/lib/` | 姿态库、机位、发型（`hair_cards.py`）、程序服装（`jk_sailor.py`）、饰品等 | 是 |
| `blender/tests/` | 对比图、全身检查、精修一轮脚本 `identity_round.ps1` | 是 |
| `characters/` | **人物库**：每个角色一个文件夹（全部参数 `character.py`、标准长相照片、关键点、拟合结果、音色 `voice.wav`、效果图）；新增/优化人物只改这里，见 [characters/README.md](characters/README.md) | 是 |
| `mascot/claude_girl/` | **Claude 娘素材库**：形象、绿幕视频、音色、念台词工具 | 是 |
| `assets/intro/` | 片头背景（大工雪景照、校徽） | 是 |
| `assets/cast/` `sets/` `audio/` `music/` | 定稿角色、场景、配音、配乐 | Release 附件 |
| `voice_tools/` | 音色设计、挑选、配音脚本与各角色选定的参考音 | 是 |
| `cloud/` | 云端写实化套件（打包、会话、关键帧、视频、成片） | 是 |
| `repair/` | **本地慢放逐帧修复**代码（V12～V31 的合成核心库、全片复核工具、各轮修复和合成脚本、存储归档工具），见 [repair/README.md](repair/README.md) | 是（成片和缓存镜头走 Release） |
| `setup/` | 一键安装、资产打包、依赖清单 | 是 |
| `docs/` | 人物流程、[踩坑记录](docs/踩坑记录.md)、新短剧指南 | 是 |
| `build/` `.tools/` `dist/` | 运行产物、外部工具、打包输出 | 否（可重新生成/下载） |

## 原始制作资产的可复现性（不含 V28 续修）

- 定稿资产作为 Release 附件发布（`setup/pack_assets.ps1` 生成），安装脚本自动下载，结果与原作一致。
- 生成它们的脚本全部入库，随机过程使用固定种子；同版本工具下重新生成结果相同。
- 遇到问题先查 [docs/踩坑记录.md](docs/踩坑记录.md)。

## 许可证

- 代码：MIT（[LICENSE](LICENSE)）
- 原创资产（角色、场景、配音、剧本）：CC BY-NC-SA 4.0（配音音色由 CC BY-NC-SA 授权的 Spark-TTS 设计）
- 大连理工大学校徽与校园照片版权归大连理工大学所有，仅用于本课程作品；第三方组件见 [THIRD_PARTY_LICENSES.md](THIRD_PARTY_LICENSES.md)
