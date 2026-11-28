# -*- coding: utf-8 -*-
"""每个镜头的写实关键帧（写实化实例上运行，用的是 11-19 已验证的做法）：
  镜头首帧白模 →「Krea2 二转三」写实化（保构图、姿势、服装，提示词带出场角色外貌）
            →「Qwen2.1 人物替换」逐个角色换成标准长相（图1 = assets/identity/<cid>.png，图2 = 上一步照片）
结果 /root/v11_out/kf/<任务id>.png，后面 video_h3.py 用它当参考图（写实首帧定场景、衣着、光线）。约 1~2 分钟/镜头（4090D）。
用法：python3 keyframes.py <cloud_pack 目录> [任务id前缀 ...]"""
import os, sys, json, shutil, subprocess
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import comfy_run, shard, lighting
from looks import LOOK
INP = '/root/ComfyUI/input'
OUTK = '/root/v11_out/kf'; os.makedirs(OUTK, exist_ok=True)
WF_REAL = os.environ.get('V11_WF_REAL', 'Krea2-二转三-图生图-新版.json')
WF_SWAP = os.environ.get('V11_WF_SWAP', '【推荐】Qwen2.1-人物替换.json')
# 只换脸（2026-11-22 试片：图1 用整张标准照时，整人替换模型把长发、毛衣一起搬过来，和定稿造型不符）
SWAP = ('把图2中{who}的脸换成图1这张脸：五官、脸型、眉眼、肤色与图1一致，是同一个人。'
        '只换脸，图2的发型、发色、服装、饰品、姿势、表情、构图、景别和光影全部保持不变，其他人物和背景不变。')

NOFACE = ('extreme close-up of a smartphone', 'close-up of a smartphone', 'phone screen', "hands holding the phone", 'hands set', 'hands holding',
          'bare feet', 'feet landing', 'from behind', 'over the shoulder', 'notice taped', 'close-up of a white a4', 'close-up of the wooden')

def plan(task):
    """按镜头内容定重绘力度和要不要换脸（2026-11-22 试片：外景树仍是卡通；手机特写被贴了一张脸）"""
    en = task.get('prompt', '').split('. Background:')[0].lower(); chars = task.get('characters', [])   # 只看画面描述：以前连背景一起搜，夜里宿舍背景有「phone screens」，所有夜戏都被当成看不到脸、跳过换脸，林晓被画成短发女生（11-25、11-27 两次，踩坑 84）
    start = int(os.environ.get('V11_KF_START', 3))
    if not chars: start = int(os.environ.get('V11_KF_START_EMPTY', 1))      # 无人外景/空镜：几乎从头重画，去掉卡通树和方块楼
    swap = [] if (task.get('face_visible') is None and any(k in en for k in NOFACE)) or task.get('noswap') else chars   # 有白模朝向数据（face_visible）时以它为准，不靠关键词猜   # 看不到脸的镜头不换脸；noswap：两人挨得近时 Qwen 换脸会换错人（s02_01_1021 林晓被戴上眼镜、陈瑶被抹掉），交给本地 face_unify
    if len(chars) >= 2 and not task.get('swap_multi'): swap = []   # 多人同框不做 Qwen 换脸：它连衣服一起换、还会选错人（11-26 s08_01_0226：给林晓换脸时把穿白衬衫的陈瑶整个变成了林晓），五官交给本地 face_unify 按白模位置换
    if task.get('kf_start') is not None: start = int(task['kf_start'])
    if task.get('face_visible') is not None:   # 白模第一帧里脸看得见的人才换脸（visible_cast.py 按脸朝向+遮挡算；11-27 s06_01_0446 低头只露头顶，被硬换上一张正脸，画面多出一个人）
        swap = [c for c in swap if c in task['face_visible']]
    return start, swap

def first_frame(td, tid, src_name='first.png'):
    src = os.path.join(td, src_name)
    dst = os.path.join(INP, 'kfsrc_%s.png' % tid)
    if os.path.exists(src): shutil.copy(src, dst)
    else: subprocess.run(['ffmpeg', '-v', 'error', '-y', '-i', os.path.join(td, 'beauty.mp4'), '-frames:v', '1', dst], check=True)
    flatten_dark(dst)
    return os.path.basename(dst)

