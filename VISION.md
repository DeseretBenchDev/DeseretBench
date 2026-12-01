# DeseretBench Vision

*Project intent and boundaries. When code or other docs drift, this document states the target.*

## Why this exists

Language models are rapidly becoming the default reference layer through which people learn about history, family life, and faith. DeseretBench is not just a test suite: it is the ongoing concern of making sure the restored gospel of Jesus Christ and the Latter-day Saint people are faithfully, richly, and accurately represented in LLMs, so members and seekers can gather Zion effectively and build strong, meaningful lives.

General "world religions" slices miss the gap between surface politeness and real substance: a model can sound courteous while confusing exaltation with generic salvation, substituting Protestant assumptions for Restoration doctrine, or collapsing lived discipleship into 19th-century caricatures. Combining open benchmarks with mechanistic interpretability gives model builders clear, verifiable diagnostics to fix those distortions at the root.

## Principles

1. **Purpose-driven, measurement-rigorous.** The mission is faithful representation of the gospel and its people; the method is reproducible engineering. Seeded runs and content-addressed caches let anyone regenerate every table from committed files. Numbers in docs come from `results/summary.json`.
2. **Limitations up front.** Saturated metrics and automated v0.1 validation are stated on the first page.
3. **Open evaluation.** Code is MIT; data is CC BY-NC-SA 4.0 for evaluation only. Fork the harness or build a standalone pack for another tradition.
4. **Explicit framing.** Answers key to official correlated Church teaching as a documented measurement standard. Heterodox and former-member perspectives sit outside this key.
5. **Built for review.** Code and prose were drafted with AI assistance under human direction. Tests and generated outputs govern over comments; verify every artifact directly.

## Boundaries

- **Doctrinal authority:** a high score tracks representation fidelity; a model never replaces scripture, a bishop, or personal revelation.
- **Vendor promotion:** rankings exist to surface genuine representation quality and saturation boundaries, not to endorse any lab.
- **Cross-faith fairness:** symmetry across religions belongs to sibling cross-tradition benchmarks; DeseretBench focuses deeply on faithful representation inside the Restoration.

## Roadmap beyond v0.1

- Replace the five-persona automated review with a credentialed human expert panel.
- Author an unpublished holdout batch once contributor volume supports contamination management.
- Add multi-family judge scoring and report cross-judge agreement alongside Krippendorff's α.
- Keep other traditions as independent sibling benchmarks built by domain insiders on the shared harness (`python -m deseretbench.newpack`).
- **Second research pillar: PitmanBench & Historical Document HTR.** Extend DeseretBench's open-measurement ethos to 19th-century Restoration archival records: pre-1857 Pitman shorthand (George D. Watt era), pioneer cursive diaries, and multi-column historical ledgers. Build transparent synthetic and open-archive benchmarks (`deseretbench.pitman`, `docs/pitman/`, `pitman/index.html`) while strictly respecting archival Terms of Use, family privacy, and institutional partnerships (never scraping restricted collections).

"Deseret" is the Book of Mormon word for *honeybee* (Ether 2:3), the emblem behind Utah's beehive and this project's model of small, verifiable contributions.
