import subprocess, os, numpy as np
from PIL import Image
BASE="/c/Users/<user>/WorkBuddy/2026-11-18-23-59-00"
FILM=BASE+"/会话三工作区/第03期/seg_A_气口去除.mp4"
SRC=BASE+"/会话三工作区/第03期/seg_粗_A_12.2-507.3.mp4"
FF="/c/Users/<user>/tools/ffmpeg/ffmpeg.exe"
# 段表: (帧起,帧止,处置) 帧止为开区间末(表内是闭区间末,这里+1)
T=[(290,400,'D'),(631,791,'D'),(816,1322,'F'),(1352,1444,'F'),(1512,1624,'D'),
(1978,2127,'F'),(2398,2566,'D'),(3108,3164,'D'),(3225,3335,'F'),(3677,3778,'D'),
(3825,3866,'D'),(4017,4083,'D'),(4487,4737,'F'),(5041,5120,'D'),(5166,5288,'F'),
(5788,5864,'F'),(5985,6071,'F'),(6351,6403,'D'),(6848,7181,'D'),(7258,7338,'F'),
(7760,7820,'F'),(7951,8164,'D'),(8555,8605,'D'),(8727,8770,'D'),(10045,10214,'D'),
(10358,10410,'D'),(10439,10535,'F'),(10599,10718,'F'),(10744,10795,'D'),
(10836,11018,'F'),(11081,11147,'D')]
# 推导: film帧 -> src帧 映射, 记录每个快放段段首在成片的位置
film_pos=0; fast_heads={}; prev_end=0
for s,e,kind in T:
    e1=e+1
    if prev_end<s:  # 正常片: 逐帧保留
        film_pos += s-prev_end
    if kind=='D':
        pass
    else:
        n=e1-s; out=(n//4)
        fast_heads[(s,e)] = (film_pos, out)
        film_pos += out
    prev_end=e1
film_pos += 12377-prev_end
print("成片总帧推导:",film_pos,"(预期 9005)")
for k,v in fast_heads.items():
    print("  段",k,"成片起点",v[0],"输出",v[1])

def grab(path,n,out):
    subprocess.run([FF,"-v","error","-i",path,"-vf",f"select='eq(n\\,{n})'","-vsync","0","-frames:v","1","-y",out],check=True)
    return np.asarray(Image.open(out).convert('RGB'),dtype=np.float32)

checks=[((816,1322),0),((4487,4737),0),((10836,11018),0)]
for (s,e),off in checks:
    fp,ln=fast_heads[(s,e)]
    a=grab(FILM,fp+off,"_vf.png")
    b=grab(SRC,s+off,"_vs.png")
    mse=np.mean((a-b)**2); psnr=10*np.log10(255**2/mse) if mse else 99
    # 对照: 错一帧
    c=grab(SRC,s+off+1,"_vs1.png")
    mse2=np.mean((a-c)**2); psnr2=10*np.log10(255**2/mse2) if mse2 else 99
    print(f"段{s}: 成片帧{fp} vs 素材{s} PSNR={psnr:.1f}dB | 错一帧({s+1}) PSNR={psnr2:.1f}dB")
for f in ["_vf.png","_vs.png","_vs1.png"]:
    if os.path.exists(f): os.remove(f)
