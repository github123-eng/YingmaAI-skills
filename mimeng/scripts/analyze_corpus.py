from __future__ import annotations

import argparse
import collections
import csv
import hashlib
import json
import re
import statistics
import subprocess
import tempfile
from dataclasses import asdict, dataclass
from pathlib import Path

from pypdf import PdfReader


WCPLUS_PATTERNS = [
    "阿呆和他的新媒体朋友",
    "技术支撑传播武器库",
    "WCplus作者阿呆",
    "wonderfulcorporation",
    "公众号(点击打开二维码)",
    "数据部落",
    "askingfordata.com",
    "加入WC社群获得工具更新推送",
    "数据来自微信公众号平台",
    "WCplus仅作转化工具",
    "请勿将数据用于任何商业用途",
    "不承担任何法律责任",
]

AD_KEYWORDS = [
    "扫码",
    "二维码",
    "长按识别",
    "点击阅读原文",
    "购买",
    "下单",
    "优惠券",
    "原价",
    "现价",
    "售价",
    "包邮",
    "限时",
    "团购",
    "福利",
    "抽奖",
    "中奖",
    "商务合作",
    "广告",
    "赞助",
    "推广",
    "淘宝",
    "天猫",
    "京东",
    "小程序",
    "后台回复",
    "关注公众号",
    "客服",
    "领取",
    "课程",
    "报名",
    "训练营",
    "立减",
    "折扣",
    "买一送一",
    "复制淘口令",
    "咨询",
]

NARRATIVE_SIGNALS = [
    "我",
    "你",
    "她",
    "他",
    "我们",
    "朋友",
    "同事",
    "老板",
    "男朋友",
    "女朋友",
    "老公",
    "妈妈",
    "爸爸",
    "孩子",
    "婚姻",
    "爱情",
    "职场",
    "人生",
]

TOPIC_KEYWORDS = {
    "亲密关系": ["男朋友", "女朋友", "老公", "老婆", "恋爱", "分手", "前任", "结婚", "婚姻", "爱情", "渣男", "小三"],
    "女性成长": ["女生", "女人", "女神", "漂亮", "美貌", "独立", "性感", "变美", "少女", "闺蜜"],
    "职场赚钱": ["职场", "老板", "公司", "工作", "加班", "辞职", "工资", "年薪", "创业", "赚钱", "同事"],
    "家庭亲子": ["父母", "妈妈", "爸爸", "孩子", "高考", "家庭", "婆媳", "亲娃", "作业"],
    "社会热点": ["江歌", "刘鑫", "霍金", "杨超越", "蒋劲夫", "吴x波", "高考", "明星", "薛之谦"],
    "消费生活": ["买", "穿搭", "彩妆", "包包", "抽奖", "福利", "团购", "优惠", "推荐", "外卖"],
    "情绪吐槽": ["不爽", "滚", "去你", "凭什么", "受不了", "呵呵", "报警", "气", "老子", "特么"],
}


@dataclass
class ArticleRecord:
    file_name: str
    path: str
    date: str
    title: str
    pages: int
    raw_chars: int
    ocr_used: int
    ocr_chars: int
    ocr_image_count: int
    clean_chars: int
    ad_chars: int
    paragraph_count: int
    ad_paragraph_count: int
    sentence_count: int
    avg_sentence_len: float
    avg_paragraph_len: float
    title_len: int
    title_question: int
    title_exclamation: int
    title_number: int
    title_pronoun: int
    exclamation_count: int
    question_count: int
    topics: str
    opening_type: str
    ending_type: str


def parse_name(path: Path) -> tuple[str, str]:
    match = re.match(r"(?P<date>\d{4}_\d{2}_\d{2})\s+(?P<title>.+)$", path.stem)
    if not match:
        return "", path.stem
    return match.group("date").replace("_", "-"), match.group("title")


def normalize(text: str) -> str:
    text = text.replace("\r", "\n")
    text = re.sub(r"[ \t\u3000]+", " ", text)
    text = re.sub(r"\n{3,}", "\n\n", text)
    return text.strip()


def extract_pdf(path: Path) -> tuple[str, int, PdfReader]:
    reader = PdfReader(str(path))
    chunks = []
    for page in reader.pages:
        chunks.append(page.extract_text() or "")
    return "\n".join(chunks), len(reader.pages), reader


