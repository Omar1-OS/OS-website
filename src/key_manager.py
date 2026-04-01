from __future__ import annotations

from dataclasses import asdict, dataclass
from pathlib import Path
import json
from typing import Iterable

import requests


@dataclass
class ProviderConfig:
    provider: str
    key: str
    usage: str

    def model_dump(self) -> dict:
        return asdict(self)


def load_providers(path: Path) -> list[ProviderConfig]:
    data = json.loads(path.read_text(encoding="utf-8"))
    providers: list[ProviderConfig] = []
    for item in data:
        providers.append(
            ProviderConfig(
                provider=item["provider"],
                key=item["key"],
                usage=item.get("usage", ""),
            )
        )
    return providers


def _check_huggingface(key: str, timeout: int) -> tuple[bool, str]:
    r = requests.get(
        "https://huggingface.co/api/whoami-v2",
        headers={"Authorization": f"Bearer {key}"},
        timeout=timeout,
    )
    return (r.status_code == 200, f"HTTP {r.status_code}")


def _check_openrouter(key: str, timeout: int) -> tuple[bool, str]:
    r = requests.get(
        "https://openrouter.ai/api/v1/models",
        headers={"Authorization": f"Bearer {key}"},
        timeout=timeout,
    )
    return (r.status_code == 200, f"HTTP {r.status_code}")


def _check_groq(key: str, timeout: int) -> tuple[bool, str]:
    r = requests.get(
        "https://api.groq.com/openai/v1/models",
        headers={"Authorization": f"Bearer {key}"},
        timeout=timeout,
    )
    return (r.status_code == 200, f"HTTP {r.status_code}")


def _check_sambanova(key: str, timeout: int) -> tuple[bool, str]:
    r = requests.get(
        "https://api.sambanova.ai/v1/models",
        headers={"Authorization": f"Bearer {key}"},
        timeout=timeout,
    )
    return (r.status_code == 200, f"HTTP {r.status_code}")


def _check_byteplus(_: str, __: int) -> tuple[bool, str]:
    # BytePlus endpoints and auth flows vary by product; keep as manual verification.
    return False, "Manual check required (product-specific endpoint)"


def validate_and_filter_providers(
    providers: Iterable[ProviderConfig], timeout: int = 8
) -> tuple[list[ProviderConfig], list[str]]:
    active: list[ProviderConfig] = []
    failed: list[str] = []

    for p in providers:
        name = p.provider.lower().strip()
        try:
            if name == "hugging face":
                ok, meta = _check_huggingface(p.key, timeout)
            elif name == "openrouter":
                ok, meta = _check_openrouter(p.key, timeout)
            elif name == "groq":
                ok, meta = _check_groq(p.key, timeout)
            elif name == "sambanova":
                ok, meta = _check_sambanova(p.key, timeout)
            elif name == "byteplus":
                ok, meta = _check_byteplus(p.key, timeout)
            else:
                ok, meta = False, "Unsupported provider"
        except requests.RequestException as ex:
            ok, meta = False, f"Request failed: {ex.__class__.__name__}"

        if ok:
            active.append(p)
        else:
            failed.append(f"{p.provider}: {meta}")

    return active, failed
