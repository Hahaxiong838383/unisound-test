# 云知声 U2-TTS & 音色复刻评测归档

> 归档日期：2026-12-11  
> 评测范围：`u2-tts-pro`（v1.0.2）异步语音合成、`u2-tts-clone-pro`（v1.0.1）声音复刻、中性二次元学生音色调校、同源复刻音色 10 情绪迁移方案。

## 1. 本地已部署技能

| 技能 | 版本 | 来源 | 核心能力 |
| :--- | :---: | :--- | :--- |
| `u2-tts-pro` | v1.0.2 | `https://skill.unisound.com/space/global/u2-tts-pro` | 音色查询、中/英/日/韩/方言/东盟8语异步合成、`.txt` 长文本上传、多音字规则 |
| `u2-tts-clone-pro` | v1.0.1 | `https://skill.unisound.com/space/global/u2-tts-clone-pro` | 本地单声道 WAV 声音复刻、可选 `clone_prompt` 风格/情绪迁移、预览 Demo 生成 |

- **接口地址**：`https://maas-api.hivoice.cn`（鉴权头 `Authorization: Bearer <api_key>`，优先读取 `config/api-keys.json` 中的 `token_plan_api_key`）。
- **密钥隔离**：真实密钥仅保留在本地 `config/api-keys.json` 与 `云知声 APIkey.rtf`，已通过 `.gitignore` 严格排除，仓库内仅保留 `api-keys.example.json` 模板。

---

## 2. 基础 TTS 实测结果（`u2-tts-pro`）

当前账号通过 `/v1/audio/voices/query` 返回 **27 个系统音色**（中文普通话多风格、粤语/四川话、英语、日韩及 ASEAN8 东盟语种）。

| 场景 | 音色与关键参数 | 采样率 | 时长 / 大小 | 耗时 | 归档音频 |
| :--- | :--- | :---: | :---: | :---: | :--- |
| 中文标准播报 | `cn_male_chenyu` (`zh`) | 32 kHz | 12.60 s / 100.8 KB | 4.63 s | `u2-tts-output/01_zh_chenyu_mandarin.mp3` |
| 温暖女声 + 多音字 | `cn_female_xiaodi_warm` (`--tone-rule`) | 32 kHz | 7.78 s / 62.2 KB | 3.40 s | `u2-tts-output/02_zh_xiaodi_warm_tonerule.mp3` |
| 粤语方言 | `cn_male_chenyu` (`--dialect yueyu`) | 32 kHz | 8.39 s / 67.1 KB | 3.62 s | `u2-tts-output/03_zh_chenyu_cantonese.mp3` |
| 英文女声 | `en_female_jane` (`--language en`) | 32 kHz | 10.84 s / 86.7 KB | 3.40 s | `u2-tts-output/04_en_jane_english.mp3` |
| 东盟泰语（ASEAN8） | `cn_female_shasha` (`--language th`) | 24 kHz | 7.10 s / 56.8 KB | 3.40 s | `u2-tts-output/05_th_shasha_asean_24k.mp3` |
| 情绪控制（开心） | `cn_male_chenyu` (`--emotion happy`) | 32 kHz | 5.94 s / 47.5 KB | 3.40 s | `u2-tts-output/06_zh_cn_male_chenyu_happy.mp3` |
| 本地 `.txt` 上传异步 | `cn_female_shasha_intellectual` | 32 kHz | 13.03 s / 104.3 KB | 14.19 s | `u2-tts-output/07_zh_shasha_intellectual_txtfile.mp3` |

---

## 3. 中性二次元青少年音色调参配方（无需克隆）

经两轮 10 组对比试听，筛选出 3 组最贴合“男女差异小 + 青少年学生感 + 二次元气质”的参数配方（全部存放在 `u2-tts-output/anime_neutral_tuning/`）：

1. **首选 · 元气中性少年感**：`cn_male_chenyu_fluent --pitch 74 --bright 65 --speed 50`
   - 样本：`refine2_chenyu_fluent_p74_b65_s50.mp3`
2. **自然度最高 · 女声反串清秀少年风**：`cn_female_shasha --pitch 32 --bright 65 --speed 56`（更清脆可用 `pitch=35, bright=72, speed=58`）
   - 样本：`cand1_shasha_p32_b65_s56.mp3` / `refine1_shasha_p35_b72_s58.mp3`
3. **强情绪二次元番剧感**：`cn_male_chenyu --pitch 68 --bright 64 --speed 54 --emotion happy`（日常冷静去掉 `--emotion`，改为 `pitch=74, bright=68, speed=55`）
   - 样本：`refine3_chenyu_p68_b64_s54_happy.mp3` / `refine4_chenyu_p74_b68_s55.mp3`

---

## 4. 方舟参考音频复刻 & 同源 10 情绪矩阵

基于参考音频 `参考音频.mp3`（9.97 s、16 kHz 单声道 MP3），通过 `u2-tts-clone-pro` 的**音色与风格解耦机制**（`clone_audio` 锁定原参考音色 + `clone_prompt` 注入情绪风格参考音频与对应文本），成功在不跑偏原音色的前提下构建了完整的 **10 情绪同源分身矩阵**（全部已注册在账号 `voice_cloning` 列表下）：