def parse_ocr_output(output: str) -> str:
    lines = []
    for line in output.splitlines():
        if line.startswith("<<<OCR_FILE "):
            continue
        lines.append(line)
    return "\n".join(lines).strip()


def run_ocr_images(ocr_bin: str, image_paths: list[Path], timeout_seconds: float = 8.0) -> tuple[str, int, list[str]]:
    chunks: list[str] = []
    failures: list[str] = []
    for image_path in image_paths:
        try:
            output = subprocess.check_output(
                [ocr_bin, str(image_path)],
                text=True,
                stderr=subprocess.DEVNULL,
                timeout=timeout_seconds,
            )
        except subprocess.TimeoutExpired:
            failures.append(f"{image_path.name}: timeout")
            continue
        except Exception as exc:
            failures.append(f"{image_path.name}: {exc}")
            continue
        text = parse_ocr_output(output)
        if text:
            chunks.append(text)
    return "\n\n".join(chunks), len(image_paths), failures


def ocr_low_text_pdf(reader: PdfReader, ocr_bin: str, temp_root: Path) -> tuple[str, int]:
    temp_root.mkdir(parents=True, exist_ok=True)
    seen: set[str] = set()
    image_paths: list[Path] = []
    for page in reader.pages:
        for image_index, image in enumerate(page.images):
            width, height = getattr(image.image, "size", (0, 0))
            if width < 120 or height < 120:
                continue
            digest = hashlib.sha256(image.data).hexdigest()
            if digest in seen:
                continue
            seen.add(digest)
            suffix = Path(image.name).suffix or ".jpg"
            image_path = temp_root / f"{digest[:16]}_{image_index}{suffix}"
            image_path.write_bytes(image.data)
            image_paths.append(image_path)
    if not image_paths:
        return "", 0
    text, image_count, failures = run_ocr_images(ocr_bin, image_paths)
    if failures:
        print(f"WARN OCR skipped {len(failures)} image(s): {'; '.join(failures[:3])}")
    return text, image_count


def remove_wcplus(text: str, title: str, date: str) -> str:
    lines = []
    for line in normalize(text).splitlines():
        stripped = line.strip()
        if not stripped:
            lines.append("")
            continue
        if any(pattern in stripped for pattern in WCPLUS_PATTERNS):
            continue
        if stripped in {title, date, "咪蒙"}:
            continue
        if stripped.startswith("网站:"):
            continue
        lines.append(stripped)
    return normalize("\n".join(lines))


def split_paragraphs(text: str) -> list[str]:
    parts = re.split(r"\n\s*\n|(?<=。)\n|(?<=！)\n|(?<=？)\n", text)
    return [part.strip() for part in parts if part.strip()]


def ad_score(paragraph: str, index: int, total: int) -> float:
    keyword_hits = sum(1 for kw in AD_KEYWORDS if kw in paragraph)
    narrative_hits = sum(1 for kw in NARRATIVE_SIGNALS if kw in paragraph)
    digit_ratio = sum(ch.isdigit() for ch in paragraph) / max(len(paragraph), 1)
    commercial_form = 1 if re.search(r"(https?://|www\.|\.com|微信|二维码|扫码|小程序|客服|原价|现价|￥|¥)", paragraph, re.I) else 0
    late_bonus = 1.6 if total and index / total > 0.72 else 0.0
    compact_bonus = 1.0 if len(paragraph) < 260 and keyword_hits >= 2 else 0.0
    long_story_discount = 1.0 if len(paragraph) > 380 and narrative_hits >= 3 else 0.0
    return keyword_hits * 1.15 + digit_ratio * 6.0 + commercial_form * 1.9 + late_bonus + compact_bonus - min(narrative_hits, 4) * 0.28 - long_story_discount


def clean_paragraphs(text: str, title: str, date: str) -> tuple[list[str], list[tuple[int, float, str]]]:
    paragraphs = split_paragraphs(remove_wcplus(text, title, date))
    clean = []
    ad_like = []
    total = len(paragraphs)
    for index, paragraph in enumerate(paragraphs):
        score = ad_score(paragraph, index, total)
        if score >= 5.2:
            ad_like.append((index, round(score, 2), paragraph))
        else:
            clean.append(paragraph)
    return clean, ad_like


