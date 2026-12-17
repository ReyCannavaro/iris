"""Optional API-backed image generator for Iris when the user supplies API keys."""

from __future__ import annotations

import argparse
import base64
import json
import os
import sys
import urllib.error
import urllib.request
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parent))
from _iris_utils import load_env_upwards


def _post_json(url: str, payload: dict, headers: dict[str, str]) -> dict:
    req = urllib.request.Request(
        url,
        data=json.dumps(payload).encode("utf-8"),
        headers=headers,
        method="POST",
    )
    try:
        with urllib.request.urlopen(req, timeout=120) as resp:
            return json.loads(resp.read().decode("utf-8"))
    except urllib.error.HTTPError as exc:
        err_body = exc.read().decode("utf-8", errors="replace")
        raise RuntimeError(f"HTTP {exc.code} from {url}: {err_body}") from exc


def _generate_gemini(
    prompt: str, out_path: Path, api_key: str, model: str, aspect_ratio: str
) -> None:
    url = f"https://generativelanguage.googleapis.com/v1beta/models/{model}:generateContent"
    payload = {
        "contents": [{"parts": [{"text": prompt}]}],
        "generationConfig": {
            "responseModalities": ["TEXT", "IMAGE"],
            "imageConfig": {"aspectRatio": aspect_ratio},
        },
    }
    data = _post_json(
        url,
        payload,
        {"Content-Type": "application/json", "x-goog-api-key": api_key},
    )
    for cand in data.get("candidates", []):
        for part in cand.get("content", {}).get("parts", []):
            inline = part.get("inlineData")
            if inline and inline.get("data"):
                out_path.parent.mkdir(parents=True, exist_ok=True)
                out_path.write_bytes(base64.b64decode(inline["data"]))
                return
    raise RuntimeError(f"No image data returned by Gemini: {data}")


def _generate_openai(prompt: str, out_path: Path, api_key: str, model: str, size: str) -> None:
    payload = {
        "model": model,
        "prompt": prompt,
        "size": size,
        "n": 1,
    }
    data = _post_json(
        "https://api.openai.com/v1/images/generations",
        payload,
        {"Content-Type": "application/json", "Authorization": f"Bearer {api_key}"},
    )
    first = (data.get("data") or [{}])[0]
    if first.get("b64_json"):
        out_path.parent.mkdir(parents=True, exist_ok=True)
        out_path.write_bytes(base64.b64decode(first["b64_json"]))
        return
    if first.get("url"):
        out_path.parent.mkdir(parents=True, exist_ok=True)
        with urllib.request.urlopen(first["url"], timeout=60) as resp:
            out_path.write_bytes(resp.read())
        return
    raise RuntimeError(f"No image returned by OpenAI: {data}")


def main() -> None:
    load_env_upwards()
    parser = argparse.ArgumentParser(
        description="Optional API image generator for Iris (use built-in image-generator if no key)."
    )
    parser.add_argument("--prompt", required=True)
    parser.add_argument("--out", required=True)
    parser.add_argument("--backend", default="gemini", choices=["gemini", "openai"])
    parser.add_argument("--aspect-ratio", default="1:1", help="Gemini aspectRatio (1:1, 9:16, 16:9).")
    parser.add_argument("--size", default="1024x1024", help="OpenAI image size.")
    parser.add_argument("--model", default=None)
    parser.add_argument("--api-key", default=None)
    args = parser.parse_args()

    out_path = Path(args.out)
    if args.backend == "gemini":
        key = args.api_key or os.environ.get("GEMINI_API_KEY", "")
        if not key:
            raise RuntimeError(
                "GEMINI_API_KEY not found. Either ask the user for a key or use Antigravity's built-in image-generator tool."
            )
        model = args.model or "gemini-nano-banana-3"
        _generate_gemini(args.prompt, out_path, key, model, args.aspect_ratio)
    else:
        key = args.api_key or os.environ.get("OPENAI_API_KEY", "")
        if not key:
            raise RuntimeError(
                "OPENAI_API_KEY not found. Either ask the user for a key or use Antigravity's built-in image-generator tool."
            )
        model = args.model or "gpt-image-1"
        _generate_openai(args.prompt, out_path, key, model, args.size)

    print(json.dumps({"backend": args.backend, "output": str(out_path)}))


if __name__ == "__main__":
    main()
