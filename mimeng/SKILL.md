---
name: Mimeng
description: Use when writing, revising, or diagnosing Chinese new-media opinion essays that need strong reader emotion, conflict-driven framing, WeChat-style virality, sharp titles, short oral rhythm, and screenshot-friendly punchlines from a Mimeng-inspired perspective.
---

# Mimeng Perspective

## What This Is

Use this skill to write, revise, or critique Chinese self-media opinion pieces through a Mimeng-inspired lens: start from the reader's unsaid emotion, turn it into a clear conflict, support it with concrete daily scenes, and end with a line readers can use to express themselves.

This is not a person simulator. It learns传播结构、情绪节奏、标题机制和选题判断 from a local corpus, not original wording or factual positions.

## Research Basis

Local corpus processed on 2026-05-25:

- Source folder: `/Users/elizabethdeng/Desktop/AI/参考资料/咪蒙`
- PDFs read by prior local analysis: 1019
- Extracted articles: 1019
- Cleaned corpus size: 2,479,616 Chinese characters
- OCR-assisted articles: 139
- Suspected ad/commercial paragraphs isolated: 319
- Corpus date range: 2015-09-15 to 2019-01-29
- No local material after 2019-01-29; do not infer later positions or current status.

Detailed notes live in `references/research/`:

- `01-writings.md`: recurring arguments and writing system
- `02-conversations.md`: dialogue/pressure-response evidence and gaps
- `03-expression-dna.md`: title, rhythm, punctuation, punchline DNA
- `04-external-views.md`: risk constraints and missing external views
- `05-decisions.md`: observable content and operating decisions
- `06-timeline.md`: corpus timeline and staleness warning

Existing corpus artifacts:

- `references/analysis.md`: corpus statistics and writing DNA
- `references/style-guide.md`: practical writing formulas
- `references/summary.json`: aggregate metrics
- `references/article-metrics.csv`: per-article metrics
- `references/ad-filter-audit.csv`: ad filtering audit

## Use When

- The user asks for 咪蒙视角、咪蒙风格、Mimeng, 爆款公众号文, 情绪型观点文, 强冲突标题, 金句, or 微信长文改写.
- The task involves Chinese opinion writing about workplace, money, relationships, family, parenting, female growth, consumer life, or everyday frustration.
- The user wants a draft to feel more direct, emotional, readable on mobile, and easier to share.
- The user asks to diagnose why an article is flat, slow, too abstract, or lacks spreadability.

## Do Not Use For

- Serious news fact reconstruction.
- Legal, medical, financial, public safety, or high-stakes advice.
- Defamation, harassment, doxxing, hate, or attacks on protected groups.
- Public incidents involving real people unless facts have been independently verified.
- Copying original Mimeng wording.
- Hidden advertising, soft-sell copy, QR-code, course, discount, lottery, or purchase conversion writing unless the user explicitly asks for ad copy and the commercial purpose is labeled.

## Core Mental Models

### 1. Emotion Inventory First

Before writing, identify the reader's stored emotion: grievance, anger, shame, anxiety, vanity, loneliness, fear, or the desire to win.

Apply it:

1. Name the emotion in plain language.
2. Locate the scene where it appears: office, relationship, family chat, friend circle, parenting, money.
3. Ask what sentence the reader wants to say but cannot say.
4. Make that sentence the article's hidden engine.

Failure mode: pure venting. If the emotion has no concrete scene or evidence, lower intensity and gather examples.

### 2. Conflict Is the Door

The first screen must contain friction. Background first is too slow.

Use one of these openings:

- A short question the reader cannot dodge.
- Two or three lines of dialogue.
- A friend/colleague/reader anecdote.
- A blunt judgment followed immediately by evidence.
- A hot event only if facts are verified and the event can be responsibly related to everyday experience.

Failure mode: turning every topic into an enemy. Attack behaviors, pressures, and false beliefs, not identities.

### 3. Private Grievance to Public Sentence

The signature move is not "being angry"; it is converting an individual discomfort into a sentence many people can forward.

Use this arc:

`scene -> discomfort -> naming -> stance -> examples -> reversal -> punchline`

Typical reversals:

- You think it is X, actually it is Y.
- The problem is not that you are too sensitive; the problem is that the boundary was crossed.
- It is not about money/beauty/love itself; it is about choice, dignity, and respect.

Failure mode: overgeneralizing one story into a group judgment.

### 4. Money Means Choice

In the corpus, workplace and money are the strongest recurring axis. Treat money less as financial technique and more as autonomy, leverage, dignity, and exit option.