def sentence_metrics(text: str) -> tuple[int, float]:
    sentences = [s.strip() for s in re.split(r"[。！？!?…\n]+", text) if s.strip()]
    if not sentences:
        return 0, 0.0
    return len(sentences), round(statistics.mean(len(s) for s in sentences), 2)


def classify_topics(title: str, clean_text: str) -> list[str]:
    blob = title + "\n" + clean_text[:2200]
    scored = []
    for topic, keywords in TOPIC_KEYWORDS.items():
        score = sum(blob.count(keyword) for keyword in keywords)
        if score:
            scored.append((topic, score))
    return [topic for topic, _ in sorted(scored, key=lambda item: item[1], reverse=True)[:3]]


def classify_opening(paragraphs: list[str], title: str) -> str:
    first = next((p for p in paragraphs if len(p) >= 16), "")
    if not first:
        return "empty"
    if first.startswith("“") or "：" in first[:50] or '"' in first[:20]:
        return "dialogue_or_quote"
    if "？" in first[:80] or "?" in first[:80]:
        return "question_hook"
    if any(word in first[:120] for word in ["昨天", "今天", "前几天", "有一天", "最近", "朋友", "同事", "读者"]):
        return "scene_or_anecdote"
    if any(word in title + first[:100] for word in ["江歌", "刘鑫", "霍金", "杨超越", "蒋劲夫", "吴x波", "薛之谦"]):
        return "hot_event"
    if any(word in first[:100] for word in ["靠", "呵呵", "凭什么", "不是", "最", "必须"]):
        return "blunt_judgment"
    return "direct_setup"


def classify_ending(paragraphs: list[str]) -> str:
    last = next((p for p in reversed(paragraphs) if len(p) >= 16), "")
    if not last:
        return "empty"
    if "？" in last[-120:] or "!" in last[-120:] or "！" in last[-120:]:
        return "emotional_push"
    if any(word in last[-160:] for word in ["所以", "愿你", "希望", "记住", "真正", "不过是", "而是"]):
        return "aphorism_or_takeaway"
    if len(last) <= 90:
        return "short_punchline"
    return "soft_close"


def quantiles(values: list[float]) -> dict[str, float]:
    values = sorted(v for v in values if v is not None)
    if not values:
        return {}

    def q(percent: float) -> float:
        index = round((len(values) - 1) * percent)
        return round(values[index], 2)

    return {
        "min": round(values[0], 2),
        "p25": q(0.25),
        "median": q(0.5),
        "p75": q(0.75),
        "p90": q(0.9),
        "max": round(values[-1], 2),
    }


def title_pattern_counts(records: list[ArticleRecord]) -> dict[str, int]:
    counts = collections.Counter()
    for record in records:
        title = record.title
        if "？" in title or "?" in title:
            counts["question"] += 1
        if "！" in title or "!" in title:
            counts["exclamation"] += 1
        if re.search(r"\d+", title):
            counts["number"] += 1
        if any(word in title for word in ["我", "你", "我们", "她", "他"]):
            counts["pronoun"] += 1
        if "不是" in title or "而是" in title:
            counts["not_but"] += 1
        if "最" in title:
            counts["superlative"] += 1
        if any(word in title for word in ["凭什么", "为什么", "怎么", "如何"]):
            counts["why_how"] += 1
        if any(word in title for word in ["滚", "老子", "特么", "TM", "妈耶", "呵呵", "卧槽"]):
            counts["spoken_intensifier"] += 1
        if "分享图片" in title:
            counts["image_share"] += 1
    return dict(counts)


def char_ngrams(text: str, n: int) -> collections.Counter[str]:
    cleaned = re.sub(r"\s+", "", text)
    cleaned = re.sub(r"[^\u4e00-\u9fffA-Za-z0-9]+", "", cleaned)
    counter: collections.Counter[str] = collections.Counter()
    for index in range(max(0, len(cleaned) - n + 1)):
        gram = cleaned[index : index + n]
        if re.search(r"[\u4e00-\u9fff]", gram):
            counter[gram] += 1
    return counter


