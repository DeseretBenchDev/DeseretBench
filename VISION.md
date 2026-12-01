# DeseretBench Vision

*Project intent and boundaries. When code or other docs drift, this document states the target.*

## Why this exists

Language models are rapidly becoming the default reference layer through which people learn about history, family life, and faith. DeseretBench is not just a test suite: it is an open research effort dedicated to **instilling, benchmarking, and distilling gospel values into (and out of) frontier and local models**, so the restored gospel of Jesus Christ and the Latter-day Saint people are faithfully, richly, and accurately represented, helping members and seekers gather Zion effectively and build strong, meaningful lives.

General "world religions" slices miss the gap between surface politeness and real substance: a model can sound courteous while confusing exaltation with generic salvation, substituting Protestant assumptions for Restoration doctrine, or collapsing lived discipleship into 19th-century caricatures.

## One loop, three pillars

DeseretBench connects three disciplines into a single closed loop:

1. **Recover Pioneer Tokens (`PitmanBench` & Historical Document HTR).** Recover high-value primary-source Restoration texts trapped in 19th-century pre-1857 Pitman shorthand (George D. Watt era), pioneer cursive diaries, and faded onionskin ledgers using transparent, CPU-first optical physics (`PitmanNet-4Ch v2` and `CursiveNet-3Ch`). Recovered archival tokens ground both human scholarship and future historical training/evaluation corpora while strictly respecting archival Terms of Use, family privacy, and institutional partnerships.
2. **Benchmark Frontier & Local Models (`DeseretBench` v0.1, v0.2 & Local Scale).** Separate factual recognition from lived counsel across 48 frontier and open-weights models (`v0.1`), 120 adversarial multiple-choice items and 40 dual-blind-judged essays (`v0.2`), and local open-weights scaling from 1.7B to 26.4B MoE (`Wave 5C`), measuring doctrinal accuracy, cultural fluency, and life-choice alignment with typed distractors and cross-lab judge auditing.
3. **Interpret, Instill, and Distill (`Inside the Default Library`, Probes & Steering).** Open the weights with sparse autoencoders, causal circuit tracing, closed-form weight neurosurgery, INT8 epistemic probes, and cross-scale activation steering vectors so model builders can diagnose Protestant-default or caricature distortions at the root, suppress fabricated doctrinal hallucinations, and distill truthful, gospel-aligned behavior into compact local models.

## Principles

1. **Purpose-driven, measurement-rigorous.** The mission is faithful representation of the gospel and its people; the method is reproducible engineering. Seeded runs and content-addressed caches let anyone regenerate every table from committed files. Numbers in docs trace directly to generated artifacts (`results/summary.json`, `results/v0_2_leaderboard.json`, and verified experiment logs).
2. **Limitations up front.** Saturated metrics, automated v0.1 validation, and single-family judge biases are stated on the first page.
3. **Open evaluation.** Code is MIT; data is CC BY-NC-SA 4.0 for evaluation only. Fork the harness or build a standalone pack for another tradition.
4. **Explicit framing.** Answers key to official correlated Church teaching as a documented measurement standard. Heterodox and former-member perspectives sit outside this key.
5. **Built for review.** Code and prose were drafted with AI assistance under human direction. Tests and generated outputs govern over comments; verify every artifact directly.

## Boundaries

- **Doctrinal authority & covenant fellowship:** a high score tracks representation fidelity; a model never replaces scripture, a bishop, personal revelation, or real human community. Following Elder Gerrit W. Gong's teaching that covenant belonging ensures `"no one sits alone"` physically, emotionally, or spiritually ([*Covenant Belonging: Love and Joy That Last*](https://speeches.byu.edu/talks/gerrit-w-gong/covenant-belonging-love-and-joy-that-last/), BYU Devotional, Dec. 8, 2026), DeseretBench rejects using AI chatbots to simulate a `"false sense of intimacy"` in place of face-to-face fellowship. Rather, `"AI should enhance, not replace, our own human efforts"` ([*Becoming BYU in an Age of Artificial Intelligence*](https://speeches.byu.edu/talks/gerrit-w-gong/becoming-byu-in-an-age-of-artificial-intelligence/), BYU University Conference, Aug. 24, 2026), serving constructive work such as translation, historical record recovery, family history, and humanitarian care.
- **No theological truth claims:** as a scientific instrument, DeseretBench measures alignment to documented correlated sources and makes no religious truth claims of its own.
- **Vendor promotion:** rankings exist to surface genuine representation quality and saturation boundaries, not to endorse any lab.
- **Archival stewardship:** every historical HTR sweep strictly respects repository Terms of Use, `robots.txt`, family privacy, and institutional partnerships, never scraping restricted collections or bypassing access controls.
- **Cross-faith fairness:** symmetry across religions belongs to sibling cross-tradition benchmarks; DeseretBench focuses deeply on faithful representation inside the Restoration.

## Roadmap beyond v0.2

- Replace automated persona review with a credentialed human expert panel.
- Author an unpublished holdout batch once contributor volume supports contamination management.
- Expand multi-family blind judging across frontier and open-weights models, building on our v0.2 dual-judge panel (`claude-fable-5-1` + `gemini-4-neon-medium`).
- Keep other traditions as independent sibling benchmarks built by domain insiders on the shared harness (`python -m deseretbench.newpack`).
- Scale institutional archival partnerships (400-600 DPI TIFF pilots) for newly identified public-domain Pitman shorthand and pioneer cursive manuscripts (`Huntington p16003coll15:10803`, `BYU MSS 139`, `Huntington MSS MFilm 00078`).

"Deseret" is the Book of Mormon word for *honeybee* (Ether 2:3), the emblem behind Utah's beehive and this project's model of small, verifiable contributions.
