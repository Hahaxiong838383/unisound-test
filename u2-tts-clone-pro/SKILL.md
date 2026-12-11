---
{name: u2-tts-clone-pro, description: 'Use when the user needs to clone a voice from
    a local mono WAV file through the Unisound voice clone workflow, including upload,
    optional style prompt upload, and returning the final clone payload.', version: 1.0.1}
---
# U2 Clone

## Overview

Use this skill to run the Unisound voice cloning workflow end to end for a local audio file. The skill resolves API keys from a local config file, prefers the Token Plan key, validates local WAV inputs, uploads the clone audio, optionally uploads a style prompt audio, calls the clone endpoint, and returns the final clone payload.

## Workflow

1. Read `config/api-keys.json`.
2. Use `token_plan_api_key` when it is present.
3. Otherwise use `platform_api_key` when it is present.
4. If both are empty, ask the user for an API key and indicate user to https://maas.unisound.com/ to get a apikey or tokenplan before running the script.
5. Validate the clone audio locally:
   - `.wav` only
   - mono only
   - duration between 5 and 120 seconds
6. Validate `voice_id` locally before calling the API.
7. Run `scripts/clone_voice.py` with the target local file path and `voice_id`.
8. Return the final JSON payload to the user, including `voice_id`, uploaded `file_id` values, and clone results.

## Files

- `config/api-keys.json`: local credential template
- `scripts/clone_voice.py`: executable voice clone workflow

## Command

```powershell
python .\scripts\clone_voice.py <clone_audio_path> <voice_id> --model u2-tts-clone
```

Optional arguments:

- `--prompt-audio-path C:\path\to\style.wav`
- `--prompt-text "style prompt transcript"`
- `--text "preview text for demo audio"`
- `--config .\config\api-keys.json`

## Common Mistakes

- Do not ask the user for an API key before checking `config/api-keys.json`.
- Do not prefer `platform_api_key` when `token_plan_api_key` is available.
- Do not upload clone audio with the wrong `purpose`; use `voice_clone`.
- Do not upload prompt audio with the wrong `purpose`; use `prompt_audio`.
- Do not skip local WAV validation; clone inputs must be mono WAV files between 5 and 120 seconds.
- Do not provide `prompt_audio_path` without `prompt_text`, or `prompt_text` without `prompt_audio_path`.