def write_csv(path: Path, fieldnames: list[str], rows: list[dict]) -> None:
    with path.open("w", newline="", encoding="utf-8") as handle:
        writer = csv.DictWriter(handle, fieldnames=fieldnames)
        writer.writeheader()
        writer.writerows(rows)


def make_analysis_md(summary: dict) -> str:
    topics = "\n".join(f"- `{k}`: {v}" for k, v in summary["topic_distribution"].items())
    title_patterns = "\n".join(f"- `{k}`: {v}" for k, v in summary["title_patterns"].items())
    openings = "\n".join(f"- `{k}`: {v}" for k, v in summary["opening_types"].items())
    endings = "\n".join(f"- `{k}`: {v}" for k, v in summary["ending_types"].items())
    return f"""# Mimeng Corpus Analysis

生成时间：2026-05-04

## Scope

- 全量读取 PDF：{summary["pdf_count"]} 个
- 成功抽取正文：{summary["article_count"]} 篇
- 清洗后正文字符数：{summary["total_clean_chars"]:,}
- OCR 补读文章：{summary["ocr_article_count"]} 篇
- OCR 补读字符数：{summary["total_ocr_chars"]:,}
- OCR 图片数：{summary["total_ocr_images"]:,}
- 识别并隔离疑似广告段落：{summary["total_ad_paragraphs"]:,} 段
- 疑似广告字符数：{summary["total_ad_chars"]:,}

## Cleaning Rules

1. 删除 WCplus 导出页眉、工具声明、网站和公众号信息。
2. 对低文本 PDF 执行 macOS Vision OCR，补读图片页正文。
3. 将包含扫码、二维码、购买、优惠、客服、课程、报名、抽奖等商业词的段落标记为疑似广告。
4. 结合段落位置处理：靠后段落更容易被判为广告，但如果有明显叙事信号，会降低广告分。
5. 原 PDF 不修改；疑似广告只在统计和写作 DNA 提取时隔离。

## Corpus Shape

- 年份分布：{json.dumps(summary["year_distribution"], ensure_ascii=False)}
- 正文长度分位：{json.dumps(summary["clean_chars"], ensure_ascii=False)}
- 段落数量分位：{json.dumps(summary["paragraph_count"], ensure_ascii=False)}
- 平均句长分位：{json.dumps(summary["avg_sentence_len"], ensure_ascii=False)}
- 问号数量分位：{json.dumps(summary["question_count"], ensure_ascii=False)}
- 感叹号数量分位：{json.dumps(summary["exclamation_count"], ensure_ascii=False)}

## Topic Distribution

{topics}

## Title Pattern Counts

{title_patterns}

## Opening Types

{openings}

## Ending Types

{endings}

## Extracted Writing DNA

### Core Orientation

咪蒙式文章不是从“我掌握了什么知识”开始，而是从“读者心里已经有哪股气”开始。它的基本动作是把模糊情绪命名、把生活摩擦戏剧化、把读者的委屈改写成有攻击性的立场。

### Topic Engine

- 高优先级：亲密关系、女性处境、职场委屈、家庭亲子、社会热点。
- 判断标准：是否有强烈的现实摩擦；是否能让读者立刻站队；是否能把私人委屈升级成公共表达。
- 不适合：纯知识科普、低情绪密度的新闻搬运、需要大量中立权衡的议题。

### Structure Engine

1. 开头：问题、对话、朋友故事、热点事件或狠判断，必须在 3 段内给出冲突。
2. 中段：围绕一个主判断连续举例，每个例子只服务一个情绪推进，不展开复杂旁枝。
3. 转折：把个体故事上升为读者自己的处境，用“你以为...其实...”完成认知翻转。
4. 高潮：用短句、反问、排比、粗粝口语把情绪推高。
5. 结尾：给一句可转发的判断，不做学术式收束。

### Sentence Rhythm

- 短句优先，长句只用来讲故事。
- 反问句用于逼读者站队。
- 感叹号用于情绪释放，不用于解释。
- 口语词用于降低距离感，但要控制粗粝程度，避免变成廉价宣泄。

### Anti-Pollution Notes

商业软文、抽奖、穿搭、课程和福利类段落在语气上会显著污染模型：它们强化“推荐/购买/扫码”的动作，不应进入写作风格核心。生成文章时只学习传播结构，不学习导购语料。
"""


