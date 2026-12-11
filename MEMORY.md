# Project Memory — 云知声 U2-TTS & 音色复刻测试

> 最后更新：2026-12-11  
> 原则：仅沉淀经实测验证的技术事实、资产清单与避坑规则，**严禁写入任何 API Key、手机号或个人凭证**。

## 1. 服务与技能架构
- **TTS / Clone API Base URL**：`https://maas-api.hivoice.cn`（注意：`云知声 APIkey.rtf` 中的 `https://maas-api.unisound.com/v1` 适用于对话大模型 U2-Flash/U2-Med，语音合成与克隆走 `maas-api.hivoice.cn`）。
- **已下载公开技能（`skill.unisound.com/unisound` -> 语音及语言能力，无需登录即可下载）**：
  - `u2-tts-pro`（v1.0.2）：异步语音合成，脚本 `u2-tts-pro/scripts/synthesize_speech.py`。
  - `u2-tts-clone-pro`（v1.0.1）：声音复刻，脚本 `u2-tts-clone-pro/scripts/clone_voice.py`。
  - 云知声专区另有配套技能可供后续探索：`u2-tts-voicedesign-pro`（文本描述音色设计）、`u2-tts`（WebSocket 流式实时合成）、`u2-asr-pro`。
- **鉴权优先级**：脚本读取各技能目录下的 `config/api-keys.json`，优先级 `token_plan_api_key` > `platform_api_key`。

## 2. 经实测验证的接口规则与坑点
- **采样率**：非 ASEAN8 音色默认 `32000`；ASEAN8 东盟 8 语（`id/ms/my/lo/km/tl/th/vi`）必须显式传 `--audio-sample-rate 24000` + `--language`。
- **系统音色 `emotion` 支持**：遍历测试 9 个中文系统音色，**仅 `cn_male_chenyu` 支持 `voice_setting.emotion`**；其余（`cn_female_shasha`、`cn_male_chenyu_fluent`、`cn_female_xiaodi_warm`、`cn_female_jiajia`、`cn_female_ruolin`、`cn_male_jingming` 等）均返回 `status_code=100001`。
- **后端实测有效情绪枚举（7 个）**：`happy`、`angry`、`depressed`、`whisper`、`loudly`、`neutral` + **隐藏支持 `sad`**（本地 `synthesize_speech.py` 校验白名单未包含 `sad`，直接 POST `/v1/audio/speech/tasks` 返回 `status_code=0` 且哭腔委屈效果极好）。
- **克隆音频格式要求**：`clone_audio` 与 `prompt_audio` 均须为 **单声道 WAV，时长 5.0–120.0 秒**；MP3 转换命令：`afconvert -f WAVE -d LEI16@16000 -c 1 in.mp3 out.wav`。
- **模型绑定关系**：克隆音色必须使用 `model="u2-tts-clone"`（传 `model="u2-tts"` 报 `voice_id invalid`）。
- **当前账号权限状态**：Token Plan Key（`tp-...`）已具备 `u2-tts` 推理权限与 `/v1/audio/voices/clone` 注册+Demo 生成权限，但调用 `/v1/audio/speech/tasks` + `model=u2-tts-clone` 返回 `HTTP 404 / status_code=100105 (no model u2-tts-clone permission)`，需在 `https://maas.unisound.com/` 开通 `u2-tts-clone` 模型权限或使用已开通权限的 Key。
- **时延与排版细节**：直传文本异步合成约 3.4–4.6s；`.txt` 上传异步约 14s；长句中顿号（`、`）停顿偏长接近句号；拟声词“哈哈”会被照字读出而非真笑。

## 3. 中性二次元青少年调参甜点区
- **首选方案**：`cn_male_chenyu_fluent`，`pitch=74, bright=65, speed=50`（元气中性青少年，无成年男声低频，也无甜腻女声感）。
- **最自然备选**：`cn_female_shasha`，`pitch=32, bright=65, speed=56`（女声反串清秀少年；`pitch` 低于 25 会发闷偏成年男声，甜点区 `30–36`）。
- **情绪叠加方案**：`cn_male_chenyu`，`pitch=68–70, bright=64–65, speed=54` + `--emotion happy|whisper|depressed|angry`（叠加 `happy` 时 `pitch` 勿超 72，78 会偏幼龄小学生）。
- **排除底模**：`cn_male_jingming`（升调后仍有男声胸腔感）、`cn_female_jiajia`（降调偏沉闷）。

## 4. 同源复刻音色多情绪迁移范式（核心成果）
- **核心发现**：`u2-tts-clone-pro` 的 `clone_prompt`（`--prompt-audio-path` + `--prompt-text`）支持**跨说话人高保真情绪迁移**——`clone_audio` 锁死目标参考音频（`参考音频.mp3`），`prompt_audio` 传入 5–10 秒强情绪风格样音，可在几乎不跑偏目标音色的前提下迁移气声耳语、哭腔委屈、叹气低落、软糯撒娇、惊讶骤扬、哄睡慢速、激昂呐喊与傲娇生气。
- **风格源选型经验**：
  - 激昂 / 悲伤 / 开心 / 耳语 / 低落 / 生气：直接用 `cn_male_chenyu` 对应原生 `emotion`（`loudly` / `sad` / `happy` / `whisper` / `depressed` / `angry`）配 `pitch=70–72` 生成风格样音。
  - 惊讶：`cn_male_chenyu` + `emotion=happy` + `pitch=78, bright=75, speed=58` + 强反问感叹句（优于 `loudly`）。
  - 撒娇：`cn_female_xiaodi_warm` + `pitch=64, bright=65, speed=46` + “哎呀/嘛/呀/求求你啦”（远优于 `chenyu happy`）。
  - 温柔哄睡：`cn_female_xiaodi_warm` + `pitch=46, bright=34, speed=36, volume=42` + 睡前舒缓文本（与 `whisper` 明显区分）。
- **账号已注册方舟同源音色 ID 清单（共 11 个）**：
  - 基准：`fangzhou_clone_v1`、`fangzhou_clone_v2`
  - 9 大情绪分身：`fangzhou_emo_happy`、`fangzhou_emo_surprised`、`fangzhou_emo_loudly`、`fangzhou_emo_sajiao`、`fangzhou_emo_soothing`、`fangzhou_emo_whisper`、`fangzhou_emo_depressed`、`fangzhou_emo_sad`、`fangzhou_emo_angry`
- **业务落地建议**：LLM 生成回复时附带情绪标签，服务端按标签路由到对应 `fangzhou_emo_*` 分身 ID，实现“角色声线唯一 + 强情绪动态切换”。

## 5. 待办事项
- [ ] 在云知声 MaaS 控制台（`https://maas.unisound.com/`）为当前账号开通 `u2-tts-clone` 异步推理权限，或补充具备该权限的 `platform_api_key`。
- [ ] 权限开通后，实测 `u2-tts-clone` 推理端是否支持叠加 `speed`/`pitch`/`bright`/`emotion` 实时微调，以及批量验证 10 情绪分身在正式业务长句上的表现。
- [ ] 如需进一步降低互动延迟，评估云知声专区 `u2-tts` WebSocket 流式合成技能。
