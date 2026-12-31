"""Deterministic output checks and metadata for the podcast flow."""

from __future__ import annotations

import re


AI_NARRATOR_PATTERNS = (
    r"من به عنوان یک هوش مصنوعی",
    r"من به‌عنوان یک هوش مصنوعی",
    r"گوینده\s*:\s*هوش مصنوعی",
    r"راوی\s*:\s*هوش مصنوعی",
)


def enforce_host_and_source_contract(
    script: str,
    *,
    source_material: str,
    duration_minutes: int,
) -> str:
    """Apply non-negotiable rules in code, not only in agent prompts."""
    text = (script or "").strip()
    if not text:
        raise ValueError("The crew returned an empty script; refusing to finalize it.")

    for pattern in AI_NARRATOR_PATTERNS:
        if re.search(pattern, text, flags=re.IGNORECASE):
            raise ValueError(
                "The draft assigns narration to an AI. The only narrator must be the human host."
            )

    if not source_material.strip():
        warning = (
            "\n\n---\n**یادداشت راستی‌آزمایی پیش از ضبط:** "
            "منابع مستقلی به این اجرا پیوست نشده‌اند؛ ادعاهای علمی، تاریخی و آماری "
            "باید پیش از ضبط منبع‌گذاری و بررسی شوند. هیچ منبعی را از روی حدس اضافه نکن."
        )
        if "یادداشت راستی‌آزمایی پیش از ضبط" not in text:
            text += warning

    words = len(re.findall(r"\S+", text))
    estimated_minutes = max(1, round(words / 130))
    metadata = (
        "\n\n---\n"
        f"**برآورد اجرایی (محاسبه‌شده):** {words} واژه | "
        f"حدود {estimated_minutes} دقیقه با سرعت ۱۳۰ واژه در دقیقه "
        f"(هدف درخواستی: {duration_minutes} دقیقه).\n"
        "**گوینده:** میزبان انسانی پادکست."
    )
    return text + metadata
