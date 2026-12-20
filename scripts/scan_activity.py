# -*- coding: utf-8 -*-
"""扫描全片：每1.5秒抽一帧缩略图，计算帧差，定位静止(思考)段 vs 动态(出招)段"""
import subprocess, os, numpy as np
from PIL import Image

FF = r'C:/Users/<user>/tools/ffmpeg/ffmpeg.exe'
SRC = r'C:/Users/<user>/WorkBuddy/2026-11-18-23-59-00/match.mp4'
OUT = r'C:/Users/<user>/WorkBuddy/2026-11-18-23-59-00/scan/thumbs'
os.makedirs(OUT, exist_ok=True)

DUR = 547.5
STEP = 1.5
W, H = 320, 144

# 批量抽帧：用 fps 滤镜每1.5秒一帧
subprocess.run([FF,'-y','-loglevel','error','-i',SRC,
                '-vf', f'fps=1/{STEP},scale={W}:{H}',
                os.path.join(OUT,'t_%04d.jpg')], check=True)

files = sorted([f for f in os.listdir(OUT) if f.startswith('t_')])
imgs = []
for f in files:
    im = Image.open(os.path.join(OUT,f)).convert('L').resize((W,H))
    imgs.append(np.asarray(im, dtype=np.float32))

print('样本帧数:', len(imgs))
diffs = [0.0]
for i in range(1, len(imgs)):
    d = np.mean(np.abs(imgs[i]-imgs[i-1]))
    diffs.append(d)

# 输出活跃度曲线（每10个样本一行）
with open(r'C:/Users/<user>/WorkBuddy/2026-11-18-23-59-00/scan/activity.txt','w') as fh:
    for i,d in enumerate(diffs):
        t = i*STEP
        fh.write(f'{t:7.1f}s  {d:7.2f}\n')

import statistics
a = np.array(diffs[1:])
print('帧差统计: min=%.2f  median=%.2f  mean=%.2f  max=%.2f' % (a.min(), np.median(a), a.mean(), a.max()))
# 静止判定：帧差 < 阈值
thr = max(2.0, np.percentile(a, 30))
print('静止阈值:', round(thr,2))
# 找连续静止段（>=3个样本=4.5秒）
runs=[]; start=None
for i,d in enumerate(diffs):
    if d < thr:
        if start is None: start=i
    else:
        if start is not None and i-start>=3: runs.append((start*STEP, i*STEP))
        start=None
if start is not None and len(diffs)-start>=3: runs.append((start*STEP, len(diffs)*STEP))
print('\n=== 疑似静止(思考)段 >=4.5秒 ===')
for s,e in runs: print(f'  {s:6.1f}s - {e:6.1f}s  ({e-s:.1f}s)')