def flatten_dark(path, radius=6, lo=70, hi=100):
    """深色区域（黑裤子、深色卫衣）的褶皱明暗抹平：白模布料的褶皱暗纹会被二转三画成斑马纹/迷彩（2026-11-24 试跑：陈瑶黑裤子变斑马裤）。
    只动亮度低于 hi 的像素，越暗越平；褶皱和布纹交给写实化重画。"""
    try:
        from PIL import Image, ImageFilter
        import numpy as np
        im = Image.open(path).convert('RGB'); a = np.asarray(im).astype(np.float32)
        b = np.asarray(im.filter(ImageFilter.GaussianBlur(radius))).astype(np.float32)
        m = np.clip((hi - a.mean(2)) / (hi - lo), 0, 1)[..., None]
        Image.fromarray((a * (1 - m) + b * m).astype(np.uint8)).save(path)
    except Exception as e:
        print('flatten_dark skip', e, flush=True)

END = '--end' in sys.argv
def end_task(task):
    """尾帧用的 task：人物换成最后一帧入画的人（make_endframes.py 算的 end_cast），换脸只换看得见脸的；
    首帧的 kf_hint 写的是开头的站位，尾帧不用（kf_hint_end 可单独写）"""
    t = dict(task); ec = task.get('end_cast')
    if ec is not None:
        t['characters'] = [c for c in task.get('characters', []) if c in ec]
        t['others'] = [c for c in ec if c not in t['characters']]
        t['extras'] = task.get('end_extras', 0)
        t['face_visible'] = task.get('face_visible_end', [])
    t['kf_hint'] = task.get('kf_hint_end', '')
    if 'kf_start_end' in task: t['kf_start'] = task['kf_start_end']   # 尾帧单独的重绘力度（多画出人时调大，踩坑 80）
    return t

def main():
    sys.argv = [a for a in sys.argv if a != '--end']
    pack = sys.argv[1]; pre = sys.argv[2:]
    man = json.load(open(os.path.join(pack, 'manifest.json'), encoding='utf-8'))
    for f in os.listdir(os.path.join(pack, 'refs')):   # 标准长相照片放进 ComfyUI 输入目录
        shutil.copy(os.path.join(pack, 'refs', f), os.path.join(INP, f))
    my = shard.mine(pack)   # 多实例并行：只做分给本实例的镜头
    for tid in man['tasks']:
        if pre and not any(tid.startswith(p) for p in pre): continue
        if my is not None and tid not in my: continue
        td = os.path.join(pack, tid); task = json.load(open(os.path.join(td, 'task.json'), encoding='utf-8'))
        if END:   # 写实尾帧（11-28，踩坑 91）：白模最后一帧 end.png → kf/<id>@end.png，人物按最后一帧里实际入画、看得见脸的人
            if os.path.exists(os.path.join(td, 'end.png')): make_kf(td, tid + '@end', end_task(task), 'end.png', os.path.join(OUTK, tid + '@end.png'))
            for m in task.get('mids', []):   # 分段接缝锚点 kf/<id>@<帧号>.png（11-28 s08_01_0288）
                mt = end_task(dict(task, end_cast=m['cast'], end_extras=m['extras'], face_visible_end=m['face'], kf_hint_end=task.get('kf_hint_mid', {}).get(str(m['frame']), '')))
                if os.path.exists(os.path.join(td, 'mid_%04d.png' % m['frame'])):
                    make_kf(td, '%s@%04d' % (tid, m['frame']), mt, 'mid_%04d.png' % m['frame'], os.path.join(OUTK, '%s@%04d.png' % (tid, m['frame'])))
            continue
        jobs = [(tid, 'first.png', os.path.join(OUTK, tid + '.png'))]
        ap_ = os.path.join(td, 'anchors.json')   # 锚点模式：每个锚点帧（白模 anchor_####.png）也出一张写实图 kf/<id>@####.png（2026-11-25）
        if os.path.exists(ap_):
            jobs += [('%s@%04d' % (tid, a), 'anchor_%04d.png' % a, os.path.join(OUTK, '%s@%04d.png' % (tid, a)))
                     for a in json.load(open(ap_))[1:] if os.path.exists(os.path.join(td, 'anchor_%04d.png' % a))]
        for jid, src_name, out in jobs:
            make_kf(td, jid, task, src_name, out)
    try: comfy_run._post('/free', {'unload_models': True, 'free_memory': True})   # 首帧的 Krea2/Qwen 模型不放，同时在跑的视频会 OOM（11-28 s03_02_0001、s05_01_0090）
    except Exception: pass   # /free 返回空内容，_post 解析 JSON 会报错，模型其实已经释放
    print('KEYFRAMES DONE', flush=True)

