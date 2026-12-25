---
name: h3-image-local
description: 本机 MiniMax-H3-Image（ComfyUI 8190）的完整出图配方：参数档位、2.5D 真人脸与二次元 coser 脸部词表、女性身材比例约束、姿势透视避坑、参考图与角色锁、真人化编辑、LoRA 选择。当需要在本机用 H3-Image 生成真人 coser、二次元角色、角色转真人、全身照、海报/产品图，或修复脸老、手大、胳膊粗、发量少、姿势漂移时使用。
---

# H3-Image 本机配方（Windows / RTX 5060 8G）

## 一、引擎事实

| 项 | 值 |
|---|---|
| 端口 | 8190（独立 ComfyUI 0.46.1） |
| 启动 | 双击 %USERPROFILE%/Documents/ds/w/ComfyUI-h3img/启动ComfyUI-H3Image.bat |
| Python | %USERPROFILE%/Documents/ds/w/local-sd/venv/Scripts/python.exe |
| 模型目录 | %USERPROFILE%/Documents/ds/w/ComfyUI/models（与 8188 共享） |
| 输出 | %USERPROFILE%/Documents/ds/w/ComfyUI-h3img/output |
| DiT | minimax_h3_image_pruned_w4a8.safetensors |
| 文本编码器 | qwen3vl_32b_minimax_h3_nvfp4_awq.safetensors（CLIPLoader type=minimax） |
| VAE | minimax_h3_image_vae_fp16.safetensors（24 通道，不可换 SD/Flux VAE） |

## 二、参数档位（只有一套有效）

| 项 | 值 | 说明 |
|---|---|---|
| steps | 6 | PDD 蒸馏固定，改步数掉画质 |
| cfg | 1.0 | 官方训练 guidance=1；cfg>1 会过饱和、崩细节 |
| sampler | euler + simple | 不要换 |
| denoise | 1.0 | 不支持 img2img 半强度，0.6 会炸成花纹 |
| 尺寸 | 32 的倍数 | 1024 糊；2048 起步；3072 精细；4096 可跑 |
| 实测 | 2048 约 32-45s，3072 约 60s，4096 约 110s | 模型已缓存时 |

负向词无效：cfg=1 时负向分支权重为 0。所有“不要什么”必须写成正向描述。

## 三、提示词十段骨架

1. 画幅 + 拍摄类型：full-body cosplay photograph, vertical 9:16, editorial
2. 身份 + 年龄：23-year-old East Asian woman, clearly adult, young adult coser
3. 脸型 + 骨相：small soft oval face, tapered chin, balanced three-thirds five-eyes proportions
4. 眼鼻唇：large clear amber eyes, double eyelids, bright catchlights, straight brows, small refined nose, glossy pink lips
5. 皮肤：luminous porcelain skin, even tone, soft blush, while keeping subtle real pores and fine skin texture
6. 身材比例：见第四节，必须逐项写
7. 发型 + 体积：extremely thick voluminous long wavy hair, dense heavy mass, spreads wide behind both shoulders, fills a wide silhouette
8. 服装 + 材质：navy-and-white maid dress, white ruffled apron, white lace thigh-highs, patent Mary Janes
9. 姿势 + 手位：见第五节，手必须写清楚
10. 镜头 + 光 + 背景：85mm f/2.8, chest height, full figure 85 percent of frame, key front-left, rim light on hair, catchlight in eyes

## 四、女性身材比例（防胳膊粗、手大、像男性）

必须写全这组，不写模型就按壮实模板画：

~~~
slender graceful adult figure, narrow shoulders, compact torso, high defined waist,
slim upper arms, delicate narrow forearms, thin wrists, small elegant hands with
short neat tapered fingers, hands clearly small relative to her face and head,
no broad shoulders, no thick arms, no large hands, no masculine proportions,
long straight legs forming the lower two-thirds of the figure, slim thighs,
long calves, small ankles, neat feet, head-to-body ratio about one to eight
~~~

硬指标：

- 头身比 1:7 到 1:8
- 腿占全高约 2/3
- 肩宽不超过 1.5 个头宽
- 手掌长度约等于脸长的一半（写 hands clearly small relative to her face）
- 上臂、前臂、腕部必须分别写细，不要只写 slim body

## 五、姿势与透视（手变大的真正原因）

禁止：手抬到脸旁、手伸向镜头、猫爪手、双手举高。这些会因透视造成手大、胳膊粗。

推荐：双手放低。

~~~
both hands lowered away from the camera, one small hand lightly pinches the skirt
edge with two fingertips, the other rests at her side, elbows softly bent,
shoulders, elbows, wrists and fingers relaxed and slender
~~~

镜头写：normal portrait distance, no wide-angle distortion, no foreshortening of arms or hands。

## 六、脸部词表（选一组，不要混）

### A 韩系自然（最稳）
~~~
small oval face, soft mono-lid eyelids, straight nose, natural matte skin,
minimal makeup, soft blush, glossy nude lips, calm friendly expression
~~~

### B 甜妹 coser（二次元感强）
~~~
small soft oval face, round cheeks, large bright amber eyes with double eyelids,
long lashes, bright catchlights, tiny refined nose, soft pink glossy lips,
sweet closed-mouth smile, light natural cosplay makeup
~~~

### C 清冷
~~~
narrow oval face, sharp jawline, long upturned eyes with a slight phoenix tilt,
thin brows, slim nose, muted rose lips, minimal makeup, calm unimpressed gaze
~~~

抗塑料句（必写）：
~~~
luminous porcelain skin with an even tone and a soft fresh blush, while retaining
subtle real pores and fine skin texture; soft satin finish, never plastic, never waxy
~~~