| 情绪分类 | 情绪风格 | 已注册 `voice_id` | 风格源构造方法 | 归档 Demo（32 kHz WAV） |
| :--- | :--- | :--- | :--- | :--- |
| 基准 | 日常温和 | `fangzhou_clone_v1` | 纯 `clone_audio` | `u2-tts-output/voice_clone/01_clone_demo_preview.wav` |
| 基准强化 | 轻度活泼 | `fangzhou_clone_v2` | 自参考 `clone_prompt` + 情绪文案 | `u2-tts-output/voice_clone/02_clone_v2_prompt_expressive.wav` |
| 正向高能 | 开心 / 元气惊喜 | `fangzhou_emo_happy` | `cn_male_chenyu` (`emotion=happy`, p70/b65/s54) | `u2-tts-output/voice_clone/emotion_transfer/fangzhou_transfer_happy.wav` |
| 正向高能 | 惊讶 | `fangzhou_emo_surprised` | `cn_male_chenyu` (`emotion=happy`, p78/b75/s58 + 惊讶句式) | `u2-tts-output/voice_clone/emotion_transfer/fangzhou_transfer_surprised.wav` |
| 正向高能 | 激昂大声 | `fangzhou_emo_loudly` | `cn_male_chenyu` (`emotion=loudly`, p70/b70/s54) | `u2-tts-output/voice_clone/emotion_transfer/fangzhou_transfer_loudly.wav` |
| 正向高能 | 撒娇 | `fangzhou_emo_sajiao` | `cn_female_xiaodi_warm` (p64/b65/s46 + 撒娇语气词) | `u2-tts-output/voice_clone/emotion_transfer/fangzhou_transfer_sajiao.wav` |
| 轻柔陪伴 | 温柔哄睡 | `fangzhou_emo_soothing` | `cn_female_xiaodi_warm` (p46/b34/s36/v42 + 晚安句式) | `u2-tts-output/voice_clone/emotion_transfer/fangzhou_transfer_soothing.wav` |
| 轻柔陪伴 | 耳语 / 悄悄话 | `fangzhou_emo_whisper` | `cn_male_chenyu` (`emotion=whisper`, p70/b65/s54) | `u2-tts-output/voice_clone/emotion_transfer/fangzhou_transfer_whisper.wav` |
| 负向互动 | 低落 / 叹气安慰 | `fangzhou_emo_depressed` | `cn_male_chenyu` (`emotion=depressed`, p70/b65/s54) | `u2-tts-output/voice_clone/emotion_transfer/fangzhou_transfer_depressed.wav` |
| 负向互动 | 悲伤委屈 | `fangzhou_emo_sad` | `cn_male_chenyu` (`emotion=sad`, p72/b45/s44) | `u2-tts-output/voice_clone/emotion_transfer/fangzhou_transfer_sad.wav` |
| 负向互动 | 傲娇 / 催促生气 | `fangzhou_emo_angry` | `cn_male_chenyu` (`emotion=angry`, p70/b65/s50) | `u2-tts-output/voice_clone/emotion_transfer/fangzhou_transfer_angry.wav` |

---

## 5. 核心实测经验与避坑清单

1. **采样率硬规则**：非 ASEAN8 音色默认 `32000` Hz；ASEAN8 东盟 8 国音色必须显式传 `--audio-sample-rate 24000` 及对应 `--language`。
2. **`emotion` 支持真相**：
   - 系统音色里实测**仅 `cn_male_chenyu` 支持 `voice_setting.emotion`**，其余 8 个测试中文音色均报 `100001 (emotion not supported)`。
   - 服务端实际支持的枚举共 **7 个**：`happy`、`angry`、`depressed`、`whisper`、`loudly`、`neutral`，以及本地脚本未写但服务端原生支持的 **`sad`**。
3. **克隆输入约束**：`u2-tts-clone-pro` 要求 `clone_audio` 与 `prompt_audio` 均为**单声道 WAV 且时长 5–120 秒**（macOS 可用 `afconvert -f WAVE -d LEI16@16000 -c 1 in.mp3 out.wav` 无损转换）。
4. **跨源情绪迁移非常有效**：无需原声本人录制各种情绪，只需用表现力强的 5–10 秒单声道风格音频作为 `clone_prompt`，即可将**耳语气声、叹气、哭腔、撒娇尾音、惊讶重音、哄睡慢速**高保真迁移到目标克隆音色上，且几乎不破坏原音色辨识度。
5. **权限现状（待办）**：当前 `tp-...` Token Plan Key 可以调用 `/v1/audio/voices/clone` 注册克隆音色并获得 `demo_audio`，但在调用 `/v1/audio/speech/tasks`（`model=u2-tts-clone`）正式异步合成时返回 `HTTP 404 / status_code=100105 (no model u2-tts-clone permission)`。后续只需在云知声 MaaS 控制台开通 `u2-tts-clone` 推理权限（或更换已开通权限的 Key），即可通过 LLM 情绪路由直接调用上述 10 个分身 `voice_id`。
6. **文本编排小贴士**：长文中顿号（`、`）停顿接近句号，建议精简；拟声词“哈哈”容易被照字念出，优先通过短句、感叹/反问标点（`？！`）和语气助词（“哇”“嘛”“呀”“呢”）驱动韵律。

---

## 6. 快速复现命令

```bash
# 1. 初始化本地密钥（填入真实 token_plan_api_key）
cp u2-tts-pro/config/api-keys.example.json u2-tts-pro/config/api-keys.json
cp u2-tts-clone-pro/config/api-keys.example.json u2-tts-clone-pro/config/api-keys.json

# 2. 使用推荐中性二次元配方合成
python3 u2-tts-pro/scripts/synthesize_speech.py \
  --voice-id "cn_male_chenyu_fluent" \
  --pitch 74 --bright 65 --speed 50 \
  --audio-sample-rate 32000 \
  --text "你的测试文案"

# 3. 开通 u2-tts-clone 推理权限后，调用方舟情绪分身合成
python3 u2-tts-pro/scripts/synthesize_speech.py \
  --voice-id "fangzhou_emo_happy" \
  --audio-sample-rate 32000 \
  --text "太棒啦，今天的航行任务全部完成！"
```
