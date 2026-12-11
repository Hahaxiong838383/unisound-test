#!/usr/bin/env python3
import argparse
import json
import mimetypes
import re
import sys
import uuid
import wave
from pathlib import Path
from urllib import error, request


BASE_URL = "https://maas-api.hivoice.cn"
UPLOAD_URL = f"{BASE_URL}/v1/files/upload"
CLONE_URL = f"{BASE_URL}/v1/audio/voices/clone"
MIN_AUDIO_SECONDS = 5.0
MAX_AUDIO_SECONDS = 120.0
VOICE_ID_PATTERN = re.compile(r"^[A-Za-z][A-Za-z0-9_-]{6,62}[A-Za-z0-9]$")


class SkillError(Exception):
    pass


def load_api_keys(config_path: Path) -> dict:
    if not config_path.exists():
        raise SkillError(
            f"API key config not found: {config_path}. "
            "Please create the file or ask the user for an API key first."
        )

    try:
        return json.loads(config_path.read_text(encoding="utf-8-sig"))
    except json.JSONDecodeError as exc:
        raise SkillError(f"Invalid JSON in API key config: {config_path}") from exc


def resolve_api_key(keys: dict) -> str:
    token_plan_key = (keys.get("token_plan_api_key") or "").strip()
    platform_key = (keys.get("platform_api_key") or "").strip()

    if token_plan_key:
        return token_plan_key
    if platform_key:
        return platform_key

    raise SkillError(
        "No usable API key found. Ask the user for an API key first. "
        "Priority: token_plan_api_key > platform_api_key."
    )


def validate_voice_id(voice_id: str) -> None:
    if VOICE_ID_PATTERN.fullmatch(voice_id):
        return

    raise SkillError(
        "Invalid voice_id. It must be 8-64 characters, start with a letter, "
        "contain only letters, numbers, hyphens, or underscores, and end with "
        "a letter or number."
    )


def read_wav_metadata(file_path: Path) -> dict:
    if file_path.suffix.lower() != ".wav":
        raise SkillError(f"Audio file must be a .wav file: {file_path}")

    try:
        with wave.open(str(file_path), "rb") as wav_file:
            channels = wav_file.getnchannels()
            sample_rate = wav_file.getframerate()
            frame_count = wav_file.getnframes()
    except wave.Error as exc:
        raise SkillError(f"Invalid WAV file: {file_path}") from exc

    duration_seconds = frame_count / sample_rate if sample_rate else 0.0
    if channels != 1:
        raise SkillError(
            f"Audio file must be mono. Got {channels} channels: {file_path}"
        )
    if duration_seconds < MIN_AUDIO_SECONDS or duration_seconds > MAX_AUDIO_SECONDS:
        raise SkillError(
            f"Audio duration must be between {MIN_AUDIO_SECONDS:.0f} and "
            f"{MAX_AUDIO_SECONDS:.0f} seconds. Got {duration_seconds:.2f}s: {file_path}"
        )

    return {
        "channels": channels,
        "sample_rate": sample_rate,
        "frame_count": frame_count,
        "duration_seconds": duration_seconds,
    }


def validate_prompt_inputs(prompt_audio_path: Path | None, prompt_text: str | None) -> None:
    if prompt_audio_path and not prompt_text:
        raise SkillError("prompt_text is required when prompt_audio_path is provided.")
    if prompt_text and not prompt_audio_path:
        raise SkillError("prompt_audio_path is required when prompt_text is provided.")


def http_json(url: str, method: str, headers: dict, body: bytes | None = None) -> dict:
    req = request.Request(url=url, data=body, headers=headers, method=method)
    try:
        with request.urlopen(req, timeout=60) as resp:
            raw = resp.read().decode("utf-8")
            return json.loads(raw) if raw else {}
    except error.HTTPError as exc:
        detail = exc.read().decode("utf-8", errors="replace")
        raise SkillError(f"HTTP {exc.code} for {url}: {detail}") from exc
    except error.URLError as exc:
        raise SkillError(f"Request failed for {url}: {exc}") from exc