def make_style_guide_md() -> str:
    return """# Mimeng Style Guide

## Use This For

- 公众号长文、观点文、情绪型选题、女性/职场/亲密关系议题。
- 需要强开头、强立场、强传播性的中文新媒体文章。

## Do Not Use This For

- 严肃新闻事实还原、医疗法律金融建议、学术分析。
- 需要中立、克制、多方平衡的公共议题。
- 复刻咪蒙原句或制造仇恨、骚扰、羞辱具体个人。

## Writing Recipe

1. 先找读者的隐秘情绪：委屈、不甘、羞耻、焦虑、愤怒、想赢。
2. 把选题改写成一句立场：不是“讨论某现象”，而是“我要替读者说出一句话”。
3. 用故事或问题开头，3 段内出现冲突。
4. 每 4-6 段放一个可截图句：短、狠、有判断。
5. 用反问和排比推情绪，但每次推高后补一个具体生活细节。
6. 结尾给读者一个转发理由：表态、释怀、反击、清醒或自我确认。

## Title Patterns

- `你以为 X，其实 Y`
- `为什么 X 的人，最后都 Y`
- `我不是 X，我只是 Y`
- `凭什么 X 要为 Y 买单？`
- `真正的 X，不是 Y，而是 Z`
- `做到这 N 点，X 才会 Y`
- `那个 X 的人，后来 Y 了`

## Opening Patterns

### Question Hook

用一个读者无法完全置身事外的问题开场，然后马上给一个场景。

### Anecdote Hook

用朋友、同事、读者、亲密关系里的小故事开场。故事不求完整，只负责制造冲突。

### Blunt Judgment

第一屏直接给判断，但第二屏必须补证据，否则会显得空骂。

### Dialogue Hook

用两三句对话暴露关系矛盾。对话要短，不能像剧本。

## Body Rhythm

- 一篇只打一个主观点。
- 每个例子只承担一个作用：共鸣、加压、反转、证明或收尾。
- 段落要短。手机阅读中，一段超过 180 字就需要拆。
- 连续抽象判断不能超过 3 段，必须回到具体场景。

## Gold Sentence Templates

- `你不是 X，你只是 Y。`
- `真正让人崩溃的，不是 X，而是 Y。`
- `成年人最大的体面，是 X。`
- `你以为这是 X，其实这是 Y。`
- `不是所有 X 都值得 Y。`
- `一个人最清醒的时候，是他终于承认 X。`

## Safety Boundaries

- 不捏造事实，不为了爽感牺牲证据。
- 不把复杂公共事件写成单方面审判。
- 不鼓励网暴、性别攻击、地域攻击或对具体个人的羞辱。
- 不照搬原文句子；只使用结构、节奏和传播机制。
"""


def make_skill_md(summary: dict) -> str:
    return f"""---
name: mimeng
description: Use when writing or revising Chinese WeChat-style viral opinion essays, especially high-arousal topics about relationships, work, family, women, social emotions, public controversies, and screenshot-friendly punchline writing inspired by the Mimeng corpus.
---

# Mimeng

## What This Skill Does

Use this skill to write Chinese new-media opinion essays with strong reader empathy, clear conflict, short spoken rhythm, emotional escalation, and shareable punchlines.

This skill is based on a full local pass over the PDF corpus in `咪蒙/` on 2026-05-04:

- PDFs read: {summary["pdf_count"]}
- Articles extracted: {summary["article_count"]}
- Clean body characters analyzed: {summary["total_clean_chars"]:,}
- OCR-assisted articles: {summary["ocr_article_count"]}
- Suspected ad paragraphs isolated: {summary["total_ad_paragraphs"]:,}

Do not imitate exact original wording. Extract the mechanism, not the literal text.

## Before Writing

1. Identify the reader's emotional inventory: grievance, anger, shame, anxiety, vanity, fear, loneliness, or desire to win.
2. Convert the topic into one sentence of stance.
3. Decide the enemy of the article: a behavior, a false belief, a social pressure, or a relationship pattern. Avoid targeting protected groups or private individuals.
4. Choose one structure from `references/style-guide.md`.

## Core Pattern

```
high-conflict title
-> question/dialogue/anecdote hook
-> one sharp stance
-> 3-5 concrete scenes
-> emotional escalation with short sentences and rhetorical questions
-> cognitive reversal
-> screenshot-friendly closing sentence
```

## Voice Rules

- Use short paragraphs and spoken Chinese.
- Prefer concrete life scenes before abstract judgment.
- Use rhetorical questions to force stance, but back them with examples.
- Use punchlines as compression of emotion, not decoration.
- Keep one main point. Do not turn one essay into a survey.

## Required Safety Upgrade

The corpus contains high-arousal and sometimes polarizing writing. Preserve the useful craft while upgrading the ethics:

- Do not fabricate cases or data.
- Do not use humiliation as proof.
- Do not flatten complex public events into one-sided certainty.
- Do not write hate, harassment, or identity attacks.
- When facts are uncertain, state uncertainty instead of escalating certainty.

## References

- Read `references/style-guide.md` for runnable formulas, title patterns, and body rhythm.
- Read `references/analysis.md` for corpus statistics, ad-filtering rules, and extracted writing DNA.
- Run `scripts/analyze_corpus.py` to regenerate the analysis after adding articles.
"""