眼神光（必写）：a bright catchlight in each eye。不写会变蜡像。

## 七、发量（防发量少）

不要写 straight 或 airy volume，会变薄。写：

~~~
extremely thick and voluminous long wavy hair, a dense heavy mass,
spreading wide behind both shoulders, layered curls, individual strands,
the hair mass fills a wide silhouette, never thin or flat
~~~

## 八、角色锁与参考图

参考图接 MiniMaxH3ImageConditioning 的 image_1（API 键名 image_1，不要用 images.image_1，会报 KeyError）。

| 目标 | 做法 |
|---|---|
| 锁脸、换装、换场景 | image_1 + h3_image_character_swap_v1 强度 0.45-0.7 |
| 只改局部 | h3fix.py：裁切、重绘、羽化贴回 |
| 角色原图转真人 | 结构化编辑 prompt（见第九节），不挂 char-swap 更自然 |

尺寸必须与参考图比例一致（对齐 32）。参考图先放大到约 4MP 再喂，例如 1152x2048 放大到 1504x2720；比例差超过 1% 姿势就会漂。

## 九、角色原图转真人（编辑式，denoise 1.0）

~~~
<Subject 1> = 参考图角色外形，先描述一遍。
The character in <Picture 1> is <Subject 1>: ...
The target image is a real full-body cosplay photograph of <Subject 1>, same pose and framing.
<Subject 1> is fully preserved in body pose, orientation, head tilt, hand positions,
costume design, prop layout, camera angle and framing: 逐项写左右手、头、腿、尾巴、构图。
Only the medium changes into real photography with real skin, real fabric, real wig fibre.
Her proportions are realistic and adult, head-to-body ratio about one to seven.
脸型段、皮肤段、发量段、镜头光段
~~~

必须逐项写姿势，只写 same pose 模型会重摆。

## 十、LoRA（只认 base = MiniMax H3 Image）

已装：models/loras/minimax_h3/

| 文件 | 用途 | 强度 |
|---|---|---|
| h3_image_character_swap_v1.safetensors | 角色锁 | 0.45-0.7 |
| waryusya_style_h3_image.safetensors | 插画画风 | 0.9 |
| tanaami_style_h3_image_lora_r16.safetensors | 波普风 | 0.75-1.0 |
| minimax_h3_hd_anime.safetensors | 赛璐璐 | 0.7-0.9（手会变爪，慎用） |
| minimax_h3_image_pdmd_2nfe_comfyui.safetensors | 2 步加速 | 1.0（采样快 2.7 倍） |
| minimax_h3_image_undistill_lora.safetensors | 训练用 | 推理别挂 |

规则：

- 总 LoRA 强度不超过 2.0，超了必崩；崩了把 steps 从 6 提到 12
- 视频版 H3 的 anime LoRA（Re:Zero、Frieren、Gurren Lagann 等）不能用于 image，权重形状不兼容
- 单图不要叠两个动漫风格 LoRA

## 十一、踩坑表

| 现象 | 原因 | 修法 |
|---|---|---|
| 脸显老 | film grain、freckles、visible pores 写太多 | 删颗粒和雀斑，改 luminous even skin，加 early twenties |
| 手大、胳膊粗 | 手靠近脸或镜头，且没写细分手臂 | 手放低，写全上臂、前臂、腕、手掌 |
| 发量少 | 写了 straight 或 airy | 写 dense heavy mass、fills wide silhouette |
| 3D 感 | 没压 3D，或挂了厚涂 LoRA | 加 flat 2D anime cel shading, not a 3D render |
| 真人图太假 | 缺 catchlight、缺毛孔句 | 补眼神光，加 while retaining subtle pores |
| 编辑后姿势变 | 尺寸比例不一致、没逐项锁姿势 | 参考图同比例 4MP，逐项写手位 |
| 半强度重绘炸图 | 该模型不支持 img2img | denoise 必须 1.0，用结构化编辑 prompt |

## 十二、可跑命令

~~~bat
:: 文生图
cd /d %USERPROFILE%/Documents/ds/w/ComfyUI-h3img
"%USERPROFILE%/Documents/ds/w/local-sd/venv/Scripts/python.exe" h3gen.py (Get-Content "%USERPROFILE%/Documents/ds/w/_h3dl/catmaid_v3.txt" -Raw) --size 2048x3584 --seed 9501 --prefix catmaid

:: 挂 LoRA
"%USERPROFILE%/Documents/ds/w/local-sd/venv/Scripts/python.exe" h3lora.py "%USERPROFILE%/Documents/ds/w/_h3dl/prompt.txt" --size 2048x2048 --seed 42 --lora "minimax_h3/h3_image_character_swap_v1.safetensors" --lora-str 0.6

:: 参考图编辑（denoise 必须 1.0）
"%USERPROFILE%/Documents/ds/w/local-sd/venv/Scripts/python.exe" h3conv.py --img "input.png" --prompt-file "edit.txt" --size 1504x2720 --seed 9103 --denoise 1.0

:: 局部重绘
"%USERPROFILE%/Documents/ds/w/local-sd/venv/Scripts/python.exe" h3fix.py output.png "修手" --box 0.3,0.7,0.55,0.95 --size 1536
~~~

## 十三、验收清单

- 脸：年轻、小脸、眼神光、皮肤不塑料
- 身材：头身比 1:7 以上，腿占 2/3，肩窄，手臂细，手小于脸
- 发量：轮廓被头发撑宽
- 姿势：手不在脸旁或镜头前，五指清楚
- 背景：与人物光位一致，不过曝
- 画面：全身不裁脚，比例不变形