def ensure_api_success(response_data: dict, operation: str) -> None:
    base_resp = response_data.get("base_resp") or {}
    status_code = base_resp.get("status_code")
    if status_code in (None, 0):
        return

    status_msg = base_resp.get("status_msg") or "Unknown API error"
    raise SkillError(
        f"{operation} failed with status_code={status_code}: {status_msg}. "
        f"Response: {json.dumps(response_data, ensure_ascii=False)}"
    )


def build_multipart_form(
    fields: dict[str, str], file_field: str, file_path: Path
) -> tuple[bytes, str]:
    boundary = f"----CodexBoundary{uuid.uuid4().hex}"
    lines: list[bytes] = []

    for name, value in fields.items():
        lines.append(f"--{boundary}".encode())
        lines.append(f'Content-Disposition: form-data; name="{name}"'.encode())
        lines.append(b"")
        lines.append(value.encode("utf-8"))

    mime_type = mimetypes.guess_type(file_path.name)[0] or "application/octet-stream"
    file_bytes = file_path.read_bytes()

    lines.append(f"--{boundary}".encode())
    lines.append(
        f'Content-Disposition: form-data; name="{file_field}"; filename="{file_path.name}"'.encode()
    )
    lines.append(f"Content-Type: {mime_type}".encode())
    lines.append(b"")
    lines.append(file_bytes)
    lines.append(f"--{boundary}--".encode())
    lines.append(b"")

    body = b"\r\n".join(lines)
    content_type = f"multipart/form-data; boundary={boundary}"
    return body, content_type


def upload_file(api_key: str, file_path: Path, purpose: str) -> dict:
    body, content_type = build_multipart_form(
        fields={"purpose": purpose},
        file_field="file",
        file_path=file_path,
    )
    headers = {
        "Authorization": f"Bearer {api_key}",
        "Content-Type": content_type,
    }
    response_data = http_json(UPLOAD_URL, "POST", headers, body)
    ensure_api_success(response_data, f"Upload file for purpose={purpose}")
    return response_data


def extract_file_id(upload_resp: dict) -> str:
    file_info = upload_resp.get("file") or {}
    file_id = file_info.get("file_id")
    if not file_id:
        raise SkillError(
            f"Upload succeeded but file_id is missing: "
            f"{json.dumps(upload_resp, ensure_ascii=False)}"
        )
    return str(file_id)


def build_clone_payload(
    file_id: str,
    voice_id: str,
    model: str,
    text: str | None,
    prompt_audio_file_id: str | None,
    prompt_text: str | None,
) -> dict:
    payload = {
        "file_id": int(file_id),
        "voice_id": voice_id,
        "model": model,
    }
    if text:
        payload["text"] = text
    if prompt_audio_file_id and prompt_text:
        payload["clone_prompt"] = {
            "prompt_audio": int(prompt_audio_file_id),
            "prompt_text": prompt_text,
        }
    return payload


def clone_voice(api_key: str, payload: dict) -> dict:
    body = json.dumps(payload, ensure_ascii=False).encode("utf-8")
    headers = {
        "Authorization": f"Bearer {api_key}",
        "Content-Type": "application/json",
    }
    response_data = http_json(CLONE_URL, "POST", headers, body)
    ensure_api_success(response_data, "Clone voice")
    return response_data


def build_result_summary(
    clone_audio_path: Path,
    voice_id: str,
    clone_file_id: str,
    prompt_file_id: str | None,
    clone_response: dict,
    clone_audio_metadata: dict | None = None,
    prompt_audio_metadata: dict | None = None,
) -> dict:
    summary = {
        "clone_audio_path": str(clone_audio_path),
        "voice_id": voice_id,
        "clone_file_id": clone_file_id,
        "prompt_file_id": prompt_file_id,
        "demo_audio_present": bool(clone_response.get("demo_audio")),
        "input_sensitive": clone_response.get("input_sensitive"),
        "input_sensitive_type": clone_response.get("input_sensitive_type"),
    }
    if clone_audio_metadata:
        summary["clone_audio_duration_seconds"] = round(
            clone_audio_metadata["duration_seconds"], 2
        )
    if prompt_audio_metadata:
        summary["prompt_audio_duration_seconds"] = round(
            prompt_audio_metadata["duration_seconds"], 2
        )
    return summary