def build_summary(records: list[ArticleRecord], pdf_count: int, ad_rows: list[dict], clean_text_for_ngrams: str) -> dict:
    topic_counter = collections.Counter(topic for record in records for topic in record.topics.split("|") if topic)
    year_counter = collections.Counter(record.date[:4] for record in records if record.date)
    opening_counter = collections.Counter(record.opening_type for record in records)
    ending_counter = collections.Counter(record.ending_type for record in records)
    return {
        "pdf_count": pdf_count,
        "article_count": len(records),
        "total_clean_chars": sum(record.clean_chars for record in records),
        "ocr_article_count": sum(record.ocr_used for record in records),
        "total_ocr_chars": sum(record.ocr_chars for record in records),
        "total_ocr_images": sum(record.ocr_image_count for record in records),
        "total_ad_chars": sum(record.ad_chars for record in records),
        "total_ad_paragraphs": len(ad_rows),
        "year_distribution": dict(sorted(year_counter.items())),
        "topic_distribution": dict(topic_counter.most_common()),
        "title_patterns": title_pattern_counts(records),
        "opening_types": dict(opening_counter.most_common()),
        "ending_types": dict(ending_counter.most_common()),
        "clean_chars": quantiles([record.clean_chars for record in records]),
        "paragraph_count": quantiles([record.paragraph_count for record in records]),
        "avg_sentence_len": quantiles([record.avg_sentence_len for record in records if record.avg_sentence_len > 0]),
        "avg_paragraph_len": quantiles([record.avg_paragraph_len for record in records if record.avg_paragraph_len > 0]),
        "question_count": quantiles([record.question_count for record in records]),
        "exclamation_count": quantiles([record.exclamation_count for record in records]),
        "top_bigrams": char_ngrams(clean_text_for_ngrams, 2).most_common(80),
        "top_trigrams": char_ngrams(clean_text_for_ngrams, 3).most_common(80),
    }