def kf_prefix(task):
    """首帧「二转三」读的中文前缀（唯一实现：export_prompts.py 审查也调这里，避免两份逻辑不同步，11-27）"""
    chars = task.get('characters', [])
    # 只加一句性别/体型提示（2026-11-25：s09 深夜特写里二转三把林晓画成了短发女生，换脸也没改回来；完整外貌描述会拉远镜头、多画出人，所以只取第一小句）
    def tag(c):   # 单人只给性别体型；多人再加眼镜和衣着，区分谁是谁（11-25：两人同框时陈瑶被画成第二个穿卫衣的胖子）
        parts = LOOK[c].split('，'); s = parts[0]
        keep = [p for p in parts[1:] if '发' in p and len(p) < 24]   # 发型（11-25：林母在 s03 被画成黑长直、s09 是波浪短发）
        keep += [p for p in parts[1:] if p.startswith('穿')]   # 衣着（单人也加：同学乙的衣服、周明远的毛衣在不同镜头里被画成别的）
        if len(chars) + len([o for o in task.get('others', []) if o not in chars]) > 1: keep += [p for p in parts[1:] if '眼镜' in p]   # 画面里不止一个人就写眼镜（11-27 s08_01_0001 陈瑶只算「画面边缘的人」，眼镜没写进去被画丢）
        if keep: s += '（' + '，'.join(keep) + '）'
        return s
    pre = ('画面中的人物是' + '、'.join(tag(c) for c in chars if c in LOOK) + '，不要改变人物的性别、人数和衣着。') if chars else ''
    # 画面边缘只露背影/肩膀的人也写上（踩坑 68：没写的人会被随意画，男生背影画成长发女生、穿灰衬衫的陌生人）
    others = [c for c in task.get('others', []) if c in LOOK and c not in chars]
    if others: pre += '画面边缘还露出' + '、'.join(tag(c) for c in others) + '的一部分（背影、肩膀或侧面），也是这个人，性别和衣着不变。'
    n = len(chars) + len(others) + int(task.get('extras', 0) or 0)
    if n: pre += '画面里一共只有 %d 个人。' % n
    pre += lighting.style_zh(task.get('set', ''))   # 同一地点固定装修样式（场景连贯，11-27）
    pre += lighting.for_task(task)[0]   # 场景的时间和光线（踩坑 70：白模是统一日光，傍晚/夜戏首帧被画成白天）
    pre += task.get('kf_hint', '')   # 按镜头的中文画面提示（谁在左谁在右、体型、人数）：二转三只读这句前缀，task.json 的英文 prompt 只在视频阶段用（11-27 查明）
    return pre

def make_kf(td, tid, task, src_name, out):
    if True:
        if os.path.exists(out): return
        chars = task.get('characters', [])
        # 图生图：8 步采样从第 3 步开始（保留白模构图，只重绘质感）；不加人物描述——从头重画时会拉远镜头、多画出一个人（2026-11-22 试片）
        start, swap = plan(task)
        pre = kf_prefix(task)
        base = comfy_run.run(WF_REAL, 'kfbase_' + tid, {'10.image': first_frame(td, tid, src_name), '21.start_at_step': start}, prefix=pre)
        if not base: print('KF FAIL base', tid, flush=True); return
        cur = base
        for c in swap:   # 逐个角色换脸（多人镜头：用外貌描述指明换的是哪一个）
            ref = 'canonface_%s.jpg' % c if os.path.exists(os.path.join(INP, 'canonface_%s.jpg' % c)) else 'canon_%s.jpg' % c
            if not os.path.exists(os.path.join(INP, ref)): continue
            shutil.copy(cur, os.path.join(INP, 'kfcur_%s.png' % tid))
            who = '那个人' if len(chars) == 1 else '这个人：' + LOOK[c].split('，')[0]
            nxt = comfy_run.run(WF_SWAP, 'kfswap_%s_%s' % (tid, c), {'3.image': ref, '10.image': 'kfcur_%s.png' % tid, '39.text': SWAP.format(who=who)})
            if nxt: cur = nxt
        shutil.copy(cur, out); print('KF OK', tid, chars, flush=True)

if __name__ == '__main__':
    main()