def render_json_for_output(data: dict, encoding: str | None) -> str:
    pretty = json.dumps(data, ensure_ascii=False, indent=2)
    if not encoding:
        return pretty

    try:
        pretty.encode(encoding)
        return pretty
    except UnicodeEncodeError:
        return json.dumps(data, ensure_ascii=True, indent=2)


def parse_args() -> argparse.Namespace:
    parser = argparse.ArgumentParser(
        description="Upload clone audio and create a cloned voice."
    )
    parser.add_argument("clone_audio_path", help="Path to the clone reference WAV file")
    parser.add_argument("voice_id", help="Custom voice ID to create")
    parser.add_argument("--prompt-audio-path", default=None)
    parser.add_argument("--prompt-text", default=None)
    parser.add_argument("--text", default=None, help="Optional preview text")
    parser.add_argument("--model", default="u2-tts-clone", help="Clone model name")
    parser.add_argument(
        "--config",
        default=str(Path(__file__).resolve().parent.parent / "config" / "api-keys.json"),
        help="Path to the API key config JSON file",
    )
    return parser.parse_args()


def main() -> int:
    args = parse_args()

    clone_audio_path = Path(args.clone_audio_path).expanduser().resolve()
    if not clone_audio_path.exists() or not clone_audio_path.is_file():
        raise SkillError(f"Input file not found: {clone_audio_path}")

    prompt_audio_path = None
    if args.prompt_audio_path:
        prompt_audio_path = Path(args.prompt_audio_path).expanduser().resolve()
        if not prompt_audio_path.exists() or not prompt_audio_path.is_file():
            raise SkillError(f"Input file not found: {prompt_audio_path}")

    validate_prompt_inputs(prompt_audio_path, args.prompt_text)
    validate_voice_id(args.voice_id)

    clone_audio_metadata = read_wav_metadata(clone_audio_path)
    prompt_audio_metadata = None
    if prompt_audio_path:
        prompt_audio_metadata = read_wav_metadata(prompt_audio_path)

    config_path = Path(args.config).expanduser().resolve()
    keys = load_api_keys(config_path)
    api_key = resolve_api_key(keys)

    clone_upload_resp = upload_file(api_key, clone_audio_path, "voice_clone")
    clone_file_id = extract_file_id(clone_upload_resp)

    prompt_upload_resp = None
    prompt_file_id = None
    if prompt_audio_path:
        prompt_upload_resp = upload_file(api_key, prompt_audio_path, "prompt_audio")
        prompt_file_id = extract_file_id(prompt_upload_resp)

    payload = build_clone_payload(
        file_id=clone_file_id,
        voice_id=args.voice_id,
        model=args.model,
        text=args.text,
        prompt_audio_file_id=prompt_file_id,
        prompt_text=args.prompt_text,
    )
    clone_resp = clone_voice(api_key, payload)

    result = {
        "summary": build_result_summary(
            clone_audio_path=clone_audio_path,
            voice_id=args.voice_id,
            clone_file_id=clone_file_id,
            prompt_file_id=prompt_file_id,
            clone_response=clone_resp,
            clone_audio_metadata=clone_audio_metadata,
            prompt_audio_metadata=prompt_audio_metadata,
        ),
        "voice_id": args.voice_id,
        "clone_audio_path": str(clone_audio_path),
        "prompt_audio_path": str(prompt_audio_path) if prompt_audio_path else None,
        "clone_audio_metadata": clone_audio_metadata,
        "prompt_audio_metadata": prompt_audio_metadata,
        "clone_file_id": clone_file_id,
        "prompt_file_id": prompt_file_id,
        "clone_upload_response": clone_upload_resp,
        "prompt_upload_response": prompt_upload_resp,
        "clone_request_payload": payload,
        "clone_response": clone_resp,
    }
    print(render_json_for_output(result, sys.stdout.encoding))
    return 0


if __name__ == "__main__":
    try:
        raise SystemExit(main())
    except SkillError as exc:
        print(json.dumps({"error": str(exc)}, ensure_ascii=False, indent=2), file=sys.stderr)
        raise SystemExit(1)
