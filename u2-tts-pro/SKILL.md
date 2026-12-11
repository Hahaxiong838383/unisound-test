---
{name: u2-tts-pro, description: 'Use when the user needs asynchronous speech synthesis
    from direct text or a local text file, including ASEAN multilingual support (Indonesian,
    Malay, Burmese, Lao, Khmer, Filipino, Thai, Vietnamese), voice discovery, automatic
    model selection, task polling, and audio download.', version: 1.0.2}
---
# U2 TTS

## Overview

Use this skill to run the Unisound asynchronous speech synthesis workflow end to end. The skill resolves API keys from a local config file, prefers the Token Plan key, queries available voices, selects the correct model based on the chosen voice, supports direct text or uploaded text file input, supports the `--language` parameter for cross-language synthesis (including ASEAN8 languages), creates a speech task, polls for completion, downloads the generated audio, and returns the final payload.

## ASEAN8 Voice List

| ID | 音色ID | 模型 | 音色名称 | 语言代码 | 风格 | 描述 | 默认采样率 |
| --- | --- | --- | --- | --- | --- | --- | --- |
> **重要：ASEAN8 音色的默认采样率是 24000**，非 ASEAN 音色的默认采样率是 32000。调用 ASEAN8 音色时，务必带上 `--audio-sample-rate 24000`，否则可能失败。

| 1 | cn_female_jiajia | g4m | 佳佳(印尼语) | id | default | 婉静女声 |24000|
| 2 | cn_female_jiajia | g4m | 佳佳(马来语) | ms | default | 婉静女声 |24000|
| 3 | cn_female_jiajia | g4m | 佳佳(缅甸语) | my | default | 婉静女声 |24000|
| 4 | cn_female_jiajia | g4m | 佳佳(老挝语) | lo | default | 婉静女声 |24000|
| 5 | cn_female_shasha | g4m | 莎莎(柬埔寨语) | km | default | 清朗女声 |24000|
| 6 | cn_male_chenyu | g4m | 晨宇(菲律宾语) | tl | default | 清朗男声 |24000|
| 7 | cn_female_shasha | g4m | 莎莎(泰语) | th | default | 清朗女声 |24000|
| 8 | cn_female_shasha | g4m | 莎莎(越南语) | vi | default | 清朗女声 |24000|

## attention
1. **除了 ASEAN8 Voice List 中采样率是 24000，其余默认采样率是 32000(这一条要格外注意，分开处理)**
2. **除了 ASEAN8 Voice List 中采样率是 24000，其余默认采样率是 32000(这一条要格外注意，分开处理)**
3. **除了 ASEAN8 Voice List 中采样率是 24000，其余默认采样率是 32000(这一条要格外注意，分开处理)**
4. 中文默认发音人是 cn_male_chenyu
5. 英文默认发音人是 en_female_jane

## Workflow

1. Read `config/api-keys.json`. Use `token_plan_api_key` when present, otherwise `platform_api_key`.
2. If both are empty, ask the user for an API key and direct them to https://maas.unisound.com/.
3. Query available voices from `POST /v1/audio/voices/query`.
4. If `voice_id` is not provided, return available voices and stop so the user can choose.
5. If `voice_id` is provided:
   - system voice → use `model=u2-tts`
   - cloned voice → use `model=u2-tts-clone`
6. Accept direct `text` or a local `.txt` file, but not both.
7. For ASEAN8 voices, set the `language` field in `voice_setting` to the target language code and set 24000 as default sample-rate (e.g. `tl` for Filipino).
8. Create the async speech task, poll until it succeeds, then download the generated audio by `file_id`.

## Files

- `config/api-keys.json`: local credential template
- `scripts/synthesize_speech.py`: executable async TTS workflow

## Command

```bash
# General usage
python3 scripts/synthesize_speech.py --voice-id <voice_id> --text "hello world"

# Filipino (Tagalog) — 菲律宾语
python3 scripts/synthesize_speech.py \
  --voice-id "cn_male_chenyu" \
  --text "Ang ganda ng panahon ngayon!" \
  --language "tl" \
  --audio-sample-rate 24000

# Indonesian — 印尼语
python3 scripts/synthesize_speech.py \
  --voice-id "cn_female_jiajia" \
  --text "Halo, apa kabar?" \
  --language "id" \
  --audio-sample-rate 24000

# Thai — 泰语
python3 scripts/synthesize_speech.py \
  --voice-id "cn_female_shasha" \
  --text "สวัสดีครับ" \
  --language "th" \
  --audio-sample-rate 24000

# Vietnamese — 越南语
python3 scripts/synthesize_speech.py \
  --voice-id "cn_female_shasha" \
  --text "Xin chào!" \
  --language "vi" \
  --audio-sample-rate 24000
```

Optional arguments:

- `--text-file-path /path/to/input.txt`
- `--speed 50` / `--volume 50` / `--pitch 50` / `--bright 50`: voice setting (0–100)
- `--emotion happy`: happy / angry / depressed / whisper / loudly / neutral
- `--language zh`: language code (default `zh`). ASEAN codes: `id` (印尼), `ms` (马来), `my` (缅甸), `lo` (老挝), `km` (柬埔寨), `tl` (菲律宾), `th` (泰语), `vi` (越南)
- `--dialect yueyu`
- `--audio-sample-rate 24000`: 8000 / 16000 / 24000 / 32000。**ASEAN8 音色设为 24000**，非 ASEAN8 音色默认 32000。
- `--format mp3`: mp3 or pcm
- `--tone-rule "水泊梁山/水泊<py>po1</py>梁山"`
- `--output-path /path/to/output.mp3`
- `--poll-interval-seconds 3`
- `--timeout-seconds 300`
- `--config ./config/api-keys.json`

## Common Mistakes

- Do not ask the user for an API key before checking `config/api-keys.json`.
- Do not skip voice discovery when the user has not selected a `voice_id`.
- Do not choose `u2-tts-clone` for a system voice, or `u2-tts` for a cloned voice.
- Do not forget the `--language` parameter for ASEAN8 voices — omitting it defaults to `zh`.
- Do not use non-ASEAN8 default sample rate 32000 with ASEAN8 voices — ASEAN8 voices require `--audio-sample-rate 24000`.
- Do not provide both `text` and `text_file_path`, or neither.
- Do not upload non-`.txt` files as long-text input.
- Do not stop after task creation; poll until the task succeeds, fails, or times out.