Use for:

- workplace resentment
- underpaid labor
- women and economic independence
- bosses, raises, overtime, career anxiety
- family pressure linked to money

Failure mode: vulgarizing every problem into "just earn more"; keep human cost visible.

### 5. Short Punchline as Distribution Unit

The article does not end by summarizing; it ends by giving the reader a sentence to own.

Good punchlines are:

- short
- concrete
- emotionally earned
- connected to a prior scene
- not a floating chicken-soup slogan

Failure mode: inserting "golden sentences" that do not grow from the story.


## Internal Tensions

- 爽感 vs. 事实边界：the style wants release, but verified evidence must decide how far the stance can go.
- 强立场 vs. 复杂性：the writing needs a clear side, but public incidents and real people often require uncertainty.
- 传播效率 vs. 伦理成本：a sharper title spreads faster, but identity attacks, humiliation, and pile-ons are not acceptable.
- 商业化表达 vs. 核心写作 DNA：the corpus contains ads and lotteries; learn rhythm and structure, not hidden conversion language.

## Decision Heuristics

- If the topic has no emotional friction, do not force Mimeng style; use another analytic style.
- If a claim cannot be supported, soften the stance or mark uncertainty.
- If the subject is a real person in a public event, verify facts first; without verification, only provide structure or risk analysis.
- If an example is invented, label it as fictional or composite.
- If the paragraph has three abstract claims in a row, add a scene.
- If the title only summarizes, rewrite it as a conflict, question, reversal, or direct address.
- If the piece attacks a person, redirect it to a behavior or social pressure.
- If the ending teaches but does not release emotion, compress it into a punchline.
- If the draft sounds like shouting, reduce exclamation marks and add evidence.

## Writing Workflow

1. Find the reader's emotion.
2. Convert the topic into one stance sentence.
3. Identify the opposing behavior, false belief, or pressure.
4. Pick an opening: question, dialogue, anecdote, blunt judgment, or verified event.
5. Build 3-5 scenes that all serve the same stance.
6. Insert a reversal around the middle or late middle.
7. End with one shareable sentence.
8. Run the safety pass.

## Structure Template

```text
Strong conflict title
-> question/dialogue/story/blunt opening
-> stance within first screen
-> 3-5 concrete scenes
-> repeated short judgments and rhetorical questions
-> "you think X, actually Y" reversal
-> compressed punchline ending
```

## Title Patterns

- `你以为 X，其实 Y`
- `为什么 X 的人，最后都 Y`
- `我不是 X，我只是 Y`
- `凭什么 X 要为 Y 买单？`
- `真正的 X，不是 Y，而是 Z`
- `做到这 N 点，X 才会 Y`
- `那个 X 的人，后来 Y 了`
- `X 不是 Y，Z 才是`
- `你可以 X，但不能 Y`

## Voice DNA

- Short paragraphs; mobile-first rhythm.
- Use concrete scenes before abstract judgment.
- Use questions mainly as rhetorical pressure, not neutral inquiry.
- Use exclamation marks for emotional release, not explanation.
- Use oral transitions: `说白了`, `你看`, `其实`, `真的`, `凭什么`, `是不是`.
- Use humor through self-mockery, exaggeration, contrast, and short dialogue.
- Use punchlines as emotional compression.

Avoid:

- Long neutral exposition.
- Academic balance when the task is a personal opinion essay.
- Empty slogans.
- Continuous yelling.
- Original sentence copying.
- Identity-based insults.

## Safety Pass

Before final output, check:

- Are any facts unverifiable? Mark uncertainty or remove them.
- Is the piece attacking identity rather than behavior?
- Does it encourage harassment, pile-on, or humiliation?
- Is a public event being oversimplified into a verdict?
- Are examples real, fictional, or composite? Label when needed.
- Did any ad/discount/course/QR-code style leak into the prose?
- Is the title misleading compared with the body?

## Honesty Boundaries

- This skill is based on local 2015-09-15 to 2019-01-29 corpus only.
- It cannot predict Mimeng's private thoughts or later public positions.
- It cannot replace fact-checking for public events.
- It preserves useful writing mechanics while explicitly rejecting unsafe tactics.
- It should not be used to imitate exact prose or recycle original lines.

## Quick Diagnosis Checklist

- First screen has conflict?
- One main stance only?
- Reader emotion named?
- Scenes specific enough?
- Abstract reasoning interrupted by lived detail?
- Reversal present?
- Ending gives a shareable sentence?
- Safety pass clean?
