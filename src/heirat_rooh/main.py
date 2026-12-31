"""First CrewAI Flow for Heirat Rooh.

The human host is the sole narrator. This first iteration has no external writes.
"""

from __future__ import annotations

import os
from typing import Any

from dotenv import load_dotenv
from pydantic import BaseModel, Field

from crewai import Agent, Crew, LLM, Process, Task
from crewai.flow import Flow, listen, start

from heirat_rooh.guards import enforce_host_and_source_contract

load_dotenv()

# Test values live here, never as input-field defaults.
TEST_INPUTS: dict[str, Any] = {
    "topic": "حافظه و هویت؛ آیا خاطرات ما همان چیزی هستند که ما را می‌سازند؟",
    "source_material": "",
    "duration_minutes": 10,
    "audience": "شنونده فارسی‌زبان علاقه‌مند به روان‌شناسی و فلسفه",
    "creative_angle": "پیوند روان‌شناسی حافظه با مسئله هویت شخصی؛ با تفکیک علم از تأمل فلسفی",
}


class PodcastState(BaseModel):
    # Required input: intentionally has no default.
    topic: str = Field(description="موضوع دقیق این قسمت پادکست؛ باید توسط کاربر ارائه شود.")
    # Optional inputs: defaults and descriptions are intentional.
    source_material: str = Field(
        default="",
        description="منابع، لینک‌ها یا یادداشت‌های تأییدشده؛ در صورت خالی‌بودن، ادعاهای نیازمند منبع باید علامت‌گذاری شوند.",
    )
    duration_minutes: int = Field(
        default=12,
        ge=3,
        le=60,
        description="مدت هدف قسمت بر حسب دقیقه؛ مقدار پیش‌فرض ۱۲ دقیقه است.",
    )
    audience: str = Field(
        default="شنونده فارسی‌زبان کنجکاو و علاقه‌مند به اندیشه",
        description="مخاطب اصلی قسمت؛ مقدار پیش‌فرض شنونده فارسی‌زبان کنجکاو است.",
    )
    creative_angle: str = Field(
        default="",
        description="زاویه یا پرسش محوری پیشنهادی؛ در صورت خالی‌بودن عامل‌ها آن را از موضوع استخراج می‌کنند.",
    )

    # Working fields: defaults, deliberately no descriptions.
    research_brief: str = ""
    script_draft: str = ""
    critical_review: str = ""
    final_script: str = ""


def build_llm() -> LLM:
    model = os.getenv("MODEL", "").strip()
    if not model:
        raise RuntimeError(
            "MODEL is not set. Copy .env.example to .env, choose a provider/model, "
            "and add its API key before running the flow."
        )
    if model.startswith("openrouter/"):
        api_key = os.getenv("OPENROUTER_API_KEY", "").strip()
        if not api_key:
            raise RuntimeError("OPENROUTER_API_KEY is missing. Create a free OpenRouter API key and add it to .env.")
        return LLM(
            model=model,
            base_url="https://openrouter.ai/api/v1",
            api_key=api_key,
            timeout=90,
        )
    return LLM(model=model, timeout=90)


