# Pitman Shorthand and 19th-Century Pioneer Manuscript HTR: ML Architecture Blueprint and Feasibility Prototype

**Scope:** Verified 2025-2026 state-of-the-art HTR and VLM audit, first-principles multi-channel ML architecture for 1840s-1850s Pitman Phonography (George D. Watt era) and 19th-century pioneer cursive, compute and cost plan, open benchmark specification (`PitmanBench` + `PioneerHTR`), local-first transcriber workbench blueprint, and CPU-only feasibility prototype verification.

---

## 1. 2025-2026 SOTA HTR and Multimodal VLM Audit

Every quantitative metric below is traced to a primary paper, model card, or release document verified as of late 2026. Benchmarks from different papers use different splits and scoring conventions and should only be compared directly within the same table.

### 1.1 Dedicated HTR and Document-OCR Architectures

Dedicated handwritten text recognition (HTR) engines and modern printed-document OCR pipelines have diverged sharply. Modern PDF-focused OCR pipelines achieve >80 on born-digital and clean print benchmarks (`olmOCR-Bench`, `OmniDocBench`) while collapsing on degraded scans and historical cursive.

| System | Architecture & Params | Verified Historical / Cursive CER | Printed / Old-Scan Benchmark | Shorthand Suitability & Key Limits |
|---|---|---|---|---|
| **PyLaia** (Teklia fork, v1.1.2 Oct 2024) | 4-block CNN + 3-layer BiLSTM + CTC (~8.3M params); optional 6-gram KenLM ([arXiv:2404.18722](https://arxiv.org/html/2404.18722v1)) | IAM 8.44% / 7.50% (+LM); RIMES 4.55% / 3.82%; NorHand v3 (19th-c) 7.52% / 6.36%; Bullinger 8.9% / 9.9% ([arXiv:2508.07904](https://arxiv.org/html/2508.07904v1)) | Line-level HTR only; 0.01 s/line on a 10 GB consumer GPU | Fast, MIT-licensed, low VRAM, easy to adapt to 3-channel tensors; however, upstream PyLaia is frozen on PyTorch 1.13 (no 2025-2026 release) and resizes lines to 128 px height. |
| **TrOCR** (base 334M / large 558M) | ViT/BEiT encoder + RoBERTa decoder; 384x384 resize, 16x16 patches ([arXiv:2109.10282](https://arxiv.org/html/2109.10282v5)) | IAM 2.89% (large); 19th-c German Kurrent (`dh-unibe/trocr-kurrent`, 293k lines) **2.66% CER**; BullingerDB 2026 **9.1% CER** ([arXiv:2605.30235](https://arxiv.org/abs/2605.30235)); Gwalther 1.60% ensemble ([arXiv:2508.11499](https://arxiv.org/html/2508.11499v1)) | 18th-c print 1.05% CER ([arXiv:2602.14524](https://arxiv.org/html/2602.14524)) | Strong on segmented 19th-c cursive lines, but fixed 384x384 squashing compresses long lines horizontally, and Vesalainen et al. (2026) document cascading alignment errors and steeper degradation on longer/degraded lines. |
| **Kraken 7.x / eScriptorium v1.0** (Kiessling, 2025-2026) | VGSL CNN+BiLSTM CTC; Kraken 7.1 (Aug 2026) adds PP-OCRv6-based models; Kraken 7.2 (Nov 2026) retrains BLLA on 11,200 pages; **Party** (Swin-base + ~100M byte Llama); **Orli** ([arXiv:2606.04166](https://arxiv.org/abs/2606.04166)) | Kraken 7.1 micro-avg over 108,010 mixed historical lines: tiny 8.71%, small 5.43%, medium **3.91% CER**. Party pretrained Latin char acc 88.02% (requires fine-tuning) | Orli sets new cBAD baseline detection SOTA across 196,691 pages | Actively maintained (Apache 2.0, Torch 2.4-2.7, safetensors). **Best open-source baseline/polygon segmentation stack** (BLLA / Orli + eScriptorium v1.0 UI) for Pioneer HTR and Pitman line extraction. |
| **Teklia DAN / Meta-DAN** (Coquenet et al., TPAMI 2023; PR 2025) | FCN encoder (1.7M) + 8-layer Transformer decoder (7.6M total); full-page segmentation-free ([arXiv:2203.12273](https://ar5iv.labs.arxiv.org/html/2203.12273); [arXiv:2504.03349](https://arxiv.org/html/2504.03349v2)) | READ-2016 single-page **3.43% CER**, double-page 3.70%; Meta-DAN 10-dataset page avg **4.51% CER** (1.37 s/page on A100 vs 9.54 s for DAN) | Page-level HTR; 3,000-5,000 token decode cap | Downscales full pages to **150 DPI** to fit GPU memory (32 GB V100 at batch size 1). At 150 DPI, Pitman hairline vs. shaded strokes and vowel dots lose resolving power; decoding loops can inflate CER. |
| **Loghi** (KNAW Humanities Cluster, ICDAR 2024) | Laypa (Detectron2 ResNet-FPN) + Loghi-HTR (TensorFlow/Keras VGSL CNN+BiLSTM+CTC) ([github.com/knaw-huc/loghi](https://github.com/knaw-huc/loghi)) | No public IAM/Bentham/READ CER; deployed on ~5M 17th-18th c. Dutch VOC scans (KNAW reports "up to 96% correct" without standard CER split) | Archival mass-digitization pipeline (Linux only, Python <=3.11) | Solid for institutional Dutch archival pipelines, but TensorFlow-bound, no transformer recognizer, and no published standard CER benchmarks. |
| **HTR-VT / DRetHTR** (2024-2026 academic line SOTA) | HTR-VT: 53.5M ViT+CTC ([arXiv:2409.08573](https://arxiv.org/html/2409.08573v1)); DRetHTR-base: 107M ([arXiv:2602.17387](https://arxiv.org/html/2602.17387)) | HTR-VT: IAM 4.7%, READ-2016 3.9%. DRetHTR-base: IAM **2.26%**, Bentham **3.46%**, READ-2016 4.21% | Line-level HTR reference models | Demonstrates that compact 50M-110M specialized HTR backbones outperform 7B-72B general VLMs on segmented historical cursive lines. |
| **Donut / Nougat / GOT-OCR2.0** | Donut (Swin+BART); Nougat (Swin 896x672 @ 96 DPI, 350M); GOT-OCR2.0 (VitDet 1024x1024 -> 256 tokens + Qwen-0.5B, 580M) | Donut/Nougat: zero historical cursive evaluation (Nougat suffers instant repetition collapse on out-of-domain scripts). GOT-OCR2.0: **0.616 EN / 0.402 ZH** edit distance on modern Ocean-OCR-Handwritten (worst of 9 systems in [arXiv:2510.14528](https://arxiv.org/html/2510.14528v4)) | Printed PDFs / arXiv math | Unsuitable for 19th-century cursive or Pitman shorthand; 96 DPI / 256-token bottlenecks erase fine ink topology. |
| **olmOCR 2 / Chandra 2 / Marker (Surya 2) / MinerU 2.5 / DeepSeek-OCR / PaddleOCR-VL** | 0.65B-9B document VLMs trained heavily on modern PDFs, tables, and math (2025-2026) | **olmOCR-2**: **95.3% CER** on METATR historical handwriting ([arXiv:2605.26712](https://arxiv.org/html/2605.26712)); pre-v2 olmOCR 41.5 on CHURRO-DS. **MinerU 2.5**: 0.238 EN ED on modern handwriting. **PaddleOCR-VL**: 0.118 EN / 0.034 ZH ED on modern handwriting. **Chandra 2 / Surya 2 / DeepSeek-OCR 2**: zero published historical cursive CER | olmOCR-Bench overall 75.2-85.8, but **"Old scans" collapses to 33.3-51.1** across every system | **Do not use off-the-shelf PDF OCR tools for pioneer cursive or shorthand.** Every pipeline drops 30-50 points on aged scans and lacks any shorthand training signal. |

### 1.2 Frontier and Open-Weight VLMs on Historical Handwriting (2025-2026)

Between late 2024 and late 2026, frontier VLMs made dramatic gains on **clean 18th-19th century English longhand**, while remaining weak on unfamiliar paleographic scripts (early modern German Kurrent, medieval Latin, unvocalized diacritic scripts) and completely unusable zero-shot on stenography.

#### Frontier Closed VLMs (18th-19th c. English Cursive vs. Difficult Historical Scripts)
- **Humphries et al. (50 pages, ~10,000 words, 1761-1827 English cursive, 33 hands, zero-shot; *Transcription Pearl*):**
  - Late 2024 ([arXiv:2411.03340](https://arxiv.org/html/2411.03340), *Historical Methods* 2025): **5.7-7% zero-shot CER** across leading frontier/HTR systems (Claude 3.5 Sonnet **7.3% strict CER** / 15.9% WER, Gemini 1.5 Pro **8.5%**, GPT-4o **11.0%**, Transkribus Text Titan **8.0%**, PyLaia **10.3%**). LLM-assisted correction of Titan output dropped error to **1.8% modified CER / 3.5% WER** (3.0% strict CER).
  - Nov 2025 - May 2026 follow-up on the same corpus (Humphries, *Generative History*): **Gemini 3 Pro Preview reached 1.67% strict CER (0.69% modified CER)**; Claude Opus 4.5 reached **4.28% strict CER**; multi-model disagreement review (Gemini 3 Pro + Opus 4.7 / Gemini 3.5 Flash) pushed strict CER to **1.25%** and modified CER to **0.23%**. Notably, higher "thinking" budgets *degraded* Gemini 3 accuracy, and ~61% of residual errors were silent spelling/punctuation modernizations.
- **Crosilla, Klic, Colavizza (2025, [arXiv:2503.15195](https://www.emerald.com/jd/article/81/7/334/1275080/Benchmarking-large-language-models-for-handwritten)):** Sharp modern-vs-historical cliff: on modern **IAM** handwriting, frontier LLMs reached **1.71% CER**, and on **Bentham (18th-19th c. English)** zero-shot page CER was Transkribus Titan **7.07%**, Qwen2-VL-7B **8.01%**, GPT-4o-mini **9.48%**, Claude 3.5 Sonnet **10.97%**, GPT-4o **16.62%**, InternVL2-8B **76.81%**. On **READ-2016 (German Kurrent, 1470-1805)**, however, zero-shot LLM CER collapsed to **71.17%-81.6% CER** vs. Transkribus **40.6%**.
- **Human Disagreement Ceiling (Ancestry/FamilySearch, SSHA 2025):** Even trained human census indexers disagree at a **29.9% human census disagreement rate** across Ancestry and FamilySearch historical census transcriptions (SSHA 2025), underscoring why calibrated uncertainty triage outperforms blind single-pass transcription.
- **Gutteridge et al. (Aug 2026, [arXiv:2502.20295](https://arxiv.org/html/2502.20295)):** Multi-page OCR-plus-one-page context: Gemini 2.5 Pro achieved **0.63% CER on IAM**, **5.83% on Malvern-Hills (archaic English smartphone captures)** vs. TrOCR 31.4%, and **8.48% on Bentham**; Gemma 3 27B scored **1.36% IAM** and **13.52% Malvern-Hills**.
- **Boillet, Tarride, Kermorvant (METATR, May 2026, [arXiv:2605.26712](https://arxiv.org/html/2605.26712), 453 images, 63% historical handwritten):** Handwritten CER: Gemini 3 Pro **28.5%**, Claude Opus 4.5 **31.2%**, Mistral OCR 43.6%, Qwen3-VL-8B 54.9%, CHURRO 58.1%, GPT-5.1 59.5%, olmOCR-2 **95.3%**.
- **Zhang et al. (May 2026, [arXiv:2605.00977](https://arxiv.org/html/2605.00977), medieval English legal Latin):** Fine-tuned CNN+LSTM+KenLM reached **6.0% CER** (3.8% with Gemini post-correction), while zero-shot Gemini 2.5 Pro failed completely, Gemini 3 Pro hallucinated line counts on 9/20 pages, and Claude Sonnet 4.5 / GPT-5.1 triggered refusals.

#### Open-Weight VLMs: Zero-Shot vs. Fine-Tuned
- **CHURRO (Semnani et al., EMNLP 2025, [arXiv:2509.19768](https://arxiv.org/html/2509.19768v1), 99,491 pages, 46 language clusters):** Full SFT of **Qwen2.5-VL-3B** achieved **70.1** normalized Levenshtein similarity on historical handwriting, beating **Gemini 2.5 Pro (63.6)**, Qwen2.5-VL-72B (54.5), Claude Sonnet 3.7 (46.6), Base Qwen2.5-VL-3B (42.9), Gemma 3 27B (34.1), GPT-4o (34.2), and InternVL 3.5 30B (26.4) at **15.5x lower inference cost**, cutting major page hallucinations from **36% to 0%**.
- **Ayllon, Gandia, Calvo-Zaragoza (Sep 2026, [arXiv:2609.37195](https://arxiv.org/html/2609.37195)):** Zero-shot vs. 16-shot in-context learning (CER):
  - **George Washington (18th-c English):** Qwen2.5-VL-7B 9.12% -> **6.91%**; Qwen3-VL-8B 7.62% -> **5.45%**; Gemma 4 E4B 20.90% -> 10.48%.
  - **ICFHR2016 (early modern German Kurrent):** Qwen2.5-VL-7B 76.89% -> 72.20%; Qwen3-VL-8B 80.95% -> 78.78%. In-context examples cannot teach a VLM an unfamiliar script.
- **Escriba-OCR (Stekel, Nov 2026, [arXiv:2611.29874](https://arxiv.org/html/2611.29874), page-level modern handwriting):** Zero-shot CER: Qwen3-VL-235B 5.60%, Qwen2.5-VL-72B 8.51%, Qwen3-VL-8B 9.18%, Llama 4 Maverick 18.47%, Llama 4 Scout 29.55%, Gemma 3 27B 40.48%, Gemma 3 4B 85.23% vs. a fully fine-tuned 1B model at **2.06%**.
- **LoRA / QLoRA Domain Adaptation:** Ketaba-OCR-LoRA (NakbaNLP 2026, Qwen2.5-VL-3B NF4 QLoRA r=32 on line crops) cut Arabic historical memoir CER from **58% to 8.19%** within 8 GB VRAM. Chung & Choi (Jul 2025, [arXiv:2507.06761](https://arxiv.org/html/2507.06761v1), historical Manchu) found Llama-3.2-11B-Vision LoRA transferred from synthetic to real handwriting (**2.19% CER**), whereas Qwen2.5-VL-7B overfit synthetic textures (**25.4% CER**) and fine-tuned GPT-4.1 scored 0% word accuracy.

#### Measured VLM Failure Modes Relevant to Archival Scholarship
1. **Silent Modernization:** Escriba-OCR measured every zero-shot VLM silently rewriting **39% to 78%** of original misspellings even under explicit verbatim prompts; Lee et al. ([arXiv:2607.21617](https://arxiv.org/html/2607.21617)) measured scrambled-word rewrite rates of 24% (GPT-5.4-mini), 31% (Qwen3-VL-4B), 46% (InternVL3.5-4B), and 59% (olmOCR-2-7B).
2. **Prior-Driven Hallucination:** WildHandBench (Aug 2026, [arXiv:2608.22959](https://arxiv.org/html/2608.22959)) proved that **63% to 95%** of VLM handwriting errors have *lower language-model perplexity* than the ground truth (vs. 49% for humans): when ink is ambiguous, VLMs fabricate fluent historical prose.
3. **Diacritic Blindness:** Farazi et al. (Aug 2026, [arXiv:2608.22366](https://arxiv.org/html/2608.22366)) showed requiring Arabic vowel diacritics (tashkeel) adds **+16.3 CER points** on Qwen2.5-VL-7B (70.4% -> 86.7%).
4. **High-Variance Pixel Subspace:** Garrido-Munoz & Calvo-Zaragoza (NeurIPS 2026, [arXiv:2609.35473](https://arxiv.org/abs/2609.35473)) demonstrated that HTR discriminative signal lives in the high-variance pixel subspace, favoring pixel-reconstruction encoders over contrastive CLIP/SigLIP encoders used by most general VLMs.

### 1.3 Prior Art: Automated Pitman & Gregg Shorthand Recognition and LDS Archival Context

#### Academic Shorthand Recognition Literature & Comparative SOTA Benchmarks
A rigorous literature audit reveals a stark **2018-2026 deep-learning void** for Pitman shorthand: **zero** published transformer, large-scale CTC, or VLM papers exist for Pitman shorthand, while Gregg received its first open MIT-licensed transformer+CTC stroke-code models in October 2026 (**Topaz-61M / Topaz-117M**) alongside a T5 Grascii-to-English translator:

| System / Study | Script / Corpus | Architecture / Workflow | Verified or Self-Reported Benchmark | Caveats & Relevance to PitmanBench |
|---|---|---|---|---|
| **Topaz-61M / Topaz-117M** (`amongglue/topaz-gregg-shorthand-117m`, Oct 2026, MIT) + `preetham9070/gregg-t5-grascii-to-english` | Gregg shorthand (printed, single-writer, phone photos; T5 trained on 130k readings) | CNN + 14-layer Transformer + CTC -> **Grascii stroke codes** -> lexicon + LLM decoder (or T5 Grascii-to-English) | **30.4% stroke error**; fine-tuned **23.3% WER** printed, **41.3% WER** one writer, **55.9% WER** phone photo | **Self-reported model-card metrics** (not yet independently audited). Directly validates PitmanBench's **2-stage stroke-alphabet -> constrained-LLM** architecture! |
| **Transkribus `Faulhaber`** (MultiHTR, Univ. of Freiburg) | German Gabelsberger shorthand (single writer) | PyLaia CNN+BiLSTM+CTC | **12.17% val CER** (single writer) | Proves writer-specific stenography HTR reaches ~12% CER on real historical pages. |
| **Transkribus `Gabelsberger_natural`** (MultiHTR, Univ. of Freiburg) | Historical German Gabelsberger (30,691 lines / 429,663 words, 1,281 pp.) | PyLaia CNN+BiLSTM+CTC | **13.38% val CER** (DEK 9.5%, Stolze-Schrey 9.5%) | Largest historical shorthand HTR training corpus worldwide; confirms ~700-1,300 pages suffice for ~10-13% CER. |
| **LION Benchmark** (Heil & Nauwerck, 2023 / *IJDAR* 2024-2025) | Swedish Melin shorthand (Astrid Lindgren, 198 pp. / ~2,900 lines) | Gated-CNN-BGRU + CTC with stenography-element tokens + synthetic pre-training | 29.81% -> **24.49% CER** / **44.82% WER** | Showed **shorthand CER metric distortion**: confusing one shortform (`"alla"` -> `"allalldeles"`) yields **175% CER**, so shorthand CER is not directly comparable to longhand CER. |
| **Crosilla, Klic & Colavizza (2025)** | Modern English (`IAM`) vs. Early Modern German (`READ2016`) | Zero-shot Frontier LLMs / VLMs vs. Transkribus | `IAM` **1.71% CER** vs. `READ2016` **71.17% LLM CER** | Demonstrates catastrophic zero-shot VLM collapse whenever scripts depart from modern printed/cursive distributions. |
| **Humphries et al. (*Historical Methods* 2025, *Transcription Pearl*)** | 1761-1827 English cursive (50 pp., 33 hands) | Zero-shot VLMs + LLM post-correction of HTR | **5.7-7% zero-shot CER** -> **1.8% CER / 3.5% WER** corrected | Establishes Track A (longhand) ceiling via multi-model post-correction. |
| **Ancestry / FamilySearch Human Audit (SSHA 2025)** | Historical US Census records | Independent human transcription comparison | **29.9% human census disagreement** | Shows human baseline noise on difficult archival hands and motivates confidence-routed verification. |
| **Norway 1950 Census HITL Workflow** | 2.3M handwritten occupation codes | Confidence-thresholded neural HTR + expert review | **97% auto-accepted, 3% routed to humans** | Target operational blueprint to compress Pitman expert time from **2-4 hours/page** to minutes of verification. |

> **Myth Debunked: The 2026 Kurt Gödel Gabelsberger Notebooks Story**
> Despite viral 2026 headlines suggesting AI read Kurt Gödel's shorthand notebooks (16 workbooks, 1,009 pages), **Jan von Plato transcribed all 1,009 pages by hand** at roughly **1 page/week** (one of ~6 living readers of Gödel's Gabelsberger). Claude only analyzed von Plato's human transcripts, never the shorthand images. Frontier VLMs still cannot read historical shorthand from images.

- **Online Pitman Shorthand (Pen-Trajectory Lineage, 1980-2012):**
  - *GB2087616A (1980/1982)* and *Leedham & Downton (1986, 1987)* established stroke segmentation by angular-change peaks, using **pen pressure** to distinguish light vs. heavy strokes, plus dynamic programming for shortforms (>90% accuracy). Critically, Leedham & Downton (1987) proved that **>90 frequent shortforms and phraseograms account for up to 50% of running Pitman text**, meaning a production decoder needs an **explicit shortform lexicon ID space** rather than pure character-by-character composition.
  - *Htwe, Higgins, Leedham, Ma (DAS 2004; ICDAR 2005)* built a 5,000-entry phonetic lexicon and **Bayesian network** explicitly modeling omitted vowels and unclear pen-pressure shading (**92.86%-94%** closed-vocabulary transcription accuracy).
  - *Ma, Leedham, Higgins, Htwe (Pattern Recognition 2008)* evaluated 1,127 consonant outlines, 2,039 vowels/diphthongs, and 841 shortforms across 3 writers: consonant outlines **75.33%**, vowels **96.86%**, shortforms **91.86%**.
- **Offline Scanned Pitman Shorthand (1990-2014):**
  - *Kumar, Agarwal, Pujari (MVA 1990)*, *Nagabhushan & Anami (Sadhana 2002)*, *Nagabhushan, Anami, Guru (LEC 2002)*, *Nagabhushan & Murali (Sadhana 2003)*, and *Mishra & Alam (IJCA 2014)* attempted rule-based tangent/grammar or word-classifier recognition on tiny closed vocabularies.
  - **Why offline Pitman stalled:** Classical morphological thinning/skeletonization **erased stroke thickness (light vs. heavy shading)**; baseline position was not encoded at line level; and no annotated page-level historical Pitman dataset existed.
- **Gregg Shorthand and Modern Stenography Deep Learning (2018-2026):**
  - *Zhai et al. (TSD 2018)* released **Gregg-1916** (15,711 printed dictionary word images, not handwritten pages) with a CNN + bidirectional RNN + lexicon retriever. *Padilla et al. (2020)* used Inception-v3 word classification; *Weimer (engrXiv 2025/2026)* reported only 4% accuracy with a minimal Gated CNN.
  - **Topaz-61M / Topaz-117M (`amongglue/topaz-gregg-shorthand-117m`, Oct 2026, MIT) + `preetham9070/gregg-t5-grascii-to-english` (130k readings):** Uses a CNN + 14-layer transformer + CTC backbone to emit **Grascii stroke codes** first, then decodes Grascii to English via lexicon + LLM (or T5). Self-reported model-card numbers reach **30.4% stroke error** and fine-tuned **23.3% WER** on printed Gregg, **41.3% WER** on one writer, and **55.9% WER** on phone photos (caveat: self-reported model card, not an independently audited multi-writer archival benchmark). Topaz's stroke-alphabet -> constrained-LLM architecture independently validates PitmanBench's 2-stage blueprint.
  - **LION Dataset (Heil & Nauwerck, 2023 / *IJDAR* 2024-2025, [arXiv:2308.07799](https://arxiv.org/abs/2308.07799)):** The **only** peer-reviewed modern neural line-level handwritten stenography benchmark (Swedish Melin stenography). Direct text HTR baseline scored **29.81% CER / 55.14% WER**. Encoding training targets as one token per stenographic element + synthetic pre-training dropped CER to **24.49% CER / 44.82% WER**, and error analysis proved single-shortform substitutions severely distort CER (`"alla"` -> `"allalldeles"` = **175% CER**).

#### George D. Watt, LDS Pitman Manuscripts, Succession Urgency, and Open-Source Tooling Reality Check
Primary-source verification corrects several common misconceptions:
1. **George D. Watt (1812/1815-1881)** was the first British Latter-day Saint convert (1837) and chief reporter of the *Journal of Discourses* (1853/1854-1868). No primary source confirms he was Isaac Pitman's personal pupil, though he taught Pitman Phonography in Nauvoo in 1842.
2. **Pre-1857 Vowel Scale (Critical Edition Detail):** Watt left England in late 1842 and returned as a missionary in 1851. Isaac Pitman inverted the vowel scale (`ee`/`ah` swap) in the **10th edition (1857)**, whereas **Benn Pitman** retained the pre-1857 (9th edition, 1852) vowel scale in America. Watt's 1845-1868 shorthand therefore follows the **pre-1857 old vowel scale**, making modern New Era (1922) or Pitman 2000 (1975) rule engines misaligned for historical Utah shorthand.
3. **Why *Journal of Discourses* Is NOT Ground Truth (Dirkmaat & Carruth, *BYU Studies Quarterly* 54:4, 2015):** Nearly every published *JD* sermon underwent heavy reporter editing and excision. For example, Heber C. Kimball's Oct. 6, 1865 discourse shrank from ~6,000 shorthand words to ~2,600 printed words (**~55% cut**); Brigham Young's Oct. 9, 1865 sermon lost **>200 opening words**; and reporters systematically changed active voice to passive voice and altered words such as `"heart"` -> `"mind"`. Consequently, *JD* text must be used for **weak supervision and historical LM priors ONLY**, never as a diplomatic shorthand training label.
4. **LaJean Purcell Carruth, Succession Urgency, and Available Paired Data:** Church History Department specialist **LaJean Purcell Carruth** spent **30 years** mastering Watt's modified Pitman (describing it as effectively its own dialect), takes **2-4 hours per page** (*Herald Journal* / HJ News 2013), and stated in 2023 (age 71): ***"I don't have an heir."*** While CHL's main Watt (`MS 4534`) and John V. Long (`MS 28233`) collections are closed to public research and `CR 100 912` holds Carruth's 50+ parallel-column transcripts, two crucial accessible anchors exist: (a) the **232-page 1845 Carthage trial record** (*State of Illinois v. Williams et al.*, 21-28 May 1845) on the [Joseph Smith Papers](https://josephsmithpapers.org/paper-summary/account-of-trial-21-28-may-1845-shorthand-state-of-illinois-v-williams-et-al/3), transcribed by Carruth and verified by Silvia Ghosh; and (b) **BYU L. Tom Perry Special Collections `MSS 6857`** (*David W. Evans shorthand*, **2 boxes / 1 linear ft., 1842-1876**, explicitly **"Open for public research"**).
5. **BYU / FamilySearch / WWP HTR Gap:** BYU's handwriting lab (Wigington et al., *Start, Follow, Read*, ECCV 2018) and FamilySearch Full-Text Search (2B+ images, 2025-2026) target **longhand cursive** only. On the **Wilford Woodruff Papers** (>114,000 pages digitized across the project pipeline), `FromThePage` volunteer instructions literally tell transcribers to type **`"{shorthand}"`** and skip Pitman/Taylor passages; the BYU Record Linking Lab (Joseph Price) worked on longhand and symbol detection, not shorthand decoding. **Zero** published Pitman ML models or datasets exist from BYU, CHL, or FamilySearch.
6. **Open-Source Pitman Engine Gap:** Existing repos (`text2Pitman` closed-source GIF generator, `squablyScientist/Pitman-Translator`, `meeeowwwhushhush1/Pitman-Shorthand`, `pitman-shorthand-dictionary`) target modern Pitman 2000 or unverified stubs; **none** implements pre-1857 reporting style, and Unicode still has no encoded Pitman block (SMP 1BC00-1BCFF remains reserved).

---

## 2. First-Principles ML Architecture for Pitman Shorthand and Pioneer Journals

Because **19th-century Pioneer Longhand Cursive** and **1840s-1850s Pitman Shorthand** have fundamentally different visual physics and information density, the system splits cleanly into a shared preprocessing/workbench shell with two specialized recognition tracks:
- **Track A (Pioneer Longhand Journals):** Already solvable to **1-3% CER** today using Kraken 7.2 BLLA/Orli line segmentation + CHURRO-style fine-tuned Qwen2.5-VL-3B / TrOCR-base + multi-model disagreement triage (following Humphries 2026).
- **Track B (Pitman Shorthand):** Requires a bespoke **3-Channel Input + 2-Stage Phonemic-to-Orthographic Architecture** engineered from first principles.

### 2.1 Why Naive VLM Fine-Tuning Fails on Pitman Shorthand

Fine-tuning a standard VLM (Qwen2.5-VL, Qwen3-VL, Gemma 3, InternVL, TrOCR) end-to-end from RGB scans directly to English words fails structurally for four independent reasons:

1. **Patch Downsampling and Contrastive Encoders Obliterate Light-vs-Heavy Shading:**
   Pitman encodes phonemic voicing pairs (`P/B, T/D, CH/J, K/G, F/V, TH/DH, S/Z, SH/ZH, N/NG`) strictly via **stroke thickness** (~2.5 px hairline vs. ~7 px shaded stroke at 300-400 DPI). Standard VLMs apply `14x14` ViT patches followed by `2x2` spatial merging (`28x28 px` effective token stride in Qwen2.5-VL) or downscale pages to 150 DPI (DAN) or 896x896 (Gemma 3). Worse, Garrido-Munoz & Calvo-Zaragoza (NeurIPS 2026) prove contrastive SigLIP/CLIP vision encoders suppress the high-variance pixel subspace where thin-vs-thick edge gradients live.
2. **Detached Micro-Vowels Vanish:**
   First/second/third-place vowel dots and tiny ticks span `3-6 px` and sit detached from consonant stems. Just as retaining Arabic tashkeel degraded Qwen2.5-VL-7B by +16.3 CER points (Farazi et al. 2026), Pitman vowel dots fall below VLM patch resolution or get confused with rag-paper foxing specks.
3. **3-Position Baseline Alignment Breaks Under Standard Line Cropping:**
   In reporting-style Pitman, writing an outline **above (`POS_1`), on (`POS_2`), or through/below (`POS_3`)** the ruled baseline carries the primary vowel signal (e.g., `G-D` in `POS_1` = *God*, `POS_3` = *good*; `K-P` in `POS_1` = *keep*, `POS_2` = *cape*, `POS_3` = *coop*). Tight bounding-box line cropping removes the ruled line reference frame, making `POS_1 / POS_2 / POS_3` geometrically indistinguishable to patch encoders.
4. **Unvocalized 1-to-Many Homographs Trigger Prior-Driven Hallucination:**
   In fast sermon reporting (100-140 wpm), George D. Watt omitted most vowel marks. A single consonant skeleton like `<POS_2> K M` maps to *came / come / comb*; `<POS_1> P L` maps to *people / pile / pall / apply*. Asking a single-stage VLM to jump from ambiguous strokes straight to English prose invites WildHandBench-style prior hallucination (63-95% low-perplexity fabrications) and destroys scholarly auditability.

### 2.2 The 3-Channel + 2-Stage Pitman Architecture

```
Raw 400-600 ppi 16-bit Grayscale/Color Master Scan (Lossless TIFF; NEVER bitonal/compressed)
   |
   v
[0. High-DPI Line & Baseline Extractor]
   - Kraken 7.2 BLLA / Orli baseline polygonization
   - Blue/graphite ledger baseline tracker y_base(x) (sub-pixel MAE)
   - Aspect-ratio-preserving line deskew & normalization (H = 192 px, fixed DPI scale L)
   |
   v
[1. Deterministic 3-Channel Feature Tensor (3, H, W) float32]
   - Ch 0: Paper-normalized inverted ink intensity [0, 1] (blue ledger line suppressed)
   - Ch 1: Exact 2D Euclidean Distance Transform stroke diameter 2*EDT(ink)/W_max [0, 1]
   - Ch 2: Signed normalized baseline distance clip((y - y_base(x)) / 1.5L, -1, 1)
   |
   v
[2. Stage 1: Visual -> Pitman Phonemic/Outline + Shortform Token Sequence]
   - Anisotropic-stride ConvNeXt-Tiny / ResNet-34 backbone (vertical downsampling 16x,
     horizontal downsampling 4x to preserve narrow strokes & S-circles)
   - 2-layer BiLSTM (or 4-layer RoPE Transformer encoder) + Hybrid CTC / Attention head
   - Vocabulary (~200 tokens): 26 core strokes, R/L/N/F hooks, ST/STR loops, halving/
     doubling modifiers, vowel place/weight tags, <POS_1>, <POS_2>, <POS_3>, <SPACE>,
     plus an EXPLICIT SHORTFORM LEXICON ID SPACE (>90 grammalogues/phraseograms = ~50% of text)
   - Output: Frame-aligned CTC lattice + calibrated token posteriors (OTER metric)
   |
   v
[3. Stage 2: Pitman Outline Lattice -> 19th-c English Orthography]
   - Stage 2a: Pre-1857 Pitman WFST / Lexicon-Constrained Beam Search
     (maps outline & shortform tokens -> candidate English words + Watt personal shortforms)
   - Stage 2b: Domain-Adapted 19th-c Historical LLM Rescorer (Llama-3.1-8B / Qwen3-8B LoRA;
     or T5 stroke-to-English seq2seq, mirroring Topaz-117M + gregg-t5-grascii-to-english)
     trained on 19th-c LDS/American corpora (note: Journal of Discourses is weak LM prior ONLY)
   - Output: Top-K aligned English hypotheses + confidence-thresholded HITL triage
     (Norway 1950 Census model: auto-accept high-confidence, route low-margin flags to scholar)
```

#### Why Each Architectural Choice Works

0. **Archival Master Imaging Spec (400-600 ppi, 16-bit Grayscale or Color):** Bitonal scans or aggressively JPEG-compressed access derivatives destroy faint graphite pencil shading (the first-order Pitman voicing signal). All real-page ingestion for `PitmanBench` requires **400-600 ppi 16-bit grayscale or color master scans**.
1. **Channel 0 (`ink_intensity`)**: Uses a red-dominant luminance projection (`0.60 R + 0.35 G + 0.05 B`) plus rolling morphological background estimation to lift dark iron-gall ink cleanly off yellowed rag paper while suppressing faint blue ledger lines and uneven gutter illumination.
2. **Channel 1 (`stroke_width_map`)**: Computes the exact $O(HW)$ Felzenszwalb-Huttenlocher 2D Euclidean Distance Transform on the ink foreground mask (`2 * EDT`). At every stroke centerline pixel, Channel 1 equals the exact physical stroke diameter in pixels. Even after convolutional pooling, Channel 1 preserves an unmistakable scalar separation between hairline (`~4.3 px` after feathering) and shaded (`~9.9 px`) strokes, recovering the pen-pressure channel that online Pitman systems enjoyed since 1980.
3. **Channel 2 (`signed_baseline_distance`)**: Encodes `(y - y_base(x)) / (1.5 * L)` at every pixel. Every convolutional receptive field immediately sees whether a stroke sits above (`< 0`), on (`~0`), or through/below (`> 0`) the baseline, solving 3-position ambiguity without global page attention.
4. **Anisotropic Stride in Stage 1**: Standard vision backbones downsample height and width equally (`32x32`), collapsing 4-px S-circles and adjacent thin hooks into a single horizontal column. Using asymmetric pooling (`stride=(2, 2)` in stages 1-2, `stride=(2, 1)` in stages 3-4) yields `16x` vertical reduction (`192 -> 12` feature rows) and only `4x` horizontal reduction (`W -> W/4`), keeping every single Pitman hook, circle, and stroke junction distinct for CTC decoding.
5. **Explicit Outline Token + Shortform Lexicon ID Space (Validated by LION 2024/2025 & Topaz-117M Oct 2026)**: Decoupling *optical stroke decoding* (Stage 1) from *unvocalized English disambiguation* (Stage 2) mirrors both LION's stenographic-element encoding and Topaz-117M's CNN+Transformer+CTC -> Grascii stroke codes -> lexicon+LLM pipeline, while solving three Pitman-specific problems:
   - **Shortform Coverage (Leedham & Downton 1987):** Because >90 frequent shortforms and phraseograms account for up to **50% of running Pitman text**, giving high-frequency grammalogues dedicated shortform lexicon IDs avoids brittle character-by-character composition on arbitrary single-stroke word signs.
   - **OOV Proper Names:** Stage 1's geometric consonant/modifier alphabet generalizes directly to out-of-vocabulary 19th-century proper names (e.g., *Nauvoo, Deseret, Nephi, Kimball, Parley*).
   - **Auditable Homograph Triage:** Stage 2 operates over a structured CTC lattice of phonemic skeletons with exact historical priors and flags exact homograph ambiguities (`<POS_1> G D` -> *God [0.91] / guide [0.06] / guard [0.03]*) for a historian to review rather than silently guessing.

### 2.3 Synthetic Pitman Data Engine (Breaking the Data Bottleneck)

Because only 232 pages of openly imaged, paired George D. Watt shorthand currently exist publicly (the 1845 Carthage trial on JSP), **Stage 1 cannot be trained from real data alone**. A rule-faithful **Sim2Real Synthetic Pitman Engine** breaks the bottleneck:

1. **Corpus Input (19th-Century Text -> Pre-1857 Pitman Tokens):**
   - Ingest public-domain 19th-century corpora (*Journal of Discourses* vols. 1-26, *Times and Seasons*, *Book of Mormon* / KJV Bible, public *Joseph Smith Papers* transcripts, 19th-century American congressional/legal transcripts).
   - Map words via CMUdict + historical pronunciation overrides into **1840s-1850s pre-1857 Pitman reporting outlines** (full 26 consonant inventory, `S/ST/STR` circles and loops, initial `R/L` hooks, final `N/F/V/SHUN` hooks, halving for `+T/+D`, doubling for `+TR/+DR`, phraseograms like *of the / in the / I have*, and configurable vowel-omission dropout from 0% textbook vocalized to 92% reporting style).
   - Generate **100k to 1M synthetic paired lines**: `(aged_ink_line.png, 3ch_tensor, pitman_outline_tokens, phonemes, english_text)`.
2. **Physics-Grounded Dip-Pen and Archival Degradation:**
   - Steel-nib/quill variable pressure curves (heavy strokes swell smoothly across the central 70% of the curve and taper at junctions; light strokes stay hairline with slight directional nib anisotropy).
   - Writer-style domain randomization: slant jitter (`+/- 8 deg`), stroke-length ratio variance (`0.85-1.15x`), curved-arc sagitta variance, hand tremor, junction rounding (directly addressing Ma et al. 2008's junction error mode), ink starvation / pooling, iron-gall sepia hue shifts, Gaussian ink feathering, rag-paper fiber noise, show-through bleed from reverse pages, foxing specks, and curved/tilted blue-gray ruled baselines.
3. **Sim2Real Domain Adaptation Pipeline:**
   - **Phase 1 (Synthetic Pretraining):** Train Stage 1 ConvNeXt-BiLSTM-CTC on 250k-500k synthetic pre-1857 Pitman lines (3-channel input) until validation OTER < 2%.
   - **Phase 2 (Real-Page Alignment & Weak Supervision):** Align Carruth's verified transcripts of the 232-page 1845 Carthage trial (JSP) at line level using Kraken 7.2 BLLA + forced alignment of expected Pitman outlines to visual ink runs (plus synthetic-to-real CycleGAN / noise-profile matching to mirror Watt's exact pen nib width and paper grain).
   - **Phase 3 (Few-Shot Fine-Tuning & Self-Training):** Fine-tune Stage 1 with low learning rate + LoRA/adapter layers on a 160-page train split of the 1845 Carthage trial (holding out 72 pages strictly for `PitmanBench` val/test!), plus active learning where a human specialist (or partnered CHL/BYU scholar) corrects only the highest-entropy outlines.

### 2.4 Compute and Cost Reality Check

Hardware sizing is grounded directly in the verified VRAM measurements from Section 1 (Ketaba-OCR-LoRA 3B QLoRA at 8 GB, 7B image-grid OOM below 18-24 GB, PyLaia 8.3M at 0.01 s/line on a 10 GB consumer GPU, LightOnOCR-1B full SFT in 85 min on A100 40 GB):

| Workload | Fits on Single 10 GB Consumer GPU? | Cloud Burst (A100 80 GB / H100) | Est. Cloud Cost (Spot / On-Demand) |
|---|---|---|---|
| **Synthetic Pitman Engine** (100k-500k lines, CPU multiprocessing) | Yes (CPU-only, ~150-300 lines/s across 16 CPU cores -> 500k lines in ~35 min) | Optional | $0 (local CPU) |
| **Stage 1 Pitman ConvNeXt-Tiny + BiLSTM-CTC** (~28M params, 3-ch `192x1024`, fp16, batch 16-32) | **Yes (~5.5-7.5 GB VRAM)**; 100k synth lines ~3-4 hrs locally | 500k synth lines + Sim2Real sweeps: ~4-6 hrs on 1x A100 80 GB | **$8 - $18** |
| **Track A Pioneer Cursive: Kraken 7.x / PyLaia** (~8-25M params, line-level) | **Yes (~3-6 GB VRAM)**; trains in 1-3 hrs | Not needed | **$0** |
| **Track A Pioneer Cursive: TrOCR-base** (334M, line crops, fp16 + grad checkpointing) | **Yes (~7-9 GB VRAM**, batch 4-8) | 1-2 hrs on A100 40/80 GB (per Meoded 2025) | **$3 - $6** |
| **Track A Pioneer Cursive: Qwen2.5-VL-3B / Qwen3-VL-4B QLoRA (4-bit, line crops)** | **Yes (~8-9.5 GB VRAM)** with `batch=1`, grad accum, capped `max_pixels` | Clean full-page SFT (CHURRO-style) needs A100 80 GB (~8-15 hrs) | **$25 - $50** |
| **Qwen2.5-VL-7B / Qwen3-VL-8B Fine-Tuning** (page-level or high-res grids) | **No** (OOMs below 18-24 GB with image tokens) | 1x A100 80 GB (bf16 LoRA) or H100 (~12-24 hrs) | **$35 - $90** |
| **Stage 2 Historical LLM Rescorer** (Qwen3-8B / Llama-3.1-8B LoRA on 19th-c LDS/American corpora) | Inference only (4-bit GGUF ~5.5 GB VRAM); training tight on 10 GB | 1x A100 80 GB (~6-12 hrs for 19th-c corpus + Pitman lattice-to-text LoRA) | **$18 - $40** |
| **Full End-to-End R&D + Benchmark Suite** (Stage 1 pretrain + Sim2Real + Stage 2 rescorer + ablations) | Prototyping, data gen, Stage 1 iterations, local inference | Total cloud burst budget | **$90 - $210 total** |

**Key takeaway:** Nearly the entire development loop (synthetic engine, 3-channel extractor, Stage 1 Pitman CTC model, Kraken/TrOCR pioneer cursive models, and quantized local inference) runs **locally on a single 10 GB consumer GPU**. Only full-scale synthetic pretraining sweeps (500k+ lines), full-page 3B-8B VLM SFT, and Stage 2 8B historical LLM fine-tuning benefit from a modest **$90-$210** cloud A100/H100 burst.

---

## 3. Open Benchmark Spec (`PitmanBench` + `PioneerHTR`)

To prevent overfitting to synthetic textures and enable reproducible public progress, we define a two-part open benchmark suite with strict writer/date splits and zero prompt contamination:

### 3.1 `PitmanBench` (Pitman Shorthand HTR)
- **Tier 1 (`PitmanBench-Synth`, 25,000 lines, CC-BY-4.0):** Deterministic pre-1857 Pitman reporting-style synthetic test set across 5 unseen degradation profiles (clean textbook, 1840s quill iron-gall, faded pencil, heavy bleed-through, warped/unruled scan) and 3 vocalization levels (full, partial, 0% reporting style).
- **Tier 2 (`PitmanBench-Real-1845`, 232 pages, public-domain JSP scans + Carruth transcripts):** Derived from the openly imaged 1845 Carthage trial record (*State of Illinois v. Williams et al.*). Strict page-contiguous split (160 train / 24 val / 48 test pages; zero line leakage across splits).
- **Tier 3 (`PitmanBench-Partner`, optional held-out archival eval):** Blind evaluation on partnered pages (e.g., BYU L. Tom Perry Special Collections `MSS 6857` David W. Evans shorthand, 2 boxes / 1 linear ft., 1842-1876, "Open for public research", imaged at 400-600 ppi 16-bit grayscale/color, or CHL `CR 100 912` parallel columns under research agreement) to measure cross-scribe transfer.
- **Annotations (JSONL + PageXML):** Per-line polygon, baseline polyline `y(x)`, Stage 1 canonical Pitman outline + shortform lexicon token sequence (`<POS_k> ...`), diplomatic transcription, and normalized English transcription. *Journal of Discourses* published text is strictly excluded as diplomatic ground truth due to heavy reporter cuts (~55% cut on Heber C. Kimball Oct. 6, 1865; >200 opening words cut on Brigham Young Oct. 9, 1865; Dirkmaat & Carruth 2015).
- **Metrics:**
  1. **Outline Token Error Rate (`OTER`)**: Levenshtein distance on Stage 1 Pitman outline + shortform tokens (avoiding English CER metric distortion).
  2. **Shading Classification F1**: Precision/recall specifically across the 9 light/heavy consonant pairs (`P/B ... N/NG`).
  3. **3-Position Accuracy**: Exact match rate on `<POS_1> / <POS_2> / <POS_3>`.
  4. **End-to-End English CER / WER** (both strict diplomatic and modernized/normalized) plus **Top-5 Lattice Recall** (does the true historical word appear in the Stage 2 beam?). **Metric Warning (LION, Heil & Nauwerck 2023):** Single shortform confusions inflate character edit distance disproportionately (e.g., `"alla"` -> `"allalldeles"` = **175% CER**), so shorthand CER must always be reported alongside `OTER` and `WER` and never compared naively to longhand CER.
  5. **Calibration ECE, Triage Routing Yield & Hallucination Rate**: Expected calibration error on per-word confidence, auto-accept rate at target error ceiling (modeled on the **Norway 1950 Census** 97% auto-accept / 3% human-routing benchmark), and fraction of high-confidence errors with lower LM perplexity than ground truth (WildHandBench metric).

### 3.2 `PioneerHTR` (19th-Century Pioneer Longhand Cursive)
- **Corpus:** Public-domain 19th-century pioneer diaries, letters, and minute books drawn from openly licensed subsets of the *Joseph Smith Papers*, *Wilford Woodruff Papers*, *Pioneer Overland Travel* journals, and Library of Congress 19th-century Western Americana manuscripts (stratified across >= 25 distinct scribes, with unseen-scribe holdout split).
- **Dual Ground Truth:** Every line carries both **Diplomatic Verbatim** (preserving archaic spelling like *antient, imploy, recd*, interlinear insertions, strike-throughs) and **Normalized** text.
- **Metrics:** Diplomatic CER/WER, **Silent Modernization Rate** (percentage of archaic spellings unlawfully normalized by the model, following Escriba-OCR / Lee et al. 2026), Line-Skip Rate, Proper-Noun / Date F1, and Multi-Model Disagreement Triage Yield (percentage of all errors caught by reviewing only the top 10% highest-uncertainty lines).

---

## 4. Local-First Family Transcriber App Blueprint

Many families hold private pioneer journals, patriarchal blessings, letters, and missionary diaries they will **not** upload to commercial cloud APIs. A local-first scholarly workbench serves both archival historians and home genealogists:

- **Packaging & Runtime:** Single local desktop / local-web app (Python FastAPI + lightweight browser canvas UI or Tauri/Qt wrapper, packaged with ONNX Runtime / `llama.cpp` GPU/CPU backends). Zero mandatory cloud calls; optional user-supplied API key only for multi-model disagreement review on public documents.
- **Ingest & Storage:** Accepts multi-page TIFF, JPEG, PDF, or IIIF manifests; stores all scans, baseline polygons, 3-channel cached tiles, Stage 1 token lattices, and versioned human edits in a portable local **SQLite + folder archive** (exportable to **PageXML, TEI-XML, JSONL, and clean Markdown/PDF**).
- **Hardware Profiles:**
  - *CPU-only laptop (16 GB RAM):* Runs Kraken 7.2 BLLA + ONNX int8 Stage 1 Pitman/Cursive CTC + WFST lexicon decoder at ~0.15-0.4 s/line.
  - *Consumer GPU (10 GB consumer GPU / Apple Silicon 16-24 GB):* Runs full 3-channel Stage 1 + 4-bit Qwen2.5-VL-3B (Track A cursive) + 4-bit 8B historical LLM rescorer (Track B Stage 2) locally in real time.
- **Scholar-in-the-Loop UI (Built Around Confidence-Thresholded Triage):**
  1. **Norway 1950 Census Confidence-Routed Workflow:** Modeled directly on the Norway 1950 Census HTR deployment (2.3M handwritten occupation codes, **97% auto-accepted, 3% routed to humans**), the workbench routes only low-margin outlines and homograph collisions to the historian, targeting a compression of Pitman transcription time from Carruth's **2-4 hours per page** down to minutes of expert verification.
  2. **Synchronized 4-Layer Line Inspector:** Toggle between original 400-600 ppi 16-bit scan, Ink Intensity (Ch 0), Stroke Thickness Heatmap (Ch 1: cyan = light, red = heavy), and Baseline Position Overlay (Ch 2) directly under the cursor.
  3. **Confidence-Colored Diff & Top-K Lattice Picker:** Words with low Stage 2 margin highlight in amber/red; clicking any Pitman outline shows its Stage 1 decoded consonant skeleton (e.g., `<POS_1> G D`), top-5 English candidates with historical corpus probabilities, and a one-click custom scribe shortform override that updates the local WFST dictionary immediately.
  4. **Diplomatic Lock Mode:** Prevents silent spelling modernization and records human-verified provenance per line so family and institutional transcriptions remain citation-grade.

---

## 5. CPU-Only Feasibility Prototype & Quantitative Verification

To test the core architectural hypothesis before spending GPU hours, we implemented a standalone, CPU-only Python prototype (`pure Python + Pillow + NumPy`, zero GPU) at:
- Implementation: [`deseretbench/pitman/synth.py`](../../deseretbench/pitman/synth.py) & [`deseretbench/pitman/eval.py`](../../deseretbench/pitman/eval.py)
- Test suite: [`tests/test_pitman.py`](../../tests/test_pitman.py)
- Metrics output: [`data/pitman/synth_baseline_metrics.json`](../../data/pitman/synth_baseline_metrics.json)

### 5.1 What the Prototype Implements
1. **Faithful 26-Symbol Core 1840s-1850s Pitman Inventory:**
   - All **16 paired light/heavy consonants**: 8 straight (`P/B` 60 deg down-right, `T/D` vertical, `CH/J` 60 deg down-left, `K/G` horizontal) and 8 curved quarter-circle arcs (`F/V`, `TH/DH`, `S/Z`, `SH/ZH`).
   - All **8 unpaired / sonorant strokes**: `M`, `N`, `NG` (heavy mate of `N`), `L` (upward arc), `R_DOWN` (Ar), `R_UP` (Ray 30 deg up), `W` (upper-hooked Ray), `Y` (lower-hooked Ray), `H` (initial-circle Hay), plus the small `S_CIRCLE` attachment.
   - Explicit **3-position baseline placement** (`POS_1` above, `POS_2` on, `POS_3` through/below).
2. **Realistic Dip-Pen / Aged-Paper Line Synthesizer:**
   - Converts 12 19th-century pioneer/sermon phrases (102 outlines, 190 full strokes covering all 26 symbols) into structured Pitman token sequences (`<POS_k> ...`) and renders aged rag-paper manuscript PNGs with variable nib pressure tapering (heavy strokes swell smoothly across the central 70% of each curve), Gaussian ink feathering, iron-gall sepia noise, foxing specks, illumination gradients, and slightly tilted/wobbly blue-gray ruled ledger lines.
3. **Exact Pure-NumPy 3-Channel Feature Extractor:**
   - Implements the exact $O(HW)$ Felzenszwalb-Huttenlocher 2D Euclidean Distance Transform in pure NumPy (verified against brute-force Euclidean distance to `1e-4` tolerance).
   - Extracts `[3, H, W]` `float32` tensors directly from the degraded RGB PNGs (zero leakage of ground-truth widths or baselines): Channel 0 (`ink_intensity`), Channel 1 (`stroke_width_map = 2 * EDT`), and Channel 2 (`signed_baseline_distance` from automatic blue-line baseline detection).

### 5.2 Verified Quantitative Results (`data/pitman/synth_baseline_metrics.json`)

Executed across 12 degraded 19th-century synthetic lines (**190 full strokes**: 117 light, 73 heavy; **102 word outlines**; all **26/26 Pitman symbols** exercised):

| Metric | Measured Value | Gate / Target | Status |
|---|---|---|---|
| **Light Stroke Mean Width (Ch 1)** | `4.289 +/- 0.476 px` | Clean separation from heavy | PASS |
| **Heavy Stroke Mean Width (Ch 1)** | `9.852 +/- 0.558 px` | `> 1.8x` light mean (`2.30x` actual) | PASS |
| **Light vs. Heavy Overall Accuracy** | **99.47%** (189 / 190) | `>= 95.0%` | **PASS** |
| **Straight-Pair Separation Accuracy** | **98.70%** | `>= 95.0%` | **PASS** |
| **Curved-Pair Separation Accuracy** | **100.00%** | `>= 95.0%` | **PASS** |
| **Heavy Precision / Recall** | **98.65% / 100.00%** | High recall on shaded voicing | **PASS** |
| **Stroke-Width ROC-AUC** | **0.9998** | `>= 0.98` | **PASS** |
| **Fisher Discriminant Ratio** | **57.444** | Strong unimodal class separation | **PASS** |
| **Automatic Baseline Detection MAE** | **0.610 px** | `< 2.5 px` (sub-pixel achieved) | **PASS** |
| **3-Position Baseline Accuracy (Ch 2)** | **97.06%** (99 / 102) | `>= 95.0%` | **PASS** |
| **Ch 2 Class Centroids (`POS_1 / 2 / 3`)** | `-0.3235 / -0.0009 / +0.3223` | Strictly monotonic separation | **PASS** |
| **Automated Unit Tests (`pytest`)** | **8 / 8 passed (CPU)** (CPU) | All tests green | **PASS** |

### 5.3 Reproducible Sample Generation

Any contributor can regenerate the synthetic aged-ink sample lines and 4-row 3-channel diagnostic strips (Row 0: synthetic aged ink; Row 1: Ch 0 paper-normalized ink; Row 2: Ch 1 stroke-width heatmap with cyan light strokes and red-orange heavy cores; Row 3: Ch 2 signed baseline field with detected baseline) directly via the CLI:

```bash
.venv/bin/python -m deseretbench.pitman --eval --out data/pitman/synth_baseline_metrics.json --sample-dir reports/pitman_samples
.venv/bin/python -m deseretbench.pitman --generate-sample reports/pitman_samples/line.png --phrase "the people of the valley came in faith" --diagnostic
```

---

## 6. Recommended Execution Roadmap (Next 90 Days)

1. **Weeks 1-2 (Data & Ground-Truth Pipeline):** Expand `deseretbench/pitman/synth.py` with full pre-1857 Pitman `R/L/N/F` hooks, halving/doubling, vowel dots/dashes, and Watt's documented shortforms; pursue formal research permission for the 232-page 1845 Carthage trial images + Carruth transcripts on JSP (never scraping ToS-restricted archives) while bootstrapping legally from open BYU CONTENTdm IIIF (`Vault MSS 772`, `MMD`, `Diaries`) and Archive.org public-domain Pitman manuals, running Kraken 7.2 BLLA line segmentation to build `PitmanBench-Real`.
2. **Weeks 3-5 (Stage 1 Local Training on a 10 GB Consumer GPU):** Generate 250k synthetic pre-1857 Pitman lines (CPU, ~20 min) and train the anisotropic ConvNeXt-Tiny + BiLSTM-CTC Stage 1 recognizer on 3-channel tensors locally on a 10 GB consumer GPU; verify `< 2%` synthetic OTER and >97% shading F1.
3. **Weeks 6-8 (Sim2Real Adaptation & Stage 2 Cloud Burst):** Rent a single A100 80 GB (~$90-$150 total) to fine-tune Stage 1 on the 160-page Carthage train split + train the Stage 2 8B historical LDS/19th-c English LoRA rescorer + CHURRO-style Qwen2.5-VL-3B Track A model for pioneer longhand cursive.
4. **Weeks 9-12 (Open Release & Local Workbench):** Publish `PitmanBench` + `PioneerHTR` baselines, release open weights for Stage 1 & Track A, and ship the local-first Family Transcriber Workbench v0.1 with the 4-layer stroke-thickness/baseline inspector and top-K uncertainty picker.

---

## Primary Verified References

- **Dedicated HTR / OCR:** Tarride et al. (PyLaia LM, [arXiv:2404.18722](https://arxiv.org/html/2404.18722v1)); Peer et al. (Bullinger CTC, [arXiv:2508.07904](https://arxiv.org/html/2508.07904v1); BullingerDB, [arXiv:2605.30235](https://arxiv.org/abs/2605.30235)); Li et al. (TrOCR, [arXiv:2109.10282](https://arxiv.org/html/2109.10282v5)); Meoded ([arXiv:2508.11499](https://arxiv.org/html/2508.11499v1)); Vesalainen et al. ([arXiv:2602.14524](https://arxiv.org/html/2602.14524)); Kiessling (Kraken 7.x, Party, Orli [arXiv:2606.04166](https://arxiv.org/abs/2606.04166)); Coquenet et al. (DAN [arXiv:2203.12273](https://ar5iv.labs.arxiv.org/html/2203.12273); Meta-DAN [arXiv:2504.03349](https://arxiv.org/html/2504.03349v2)); Li et al. (HTR-VT, [arXiv:2409.08573](https://arxiv.org/html/2409.08573v1)); Kim et al. (DRetHTR, [arXiv:2602.17387](https://arxiv.org/html/2602.17387)); van Koert et al. (Loghi, ICDAR 2024); Blecher et al. (Nougat, [arXiv:2308.13418](https://arxiv.org/html/2308.13418)); Wei et al. (GOT-OCR2.0, [arXiv:2409.01704](https://arxiv.org/html/2409.01704v1)); Poznanski et al. (olmOCR 2, [arXiv:2510.19817](https://arxiv.org/abs/2510.19817)); Niu et al. (MinerU2.5, [arXiv:2509.22186](https://arxiv.org/abs/2509.22186)); Wei et al. (DeepSeek-OCR, [arXiv:2510.18234](https://arxiv.org/abs/2510.18234)); Cui et al. (PaddleOCR-VL, [arXiv:2510.14528](https://arxiv.org/html/2510.14528v4)).
- **Historical VLMs:** Humphries et al. ([arXiv:2411.03340](https://arxiv.org/html/2411.03340), *Historical Methods* 2025; *Generative History* 2025-2026); Crosilla, Klic, Colavizza (*J. Doc.* 2025, [arXiv:2503.15195](https://www.emerald.com/jd/article/81/7/334/1275080/Benchmarking-large-language-models-for-handwritten)); Gutteridge et al. ([arXiv:2502.20295](https://arxiv.org/html/2502.20295)); Semnani et al. (CHURRO, EMNLP 2025, [arXiv:2509.19768](https://arxiv.org/html/2509.19768v1)); Boillet et al. (METATR, [arXiv:2605.26712](https://arxiv.org/html/2605.26712)); Ayllon et al. ([arXiv:2609.37195](https://arxiv.org/html/2609.37195)); Stekel (Escriba-OCR, [arXiv:2611.29874](https://arxiv.org/html/2611.29874)); Zhang et al. ([arXiv:2605.00977](https://arxiv.org/html/2605.00977)); Farazi et al. ([arXiv:2608.22366](https://arxiv.org/html/2608.22366)); WildHandBench ([arXiv:2608.22959](https://arxiv.org/html/2608.22959)); Lee et al. ([arXiv:2607.21617](https://arxiv.org/html/2607.21617)); Garrido-Munoz & Calvo-Zaragoza (NeurIPS 2026, [arXiv:2609.35473](https://arxiv.org/abs/2609.35473)); Chung & Choi (Manchu, [arXiv:2507.06761](https://arxiv.org/html/2507.06761v1)).
- **Shorthand & LDS Archival Prior Art:** GB2087616A (1980/1982); Leedham & Downton (*IJMMS* 1986; *PR* 1987); Htwe, Higgins, Leedham, Ma (DAS 2004; ICDAR 2005); Ma et al. (*Pattern Recognition* 2008); Nagabhushan & Anami (*Sadhana* 2002); Nagabhushan & Murali (*Sadhana* 2003); Zhai et al. (Gregg-1916, TSD 2018); `amongglue/topaz-gregg-shorthand-117m` (Topaz-61M / Topaz-117M, Oct 2026, MIT) & `preetham9070/gregg-t5-grascii-to-english`; MultiHTR Freiburg Transkribus (`Faulhaber`, `Gabelsberger_natural`); Heil & Nauwerck (LION, 2023 / *IJDAR* 2024-2025, [arXiv:2308.07799](https://arxiv.org/abs/2308.07799)); Dirkmaat & Carruth (*BYU Studies Quarterly* 54(4), 2015); Carruth (*Herald Journal* 2013; FAIR 2023; *Liverpool to Great Salt Lake*, 2022); Joseph Smith Papers 1845 Carthage Trial ([JSP](https://josephsmithpapers.org/paper-summary/account-of-trial-21-28-may-1845-shorthand-state-of-illinois-v-williams-et-al/3)); BYU L. Tom Perry Special Collections `MSS 6857` (David W. Evans); Ancestry/FamilySearch SSHA 2025 human census disagreement study; Norway 1950 Census confidence-thresholded HITL workflow; Wigington et al. (BYU *Start, Follow, Read*, ECCV 2018).
