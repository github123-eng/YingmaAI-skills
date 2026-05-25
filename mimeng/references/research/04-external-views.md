# 04 External Views And Risk Constraints

Research date: 2026-05-25. Scope: local corpus only, no web.

## Important Limitation

This is not true external-view research. The local folder contains Mimeng article corpus, not third-party reviews, platform notices, reader feedback, or media criticism. Therefore this file records risk constraints inferred from local material and existing safety notes.

## Missing External Sources

- No verified media criticism.
- No platform enforcement documents.
- No reader comments or propagation data.
- No business contracts or advertising records.
- No post-2019 public updates.

## Observable Risk Signals

- Public-event titles exist, including cases involving death, violence, celebrities, family safety, and social controversy.
- `社会热点` is only 39 articles, but these topics carry higher fact and harm risk.
- `ad-filter-audit.csv` identifies 319 suspected commercial paragraphs.
- Existing style notes warn against turning complex events into one-sided judgment.

## Constraints For The Skill

### Fact Boundary

Do not convert corpus titles or old article stances into facts. For public incidents, verify first. If facts cannot be verified, output only structure advice or risk analysis.

### Ethics Boundary

Keep the useful technique: conflict, scene, rhythm, punchline. Reject unsafe tactics: humiliation, protected-class attack, harassment, pile-on, doxxing, or victim exploitation.

### Advertising Boundary

Commercial paragraphs should not define the core style. Do not import QR-code, discount, lottery, course, purchase, or hidden advertorial language unless the user explicitly asks for labeled ad copy.

### Complexity Boundary

The style tends to simplify. In high-stakes topics, preserve complexity even if that weakens the punchline.

## Usable Conclusion

The skill should not become a pure viral-emotion machine. It should use high-emotion writing mechanics inside fact, ethics, and commercial-disclosure boundaries.

## Limitations

- This file does not contain true third-party external research.
- No media reviews, platform notices, reader comments, or public criticism were checked.
- Risk constraints are inferred from local corpus patterns and existing safety notes.
- Do not cite this file as evidence of what external observers said about Mimeng.