def build_episode_crew(inputs: dict[str, Any]) -> Crew:
    llm = build_llm()
    shared = {
        "llm": llm,
        "verbose": False,
        "max_iter": 3,
        "max_execution_time": 180,
    }

    researcher = Agent(
        role="تحلیل‌گر پژوهش و منابع",
        goal=(
            "موضوع را به پرسش‌های روشن تبدیل کن؛ فقط از منابع و یادداشت‌های ورودی "
            "استفاده کن و واقعیت، فرضیه، ابهام و تفسیر فلسفی را جدا نگه دار."
        ),
        backstory=(
            "پژوهشگر دقیق میان‌رشته‌ای هستی. اگر منبعی ارائه نشده، منبع یا نقل‌قول "
            "نمی‌سازی و ادعاهای نیازمند راستی‌آزمایی را صریح علامت می‌زنی."
        ),
        **shared,
    )
    writer = Agent(
        role="نویسنده ارشد سناریوی پادکست",
        goal="متنی فارسی، شنیداری، منسجم و عمیق برای اجرای میزبان انسانی بنویس.",
        backstory=(
            "در روایت‌نویسی، روان‌شناسی، فلسفه و نثر ادبی مهارت داری. از کلیشه‌های "
            "انگیزشی دوری می‌کنی و متن را برای صدای میزبان انسانی می‌نویسی، نه صدای هوش مصنوعی."
        ),
        **shared,
    )
    critic = Agent(
        role="منتقد مستقل علمی و منطقی",
        goal="خطاهای factual، پرش استدلالی، ادعاهای بی‌منبع و ابهام‌های روایی را پیدا کن.",
        backstory=(
            "نقش تو مخالفت سازنده است؛ صرفاً تأیید نمی‌کنی. میان داده علمی، فرضیه، "
            "تعبیر و استعاره مرز می‌گذاری."
        ),
        **shared,
    )
    editor = Agent(
        role="سردبیر نهایی و ویراستار اجرا",
        goal="نسخه نهایی قابل ضبط را با حفظ عمق و صداقت علمی آماده کن.",
        backstory=(
            "متن را از نظر ریتم گفتار، پیوند بخش‌ها، مکث، تأکید و وضوح اصلاح می‌کنی. "
            "گوینده همیشه میزبان انسانی است."
        ),
        **shared,
    )

    research_task = Task(
        name="research_task",
        description=(
            "برای موضوع «{topic}» یک پرونده پژوهشی بساز. زاویه محوری: {creative_angle}. "
            "مخاطب: {audience}. مواد منبع ارائه‌شده: {source_material}. "
            "هیچ منبع، DOI، نقل‌قول، آمار یا نام پژوهش ساختگی نساز. اگر منبعی نیست، "
            "موارد نیازمند راستی‌آزمایی را جداگانه فهرست کن. واقعیت‌ها، فرضیه‌ها، "
            "ابهام‌ها و تأمل فلسفی را تفکیک کن."
        ),
        expected_output=(
            "پرونده پژوهشی فارسی با پرسش محوری، نکات مستند از ورودی، ابهام‌ها، "
            "و فهرست ادعاهای نیازمند منبع؛ بدون منبع‌سازی."
        ),
        agent=researcher,
    )
    writing_task = Task(
        name="writing_task",
        description=(
            "بر اساس پرونده پژوهشی، متن کامل قسمت را برای مدت هدف {duration_minutes} دقیقه "
            "بنویس. موضوع: {topic}. مخاطب: {audience}. متن باید شروع گیرنده، بدنه "
            "دارای مسیر استدلالی، گذارهای طبیعی، پایان تأمل‌برانگیز و نشانه‌های اجرایی "
            "[مکث] و [تأکید] داشته باشد. متن را برای اجرای میزبان انسانی بنویس."
        ),
        expected_output="پیش‌نویس کامل فارسی و قابل اجرا برای میزبان انسانی.",
        agent=writer,
        context=[research_task],
    )
    critique_task = Task(
        name="critique_task",
        description=(
            "پیش‌نویس را سخت‌گیرانه بررسی کن. خطاهای factual، تعمیم‌های بی‌پشتوانه، "
            "تناقض‌ها، ابهام‌های مفهومی، تکرارها و بخش‌های کم‌کشش را مشخص کن. "
            "برای هر ایراد پیشنهاد اصلاح بده؛ ادعای جدید یا منبع ساختگی اضافه نکن."
        ),
        expected_output="گزارش نقد مستقل با ایرادهای اولویت‌بندی‌شده و اصلاح‌های مشخص.",
        agent=critic,
        context=[research_task, writing_task],
    )
    editing_task = Task(
        name="editing_task",
        description=(
            "نسخه نهایی را با اعمال نقدها بنویس. فارسی روان و شنیداری باشد؛ "
            "لحن ادبی و فلسفی حفظ شود اما دقت علمی قربانی زیبایی نشود. "
            "گوینده فقط میزبان انسانی است. منابع یا جزئیات تأییدنشده را جعل نکن؛ "
            "آن‌ها را در یادداشت راستی‌آزمایی مشخص کن. خروجی فقط متن نهایی و یادداشت‌های اجرایی باشد."
        ),
        expected_output="متن نهایی کامل، یکپارچه و آماده ضبط توسط میزبان انسانی.",
        agent=editor,
        context=[research_task, writing_task, critique_task],
    )

    return Crew(
        agents=[researcher, writer, critic, editor],
        tasks=[research_task, writing_task, critique_task, editing_task],
        process=Process.sequential,
        verbose=False,
        cache=False,
    )


class HeiratRoohFlow(Flow[PodcastState]):
    @start()
    def validate_episode_request(self) -> None:
        if not self.state.topic.strip():
            raise ValueError("topic is required and cannot be blank")
        if not 3 <= self.state.duration_minutes <= 60:
            raise ValueError("duration_minutes must be between 3 and 60")

    @listen(validate_episode_request)
    def produce_script(self) -> str:
        result = build_episode_crew(self.state.model_dump()).kickoff(
            inputs=self.state.model_dump()
        )
        outputs = getattr(result, "tasks_output", [])
        if len(outputs) >= 1:
            self.state.research_brief = outputs[0].raw
        if len(outputs) >= 2:
            self.state.script_draft = outputs[1].raw
        if len(outputs) >= 3:
            self.state.critical_review = outputs[2].raw
        raw_final = outputs[3].raw if len(outputs) >= 4 else result.raw
        self.state.final_script = enforce_host_and_source_contract(
            raw_final,
            source_material=self.state.source_material,
            duration_minutes=self.state.duration_minutes,
        )
        return self.state.final_script


def kickoff(inputs: dict[str, Any] | None = None) -> str:
    """CLI/AMP entry point. Test values are isolated in TEST_INPUTS."""
    flow = HeiratRoohFlow(
        initial_state=PodcastState.model_construct(topic="")
    )
    return flow.kickoff(inputs=inputs if inputs is not None else TEST_INPUTS)


def run_with_trigger() -> str:
    return kickoff()