def analyze(root: Path, out: Path, ocr_bin: str | None, ocr_threshold: int) -> None:
    pdfs = sorted(root.glob("*.pdf"))
    records: list[ArticleRecord] = []
    ad_rows: list[dict] = []
    clean_fragments_for_ngrams: list[str] = []
    out.mkdir(parents=True, exist_ok=True)
    for index, path in enumerate(pdfs, 1):
        date, title = parse_name(path)
        try:
            raw_text, page_count, reader = extract_pdf(path)
        except Exception as exc:
            print(f"WARN failed to read {path.name}: {exc}")
            continue
        ocr_text = ""
        ocr_image_count = 0
        preclean_paras, _ = clean_paragraphs(raw_text, title, date)
        preclean_len = len("\n\n".join(preclean_paras))
        if ocr_bin and preclean_len < ocr_threshold:
            with tempfile.TemporaryDirectory(prefix="mimeng_ocr_", dir="/private/tmp") as tmp:
                try:
                    ocr_text, ocr_image_count = ocr_low_text_pdf(reader, ocr_bin, Path(tmp))
                    if ocr_text:
                        raw_text = raw_text + "\n\n" + ocr_text
                except Exception as exc:
                    print(f"WARN OCR failed {path.name}: {exc}")
        clean_paras, ad_like = clean_paragraphs(raw_text, title, date)
        clean_text = "\n\n".join(clean_paras)
        sentence_count, avg_sentence_len = sentence_metrics(clean_text)
        para_lengths = [len(p) for p in clean_paras]
        topics = classify_topics(title, clean_text)
        record = ArticleRecord(
            file_name=path.name,
            path=str(path),
            date=date,
            title=title,
            pages=page_count,
            raw_chars=len(raw_text),
            ocr_used=1 if ocr_text else 0,
            ocr_chars=len(ocr_text),
            ocr_image_count=ocr_image_count,
            clean_chars=len(clean_text),
            ad_chars=sum(len(row[2]) for row in ad_like),
            paragraph_count=len(clean_paras),
            ad_paragraph_count=len(ad_like),
            sentence_count=sentence_count,
            avg_sentence_len=avg_sentence_len,
            avg_paragraph_len=round(statistics.mean(para_lengths), 2) if para_lengths else 0.0,
            title_len=len(title),
            title_question=1 if "？" in title or "?" in title else 0,
            title_exclamation=1 if "！" in title or "!" in title else 0,
            title_number=1 if re.search(r"\d+", title) else 0,
            title_pronoun=1 if any(word in title for word in ["我", "你", "我们", "她", "他"]) else 0,
            exclamation_count=clean_text.count("！") + clean_text.count("!"),
            question_count=clean_text.count("？") + clean_text.count("?"),
            topics="|".join(topics),
            opening_type=classify_opening(clean_paras, title),
            ending_type=classify_ending(clean_paras),
        )
        records.append(record)
        if clean_text:
            clean_fragments_for_ngrams.append(clean_text)
        for paragraph_index, score, paragraph in ad_like:
            ad_rows.append(
                {
                    "file_name": path.name,
                    "date": date,
                    "title": title,
                    "paragraph_index": paragraph_index,
                    "score": score,
                    "chars": len(paragraph),
                    "preview": paragraph[:180],
                }
            )
        if index % 100 == 0:
            print(f"processed {index}/{len(pdfs)}")

    records = [record for record in records if record.clean_chars > 0]
    summary = build_summary(records, len(pdfs), ad_rows, "\n".join(clean_fragments_for_ngrams))
    references = out / "references"
    scripts = out / "scripts"
    references.mkdir(exist_ok=True)
    scripts.mkdir(exist_ok=True)

    write_csv(references / "article-metrics.csv", list(asdict(records[0]).keys()), [asdict(r) for r in records])
    if ad_rows:
        write_csv(references / "ad-filter-audit.csv", list(ad_rows[0].keys()), ad_rows)
    (references / "summary.json").write_text(json.dumps(summary, ensure_ascii=False, indent=2), encoding="utf-8")
    (references / "analysis.md").write_text(make_analysis_md(summary), encoding="utf-8")
    (references / "style-guide.md").write_text(make_style_guide_md(), encoding="utf-8")
    (out / "SKILL.md").write_text(make_skill_md(summary), encoding="utf-8")
    source = Path(__file__).read_text(encoding="utf-8")
    (scripts / "analyze_corpus.py").write_text(source, encoding="utf-8")
    print(json.dumps({k: summary[k] for k in ["pdf_count", "article_count", "total_clean_chars", "total_ad_paragraphs", "year_distribution", "topic_distribution"]}, ensure_ascii=False, indent=2))


def main() -> None:
    parser = argparse.ArgumentParser()
    parser.add_argument("--root", required=True, help="Directory containing Mimeng PDF files")
    parser.add_argument("--out", required=True, help="Output skill directory")
    parser.add_argument("--ocr-bin", default=None, help="Optional OCR executable for low-text image PDFs")
    parser.add_argument("--ocr-threshold", type=int, default=1200, help="Run OCR when pre-clean text is shorter than this")
    args = parser.parse_args()
    analyze(Path(args.root), Path(args.out), args.ocr_bin, args.ocr_threshold)


if __name__ == "__main__":
    main()
