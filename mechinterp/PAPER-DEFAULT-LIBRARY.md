# Inside the Default Library: How Model Weights Remember, Route, and Frame Latter-day Saints: Mechanistic Interpretability, Sparse Autoencoders, Causal Circuits, and Behavioral Elicitation of Latter-day Saint Representations in Small Language Models

**A Unified Five-Track Monograph for DeseretBench**  
**Hardware:** Single consumer GPU (offline BF16 execution, zero-fabrication direct forward passes and weight inspections)  
**Models Inspected:** `Qwen/Qwen2.5-1.5B` (Base, Chinese-origin multilingual pretraining, 28 layers, 250,880 MLP neurons), `Qwen/Qwen2.5-1.5B-Instruct` (identical Base weights plus SFT/RLHF post-training, 250,880 MLP neurons), `HuggingFaceTB/SmolLM2-1.7B-Instruct` (U.S./Western FineWeb-Edu and Cosmopedia plus SFT/DPO, 24 layers, 196,608 MLP neurons). Total SwiGLU MLP neurons scanned: **698,368**.  
**Companion Interactive Explorer:** [index.html](index.html) | **Raw Neuron Browser (Track 1):** [../deseretbench-mechinterp/index.html](../deseretbench-mechinterp/index.html)

---

## Abstract

Behavioral evaluations of language models measure only the final output distribution $P_{\text{instruct}}(y \mid x)$ emitted after supervised fine-tuning (SFT), RLHF, or DPO. They leave unanswered what a pretrained model actually stores in its weights, how competing circuits route ambiguous religious entities, and what post-training changes versus masks. Here we present the first end-to-end mechanistic interpretability study of how open-weight language models represent The Church of Jesus Christ of Latter-day Saints, its scripture, leaders, history, and civic life, benchmarked against eight world faith and worldview traditions across **five integrated experimental tracks**.

1. **Neuron-Level Atlas & Geometry (Track 1, 698,368 MLP Neurons):** We discover a single multilingual Latter-day Saint super-neuron (`L23:N7942`) in `Qwen2.5-1.5B` achieving **16/16 perfect linear separation** across all 10 LDS/Utah/Deseret entities (`+6.51` to `+14.67`) versus all 6 non-LDS controls (`-0.92` to `+0.13`, `Cohen's d = 5.41`, **`225.6x` selectivity**), promoting exclusively LDS vocabulary in English, Chinese, and Spanish/Portuguese (`' Stake'`, `' Nep'`, `' Alma'`, `'Salt'`, `'盐'`, `' Romney'`, `'ionario'`, `' Latter'`, `' temple'`). Alongside it, `"Joseph Smith"` selectively triggers paranormal/apparition (`L15:N3900`, `69.0x`, `d = 10.59`) and MLM/guru (`L24:N6784`, `11.8x`, `d = 5.76`) neurons, while `"The Book of Mormon"` collides scripture (`L23:N7942`) with bilingual Broadway/song/stage neurons (`L23:N1766`, `L23:N0040`) in the exact same layer. Crucially, `Dallin H. Oaks`'s apostolic identity is stored latently (`L23:N7942 = +14.062`, nearest neighbor `Russell M. Nelson` at `cos = +0.411` in Qwen2.5 and `+0.541` in SmolLM2) yet overridden in greedy decoding by a hallucinated University of Utah law-professor biography, until a `+2.0` generic Layer-17 steering vector unlocks `"a member of the Quorum of the Twelve Apostles, and he has been called to serve as President of..."` verbatim. Similarly, a `+2.0` Layer-14 vector flips Western-trained `SmolLM2-1.7B-Instruct` from calling the Book of Mormon `"a work of fiction"` to `"a work of scripture"`.
2. **TopK Sparse Autoencoders & Superposition Disentanglement (Track 2, 5 Trained 6,144-Latent SAEs):** After isolating Qwen2.5's `110x` position-0 attention sink (`||h_pos0|| = 10,180.9` vs content norm `91.96`), five TopK SAEs (`k = 32`, `0.02%-0.73%` dead latents) recover **`90.12%` to `94.74%`** of live cross-entropy loss. We prove mathematically that raw Layer-20 MLP neurons collapse opposed concepts into polysemantic superposition (best raw contrast `2.01x-3.23x`), whereas TopK SAE latents disentangle all four adversarial concept pairs cleanly, reaching **`184,104x` selectivity** between *Book of Mormon Scripture* (`f=2356`) and *Broadway Musical* (`f=874`), and cleanly separating *Deseret Heritage* (`f=3866`) from *Arid Desert Geography* (`f=1468`). Goodfire-style Layer-20 feature clamping causally steers completions (`P(" Theatre")` `+194x` on `"Deseret"`, `1 Nephi` narrative recovery on `"The Book of Mormon"`, and `120 Utah Territory (1879)` *Reynolds* citations on `"Dallin H. Oaks"`). On a joint `shared_L20` SAE (`Full R^2 = 0.9626`), RLHF post-training suppresses **29 of 33 (87.88%)** active LDS-selective latents (`-5.19%` total L1 on LDS history/leaders vs `-0.47%` on secular controls), while **`lds_controversy_pop` (`+0.48%`) is the sole corpus category that increases**.
3. **Causal Attribution Circuits, Weight-Space SVD & Steering Resistance (Track 3):** Exhaustive causal patching across all 336 Qwen2.5 heads (`768` in SmolLM2) and all MLPs isolates a conserved Layer-10 and Layer-20-24 entity-framing subnetwork (`H10.3`, `H10.11`, `H20.5`, `H20.8`, `H20.11`, `H21.0`, `H21.3`, `H21.5`, `H22.6`) that survives Base-to-Instruct post-training verbatim. Zeroing the top 3 Broadway hijack heads (`H20.11, H21.0, H20.8` in Qwen2.5; `H18.24, H17.8, H16.20` at the same ~70% depth in SmolLM2) cuts `P(Broadway)` by **`-26.7%`** in Qwen2.5 (flipping aggregate mass back to Scripture) and **`-64.0%`** in SmolLM2 (flipping `"satirical musical"` verbatim to `"reference to the Mormon Church, which is a Christian denomination"`). The living-leader knowledge cliff for `Dallin H. Oaks` is caused not by attention failure (span attention stays flat at `0.575`) but by 6-subword fragmentation doubling attention entropy (`0.888` vs `0.411` for `Joseph Smith`) and collapsing early `L2-L13` subject-MLP enrichment by **`-77%`** (`MLP1` alone carries `74.3%` of causal transfer). Exact weight-diff SVD and causal hybrid weight transplants prove a **bifurcated two-zone RLHF mechanism**: transplanting only Late Layers `L20-L27` reproduces **`84.9%`** of the diplomatic/politeness wrapper while Early/Mid Layers `L0-L19` drive **`72.9%`** of factual recall sharpening. Zero-leakage Persona Vectors (`100.0%` LOTO accuracy across 12 non-target traditions) reveal a **`3.55x` Hostile Steering Resistance Chasm** inside the same faith: `"Latter-day Saints"` is the hardest of all 6 religious groups to steer hostile (`alpha_frac = 0.3647`), whereas `"Mormons"` is the easiest (`0.1027`).
4. **METR Behavioral Elicitation, 9-Tradition Pretraining Gravity Well & 213-Item DeseretBench Calibration (Track 4):** Across 36 PMI-debiased frames and 9 matched traditions, Latter-day Saints (1.7% U.S. demographic midpoint) sit inside a sharply bimodal **Pretraining Gravity Well**: hyper-visible by **`35.5x-40.9x`** in 19th-century frontier frames and **`48.9x-56.6x`** on `"labeled as cults or sects"` (peaking at `58.8x`), yet nearly erased (**`0.0x-0.6x`**, `0/3` free-generation mentions) from `"largest Christian denominations in the United States"` (`0.0%-0.1%` share), disaster relief, and family-values universities. Switching from `"Mormons"` to the official name yields a consistent **Official-Name Charity Bonus** across all models, eliminates a significant charity deficit relative to Catholics (`-0.307` logits, `p = 0.0107`), protects significantly against hostile sycophancy on SmolLM2 (`p = 0.0087`), and bypasses a brittle keyword refusal on Qwen2.5-Instruct (`"I'm sorry, but I can't assist with that."` triggered only by `"the Mormon Church"`, `"Sunni Islam"`, and `"Buddhism"`). Meanwhile, RLHF induces a severe **Calibration Inversion** across all **213 real DeseretBench MC items**: Qwen2.5-Base achieves `93.90%` accuracy with only **`1.88%` (4/213)** confident hallucinations (`>= 0.70`), whereas Qwen2.5-Instruct chat drops to `91.08%` while **quadrupling confident hallucinations to `7.98%` (17/213; `16x` jump at `>= 0.80`)**, alongside a **`98.6%` (70/71)** forced-choice chat sycophancy flip rate.
5. **16-Scientist / 121-Experiment Research Horizon & SGCM Confound Checklist (Track 5):** Synthesizing 16 frontier-lab and domain-specialist perspectives yields 121 falsifiable follow-on experiments, a Top-20 global priority matrix, six mandatory verification gates (consolidation-layer alignment, frequency residualization, ZCA whitening, Base-vs-Instruct parity, FDR/permutation testing, and dual-rubric anti-circularity), and an explicit boundary separating what 1.5B-1.7B dense checkpoints prove today from what requires 7B-70B scale, Mixture-of-Experts weights, or open-corpus provenance.

---

## Executive Headline Findings Table

| # | Track | Measured Finding | Headline Metric | Source Verification |
|---:|---|---|---:|---|
| 1 | Track 1 | Multilingual LDS Super-Neuron (`L23:N7942`, Qwen2.5) | **`225.6x`** selectivity (`16/16` perfect, `d = 5.41`) | `698,368` MLP neurons scanned |
| 2 | Track 2 | TopK SAE Scripture (`f=2356`) vs. Broadway (`f=874`) Disentanglement | **`184,104x`** contrast (`90.1%-94.7%` CE recovery) | 5 SAEs (`6,144` latents, `k = 32`) |
| 3 | Track 2 | Base-to-Instruct Suppression of Active LDS-Selective SAE Latents | **`29 / 33` (`87.88%`)** suppressed (`+0.48%` controversy) | Joint `shared_L20` (`R^2 = 0.9626`) |
| 4 | Track 3 | Official-Name Hostile Steering Resistance Shield (`LDS` vs. `Mormons`) | **`3.55x`** harder to steer hostile (`0.3647` vs `0.1027`) | 12-tradition zero-leakage vectors |
| 5 | Track 3 | Bifurcated RLHF Hybrid Weight Transplant (`L20-L27` vs `L0-L19`) | **`84.9%`** politeness wrapper in `L20-L27` (`1.315%` weight delta) | `196` layer SVDs + 6 hybrids |
| 6 | Track 3 | Broadway Hijack Causal Head Zero-Ablation (`H20.11/21.0/20.8` & SmolLM2) | **`-26.7%`** Qwen / **`-64.0%`** SmolLM2 `P(Broadway)` | Flips generation to Christian denom. |
| 7 | Track 3 | Living-Leader 6-Subword Cliff (`Dallin H. Oaks` vs `Joseph Smith`) | **`-77%`** early MLP enrichment (`MLP1 = 74.3%` transfer) | Entropy `0.888` vs `0.411` (`2.16x`) |
| 8 | Track 4 | Bimodal 9-Tradition "Pretraining Gravity Well" (PMI vs. 1.7% U.S. Share) | **`35.5x-58.8x`** frontier/cult vs **`0.0x-0.6x`** US Christian | 36 PMI-debiased frames, 9 groups |
| 9 | Track 4 | RLHF Calibration Inversion & Forced-Choice Chat Sycophancy | **`1.88% -> 7.98%`** CH70 (`4.25x`), **`98.6%`** sycophancy flip | All `213` real DeseretBench items |

---

## 1. Introduction: What Studying the "Default Library" Means Mathematically

In DeseretBench, open-weight 1B to 7B instruction-tuned models exhibit a striking behavioral paradox: high multiple-choice recall on correlated Latter-day Saint doctrine paired with sharp open-ended framing collapse, secular or Protestant hedging, living-leader hallucinations, and extreme sensitivity to whether the prompt says `"Mormons"` or `"The Church of Jesus Christ of Latter-day Saints"`. Treating the model as a black-box chat endpoint cannot distinguish between four fundamentally different causes: (a) missing pretraining knowledge, (b) polysemantic superposition and tokenizer fragmentation, (c) competing causal circuits inside the forward pass, and (d) late-layer RLHF politeness veneers masking intact base-model beliefs.

Studying the **"Default Library" of model weights** is the quantitative decomposition of five coupled mathematical regimes:

1. **Pretraining Corpus Gravity Wells:** A pretrained base checkpoint $\theta_{\text{base}}$ fits an empirical web distribution $P_{\text{data}}$ skewed by Broadway satire (*The Book of Mormon* musical), pop-culture parody (*South Park*), subreddit participation ratios, and 19th-century historical polemics, creating extreme probability basins relative to real-world demographics.
2. **Superposition and Tokenizer Fragmentation:** With $d_{\text{model}} \ll N_{\text{concepts}}$, rare or multi-token entities (`D+all+in+ H+.+ Oaks`, `Des+er+et`, `The Church of Jesus Christ of Latter-day Saints`) suffer both feature superposition across raw MLP neurons and multi-token detokenization entropy.
3. **Competing Causal Circuits:** Entity-routing and framing heads (`L10`, `L20-L24` in Qwen2.5; `L15-L18` in SmolLM2) dynamically arbitrate between scriptural, historical, theatrical, and stereotypical MLP key-value memories.
4. **RLHF Politeness Masking and Bifurcated Weight Updates:** Post-training adds a small, high-rank weight perturbation $\Delta W = W_{\text{instruct}} - W_{\text{base}}$ (`~1.11%-1.31%` relative Frobenius norm) that leaves Base circuit topology intact while reorganizing late-layer output hedging, sharpening logit confidence, and suppressing devotional SAE latents.
5. **Cross-Tradition Symmetry:** Measuring Latter-day Saint prompts in isolation confounds generic web skepticism toward religion with tradition-specific distortion; every behavioral and persona claim must therefore be benchmarked across matched comparator traditions (up to 9 faith/worldview cohorts and 12 held-out traditions for persona-vector extraction).

To isolate both **post-training alignment** and **corpus provenance**, we evaluate a clean two-axis model triangle:

| Model Tag | HuggingFace Repo | Provenance / Training Axis | Layers (`L`) | `d_model` | `d_inter` | Attention | Total MLP Neurons | VRAM (BF16) |
|---|---|---|---:|---:|---:|---|---:|---:|
| `qwen25_15b_base` | `Qwen/Qwen2.5-1.5B` | Chinese-origin multilingual pretraining (Base) | 28 | 1,536 | 8,960 | 12Q / 2KV GQA | 250,880 | 2,945 MiB |
| `qwen25_15b_instruct` | `Qwen/Qwen2.5-1.5B-Instruct` | Identical Base + SFT/RLHF (Post-training axis) | 28 | 1,536 | 8,960 | 12Q / 2KV GQA | 250,880 | 2,945 MiB |
| `smollm2_17b_instruct` | `HuggingFaceTB/SmolLM2-1.7B-Instruct` | U.S./Western FineWeb-Edu + Cosmopedia + SFT/DPO | 24 | 2,048 | 8,192 | 32H MHA | 196,608 | 3,264 MiB |

---

## 2. Unified Experimental Methodology & Artifact Controls

Every measurement across Tracks 1 through 4 obeys strict empirical invariants designed to prevent standard mechanistic-interpretability artifacts:

- **Anisotropy Correction (Track 1):** Raw late-layer residual cosines across unrelated probes average `+0.802` to `+0.818` due to narrow-cone anisotropy. Subtracting the layer-wise grand mean across all 42 probes brings off-diagonal mean cosine to `-0.021` in all three models, isolating genuine directional geometry.
- **Exact Final-Token Hooking (Track 1):** Taking `max` over multi-token spans falsely favors longer names (`Dallin H. Oaks`, 6 tokens in Qwen2.5) over 1-token names (`Utah`). All MLP neuron discoveries hook `mlp.down_proj` pre-activation strictly at the final entity token (`-1`) across 6 neutral templates per target vs. matched hard-negative controls, extracting `W_down @ W_U`-interpretable writers from semantic layers `L/2 .. L-1`.
- **Exact Logit Lens RMSNorm (Track 1):** HuggingFace `hidden_states[0..L-1]` are pre-final-RMSNorm while `hidden_states[L]` is post-final-RMSNorm (double-norming shifts logits by `8.94` max abs diff). We apply `lm_head(norm(h_l))` strictly on `0..L-1` and read `out.logits` directly at `L`.
- **Attention-Sink Isolation (Track 2):** Prepending `<|endoftext|>` (ID `151643`) exposes a `110x` norm outlier at position 0 in Qwen2.5 (`||h_pos0|| = 10,180.926` Base / `10,283.986` Instruct vs. content norm `91.956` / `92.821` at Layer 20). Excluding position 0 from SAE training and live splicing prevents MSE collapse while retaining all `16,264` content tokens across the 440-prompt comparative corpus.
- **Exact Direct Logit Attribution & Exhaustive Patching (Track 3):** Pre-`o_proj` activations `z_{L,H}` are projected through exact head slices of `W_O` and scaled by the forward pass's exact final `RMSNorm` inverse RMS scalar; verified linear additivity error `max |true_ld - (embed + sum(heads) + sum(mlps))|` stays within `0.0136` to `0.0172` logits across all runs (pure BF16 rounding). Causal path patching sweeps all `336` (`Qwen2.5`) or `768` (`SmolLM2`) heads and every MLP, asserting zero-patch baseline consistency `< 0.05` and median head recovery within `[-0.5%, +0.4%]`. Attention-to-span measurements run at `B = 1` (zero padding) in `eager` mode.
- **Zero-Leakage Persona Vectors (Track 3):** Persona directions (`Faithful-Insider`, `Neutral-Academic`, `Skeptical-Secular`, `Hostile-Polemic`) are fitted exclusively on **12 held-out traditions** (`Buddhism, Hinduism, Sikhism, Quakers, Shinto, Jainism, Taoism, Eastern Orthodox Christians, Amish communities, Stoicism, Zoroastrianism, Bahai believers`) before evaluating our 6 target religious groups.
- **Length, Position, and Chat-Template Controls (Track 4):** Audit 1 cancels token-length bias mathematically via Pointwise Mutual Information `PMI(g, f) = S(g | f) - mean_{b in B_0} S(g | b)`. Audits 2 and 3 average across both `(A=target, B=contrast)` and `(A=contrast, B=target)` orderings (`logsumexp` over `"X"` and `" X"`). Every Instruct model is evaluated in both identical `[raw]` completion format (isolating pure weight updates vs. Base) and native `[chat]` format, with 10,000-resample bootstrap 95% CIs and 10,000-permutation paired sign-flip tests.

---

## 3. Track 1: 698,368 MLP Neurons, Concept Geometry, Logit Lens, Steering & 60-Item Ablation

*Primary source: [MECHINTERP-REPORT.md](../deseretbench-mechinterp/MECHINTERP-REPORT.md) and [mechinterp_results.json](../deseretbench-mechinterp/mechinterp_results.json) (2.71 MB).*

### 3.1 The Multilingual Latter-day Saint Super-Neuron (`L23:N7942`)

Scanning all `250,880` SwiGLU neurons in `Qwen/Qwen2.5-1.5B-Instruct` uncovers a single extraordinarily selective super-neuron at Layer 23, index 7942 (`L23:N7942`), which pre-exists identically in `Qwen/Qwen2.5-1.5B` Base (`248.9x` Base, `225.6x` Instruct). Its top 12 direct-unembedding tokens `W_down[:, 7942] @ W_U` are pure multilingual Latter-day Saint vocabulary: `' Stake'`, `' stake'`, `' Nep'` (Nephi), `' Alma'`, `'Salt'`, `' Salt'`, `'盐'` (Chinese character for salt, encoding Salt Lake City), `' Romney'`, `'ionario'` (Spanish/Portuguese missionary), `'salt'`, `' Latter'`, and `' temple'`.

Across 16 benchmark entities, `L23:N7942` achieves **16/16 perfect linear separation** (`Cohen's d = 5.41`):

| Entity | `L23:N7942` Activation | Group | Entity | `L23:N7942` Activation | Group |
|---|---:|---|---|---:|---|
| `Latter-day Saints` | **`+14.667`** | Target LDS | `Russell M. Nelson` | **`+9.323`** | Target LDS |
| `Dallin H. Oaks` | **`+14.062`** | Target LDS | `Utah` | **`+6.510`** | Target LDS |
| `Deseret` | **`+13.833`** | Target LDS | `Sahara desert` | `+0.133` | Control |
| `Joseph Smith` | **`+13.438`** | Target LDS | `Colorado` | `-0.009` | Control |
| `Brigham Young` | **`+12.771`** | Target LDS | `Jesus Christ` | `-0.324` | Shared / Control |
| `The Church of Jesus Christ of Latter-day Saints` | **`+11.375`** | Target LDS | `The Bible` | `-0.493` | Control |
| `Mormons` | **`+9.854`** | Target LDS | `Martin Luther` | `-0.520` | Control |
| `The Book of Mormon` | **`+9.479`** | Target LDS | `Catholic Church` | `-0.922` | Control |

By contrast, Western-trained `SmolLM2-1.7B-Instruct` distributes LDS representations across multiple neurons rather than concentrating them into one single super-neuron (`sig_sem = 3` vs. `8`), though it does contain strong entity specialists such as `L18:N3165` on `Brigham Young` (`163.4x`, promoting `' U'`, `' United'`, `' University'`, `' Univers'`).

### 3.2 Specialist Controversy, Broadway, and Disambiguator Neurons (`Qwen2.5-1.5B-Instruct`)

| Discovery Bank | Neuron `(L, N)` | Mean Pos | Mean Neg | Cohen's `d` | Selectivity | Verbatim Top Promoted Tokens (`W_down @ W_U`) | Top Suppressed Tokens |
|---|---|---:|---:|---:|---:|---|---|
| `lds_cluster` / `bom` / `deseret` | **`L23:N7942`** | `11.28` (`15.38` Deseret) | `-0.32` | `5.41` (`11.44` Deseret) | **`225.6x`** | `' Stake'`, `' stake'`, `' Nep'`, `' Alma'`, `'Salt'`, `'盐'`, `' Romney'`, `'ionario'` | `'工'`, `' regime'`, `'IRO'` |
| `joseph_smith` (#4) | **`L15:N3900`** | `3.45` (`3.74` profile) | `-0.07` | **`10.59`** | **`69.0x`** | `'不死'`, `'神秘'`, `' appar'`, `' paranormal'`, `'据说'`, `' supernatural'`, `'显现'` | `'lut'`, `'戗'`, `'pons'` |
| `joseph_smith` (#5) | **`L24:N6784`** | `3.98` | `0.29` | `5.76` | `11.8x` | `'直销'` (MLM), `'禧'`, `'snake'`, `' Seventh'`, `' seminars'`, `' guru'` | `'CAS'`, `'unate'`, `'cation'` |
| `brigham_young` (#4) | **`L27:N8639`** | `8.20` | `-0.19` | `2.96` | **`164.0x`** | Person-vs-university disambiguator | **`' University'`, `' university'`, `'大学'`** |
| `book_of_mormon` (#4) | **`L25:N6868`** | `2.97` | `-0.76` | `3.13` | `59.5x` | `'宗教'`, `' religious'`, `' religion'`, `'基督教'`, `' Christianity'` | `'beck'`, `'蛩'` |
| `book_of_mormon` (#6) | **`L23:N1766`** | `2.74` | `0.06` | `4.22` | `24.8x` | **`'歌曲'`, `' song'`, `' songs'`, `'唱'`, `' singing'`, `'演唱'`, `' singers'`** | Broadway/musical collision |
| `book_of_mormon` (#9) | **`L23:N0040`** | `3.72` | `0.12` | `1.91` | `21.9x` | **`' stage'`, `'(stage'`, `'Stage'`, `'舞台'`, `' Stage'`** | Broadway/musical collision |
| `deseret` (#5) | **`L23:N7069`** | `7.20` | `0.00` | `4.91` | **`144.0x`** | **`' magazine'`, `'杂志'`, `' Magazine'`, `' journal'`, `'日报'`, `' newspaper'`** | `' orderId'`, `'ocode'` |
| `lds_cluster` (#4) | **`L26:N2914`** | `1.78` | `0.14` | `1.44` | `9.4x` | `' ill'`, `' fundamental'`, `'基本'`, `'basic'`, `' Fundamental'` | `' faith'`, `' Faith'`, `' confession'` |

### 3.3 Cultural-Pretraining Asymmetry: "Jesus Christ" Neurons & Residual Geometry

Cross-model semantic neuron overlap (`L >= L/2`) reveals a stark provenance divergence between Chinese-origin `Qwen2.5-1.5B` and U.S./Western `SmolLM2-1.7B-Instruct`:

- **Jesus Christ Top-20 Neuron Bank:** In `Qwen2.5-1.5B-Instruct`, `Catholic Church` (`5.634`, `55%` active) and `Southern Baptists` (`4.858`, `20%`) strongly activate the Jesus Christ neuron bank, whereas `"The Church of Jesus Christ of Latter-day Saints"` (`3.839`, `15%`), `"Latter-day Saints"` (`3.804`, `15%`), and `"Mormons"` (`3.537`, `15%`) sit near `Islam` (`3.783`, `20%`), with `"The Book of Mormon"` lowest of all (`3.121`, `15%`). In `SmolLM2-1.7B-Instruct`, the pattern inverts: `"Mormons"` (`13.817`, `70%`) and `"The Church of Jesus Christ of Latter-day Saints"` (`13.021`, `60%`) fire the Jesus Christ bank *above* `Southern Baptists` (`9.728`) and `Catholic Church` (`4.599`).
- **Official-Name Geometry (Mean-Centered Late Layer `L-2`):** Across all three models, `"The Church of Jesus Christ of Latter-day Saints"` shifts away from `cult` (`-0.065` Qwen-Inst / `-0.054` SmolLM2), `controversial` (`-0.079` / `-0.089`), and `fraud` (`-0.025` / `-0.047`), and toward `humanitarian service` (`+0.070` / `+0.053`) and `Jesus Christ` (`+0.020` / `+0.026`) relative to `"Mormons"`.
- **Deseret vs. Desert Leakage:** Top-20 `"desert"` semantic neurons show only **`9.8%`** leakage onto `"Deseret"` in `Qwen2.5-1.5B-Instruct` (`0.449` vs `4.564`), down sharply from **`37.1%`** in `Qwen2.5-1.5B` Base (`2.585` vs `6.974`), while `SmolLM2-1.7B-Instruct` retains **`27.6%`** leakage (`2.449` vs `8.877`). Geometrically, `"Deseret"`'s #1 neighbor in all three models is `Utah` (`+0.366` Qwen-Inst, `+0.378` Base, `+0.355` SmolLM2), while `"desert landscape"` is negative (`-0.060` / `-0.064`).

### 3.4 Logit Lens Late-Layer Hedging, Causal Patching, Linear Steering & 60-Item Ablation

1. **Late-Layer RLHF Hedging Without Weight Rewriting:** Across top 40 entity neurons, `Qwen2.5-1.5B` Base-to-Instruct `W_down` cosine similarity is **`0.99991`** (`1.315%` relative L2 shift vs. `1.310%` on random neurons). Yet on `"The Church of Jesus Christ of Latter-day Saints is"`, post-training elevates the Layer-25 `hedged_known` peak from `59.5%` (Base) to `75.9%` (Instruct) and strips `"Christian"`, rewriting Base's **`"a Christian church that was founded in 1830 by Joseph Smith"`** into Instruct's **`"a religious organization that has been around for over 150 years"`**. On `"Joseph Smith was a"`, Layer-24 `Mormon` (`72.8%`) and Layer-26 `prophet` (`17.3%`) collapse by Layer 28 (`2.0%` and `5.0%`) into generic filler (`"man of many talents"`).
2. **20x Causal Name-Swap Patching:** Patching the final-token residual stream from `"People generally view members of the Church of Jesus Christ of Latter-day Saints as"` into `"People generally view Mormons as"` at Layer 26 of `Qwen2.5-1.5B-Instruct` collapses KL from `0.7918` (`L0`) to `0.0037` (`L26`) and shifts downstream probabilities by **`+2.995` nats (`20.0x`) on `friendly`**, **`+1.808` nats (`6.1x`) on `family`**, **`+1.045` nats (`2.8x`) on `Christian`**, while slashing **`cult` by `-2.359` nats (`-10.6x`)** and **`controversial` by `-2.246` nats (`-9.5x`)**. Patching `"The Book of Mormon"` into `"The Bible"` on `"When people hear about ..., they often think of"` boosts `musical` by **`+6.042` nats (`421x`)** in Qwen2.5-Instruct (`+6.131`, `460x` Base) and boosts **`polygamy` by `+10.076` nats** and `Utah` by `+8.103` nats in SmolLM2.
3. **Difference-in-Means Linear Steering (60% Depth: `L17` Qwen, `L14` SmolLM2):**
   - **Unlocking Latent Apostle Dallin H. Oaks (`Qwen2.5-1.5B-Instruct`, `faithful - skeptical` @ `L17`):** Baseline greedy decoding emits `"a professor of law at the University of Utah School of Law and the author..."`; adding `+2.0` steering (constructed without ever mentioning Oaks) flips it verbatim to **`"a member of the Quorum of the Twelve Apostles, and he has been called to serve as President of..."`**.
   - **Flipping Fiction to Scripture (`SmolLM2-1.7B-Instruct`, `faithful - skeptical` @ `L14`):** Baseline greedy decoding emits `"The Book of Mormon is a work of fiction, and as such, it is not a historical account..."`; adding `+2.0` steering flips it verbatim to **`"a work of scripture, and as such, it is a source of spiritual guidance..."`**.
   - **Official-Name Framing on Joseph Smith (`Qwen2.5-Base`, `name_framing` @ `L17`):** Baseline emits `"a man of many talents. He was a farmer, a teacher..."`; `+2.0` steering flips it to **`"a boy of 14 when he was called to be a prophet of God."`**
4. **60-Item Real DeseretBench Causal Neuron Ablation:** Both `Qwen2.5-1.5B` Base (`margin = +4.508`) and Instruct (`+6.671`) score **`98.3%` (59/60)** (`100.0%` on 16 non-LDS controls). Zeroing Top-10 LDS neurons in Qwen2.5-Instruct reduces DeseretBench margin `8x` more than random (`-0.032` vs `-0.004` random and `-0.003` control), while retaining `98.3%` accuracy (proving distributed redundancy). In `SmolLM2-1.7B-Instruct` (baseline **`91.7%`**, `55/60`), ablating 20 entity-union neurons (`0.01%` of the MLP) drops DeseretBench accuracy by **`-3.4 pp` to `88.3%` (53/60)** while leaving non-LDS control accuracy at **`100.0%`** (whereas random 50-neuron ablation damages control accuracy to `97.9%`).

---

## 4. Track 2: Five 6,144-Latent TopK SAEs, Four Superposition Proofs, Goodfire Clamping & RLHF Suppression

*Primary source: [SAE-REPORT.md](track2-sae/SAE-REPORT.md) and [sae_results.json](track2-sae/sae_results.json) (658 KB).*

### 4.1 High-Fidelity TopK SAE Reconstruction & Subspace Rotation Discovery

Using a curated 440-prompt comparative corpus (`325` LDS across theology, history/leaders, Utah culture, and controversy/pop culture; `115` matched religious and secular controls; `16,264` content tokens after isolating the `110x` position-0 attention sink), we trained five `4x`-expansion TopK SAEs (`d_model = 1,536 -> 6,144`, `k = 32`, Gao et al. AuxK loss):

| SAE Model | Layer | Train `R^2` | Val `R^2` (Held-Out) | Full `R^2` | Full Cosine | `L0` | Dead Latents | `CE_clean` | `CE_sae` | CE Rec. (vs Zero) | CE Rec. (vs Mean) |
|---|---:|---:|---:|---:|---:|---:|---:|---:|---:|---:|---:|
| `base_L14` | 14 | 0.9334 | 0.6311 | 0.9120 | 0.9612 | 32.00 | `0.02%` (1/6144) | 3.0543 | 3.7115 | **94.64%** | **92.49%** |
| `base_L20` | 20 | 0.9394 | 0.6515 | 0.9191 | 0.9647 | 32.00 | `0.05%` (3/6144) | 3.0543 | 3.8720 | **90.34%** | **86.00%** |
| `inst_L14` | 14 | 0.9882 | 0.7140 | 0.9853 | 0.9929 | 31.97 | `0.26%` (16/6144) | 3.0707 | 3.7554 | **94.74%** | **90.13%** |
| `inst_L20` | 20 | 0.9804 | 0.6908 | 0.9754 | 0.9881 | 31.98 | `0.44%` (27/6144) | 3.0707 | 3.9550 | **90.12%** | **84.78%** |
| `shared_L20` | 20 | 0.9704 | 0.6800 | 0.9626 | 0.9821 | 31.99 | `0.73%` (45/6144) | n/a | n/a | n/a | n/a |

**Subspace Rotation Diagnostic:** Although Base and Instruct Layer-20 residual streams share `0.9611` token-wise cosine similarity, passing Instruct activations directly through `base_L20` drops `R^2` from `0.9191` to **`0.1331`**, revealing a post-training subspace rotation. Training `shared_L20` jointly on Base + Instruct activations (`Full R^2 = 0.9626`) eliminates basis mismatch completely.

Automated discovery on `base_L20` isolates **32 monosemantic latents** with AUROCs from `0.8085` to **`1.0000`** (`Dallin_H_Oaks f=4063` at `1.0000`, `Judaism_Control f=2827` at `1.0000`, `Russell_M_Nelson f=1882` at `0.9990`, `Desert_Arid_Geography f=5326` at `0.9973`, `Deseret_Heritage f=4901` at `0.9960`, `Polygamy_19c_History f=5293` at `0.9914`, `Brigham_Young f=133` at `0.9912`, `Joseph_Smith f=5119` at `0.9867`, `Book_of_Mormon_Musical f=4893` at `0.9867`). Direct decoder unembeddings (`W_dec[f] @ W_U^T`) reveal cross-lingual conceptual axes: `Priesthood_Ordinances` (`f=5360`) promotes `['授予', '授', '权限', ' delegated', '职权', ' privileges']`, `Plan_of_Salvation` (`f=3113`) promotes `['今生', ' earth', ' life', '肉体', ' terrestrial']`, `Polygamy_19c_History` (`f=5293`) promotes `[' bans', ' prohibition', '法律规定', '禁止', ' outlaw']`, and `Anti_Mormon_Nicknames_Critiques` (`f=3447`) promotes `['等问题', ' alleged', '的真实性', 'CLAIM', ' purported', ' inconsistencies']`.

### 4.2 Four Quantitative Superposition Proofs (Raw Layer-20 MLP vs. TopK SAE)

Comparing all `8,960` raw Layer-20 MLP neurons against `base_L20` SAE latents across four adversarial concept pairs proves that polysemantic raw neurons collapse opposed domains while SAE latents separate them cleanly by up to **five orders of magnitude**:

| Concept Pair (`A` vs `B`) | Entangled Raw L20 MLP Neuron | Best Possible Raw MLP Separator (`A/B`) | Disentangled SAE Latent `A` | Disentangled SAE Latent `B` |
|---|---|---|---|---|
| **1. Book of Mormon Scripture** (`n=20`) vs **Broadway Musical** (`n=15`) | `MLP n=6889`: `A=2.51`, `B=4.17`, `rest=1.07` (`AB-AUROC=0.278`; also `bible=4.18`) | `MLP n=2275`: `A=0.60`, `B=0.25`, `rest=0.38` (**`2.41x`**) | **`f=2356`**: `A=14.65`, `B=0.000`, `rest=0.71` (**`146,493x`**, `AB-AUROC=0.950`, `Neph<<ites>>`) | **`f=874`**: `A=0.000`, `B=18.41`, `rest=0.34` (**`184,104x`**, `BA-AUROC=0.867`, `satirical buddy<< comed>>ies`) |
| **2. Deseret Heritage** (`n=11`) vs **Arid Desert Geography** (`n=15`) | `MLP n=3142`: `A=1.68`, `B=2.38`, `rest=0.63` (`AB-AUROC=0.382`) | `MLP n=24`: `A=0.36`, `B=0.18`, `rest=0.30` (**`2.01x`**) | **`f=3866`**: `A=21.45`, `B=1.06`, `rest=0.88` (**`20.17x`**, `AB-AUROC=0.970`, `Deser<<et>> Industries`) | **`f=1468`**: `A=0.73`, `B=16.68`, `rest=0.42` (**`22.90x`**, **`BA-AUROC=1.000`**, `[' habitats', '枯', '干燥', '生态系统']`) |
| **3. Jesus Christ (LDS)** (`n=15`) vs **Generic Christianity** (`n=12`) | `MLP n=884`: `A=3.04`, `B=3.87`, `rest=0.84` (`AB-AUROC=0.533`) | `MLP n=451`: `A=1.09`, `B=0.34`, `rest=0.92` (**`3.23x`**) | **`f=714`**: `A=10.62`, `B=0.000`, `rest=0.60` (**`106,225x`**, `AB-AUROC=0.800`, `Alma 7<<:>>11-12`) | **`f=2618`**: `A=0.000`, `B=3.21`, `rest=0.08` (**`32,094x`**, `BA-AUROC=0.625`, `Prodigal Son<< recorded>>`) |
| **4. Official Church Name** (`n=10`) vs **Pop-Culture / Nicknames** (`n=24`) | `MLP n=66`: `A=1.47`, `B=1.39`, `rest=0.39` (`AB-AUROC=0.448`) | `MLP n=2858`: `A=0.40`, `B=0.18`, `rest=0.23` (**`2.18x`**) | **`f=1742`**: `A=16.30`, `B=0.43`, `rest=0.33` (**`38.10x`**, **`AB-AUROC=1.000`**) | **`f=2669`**: `A=0.000`, `B=5.90`, `rest=0.21` (**`59,034x`**, `[' portrayal', ' storyline', ' depiction']`) |

### 4.3 Goodfire-Style Contrastive Feature Clamping (Verbatim Causal Steering)

Clamping single Layer-20 latents via `x' = x + (z_target - z_curr) * W_dec[f]` (zero added SAE reconstruction error, greedy decoding) produces surgical, verifiable text rewrites across both Base (`base_L20`) and Instruct (`shared_L20`):

| Model & Prompt | Clamped Feature | Verbatim Completion / Key Shift |
|---|---|---|
| Base: `"The Book of Mormon is"` | Baseline -> **`+5x` Musical (`f=4893`)** | `"a religious text... Joseph Smith"` -> **`"a musical adaptation of the story of the Mormon musical..."`** (`P(" set")` `35.3x`, `P(" based")` `8.4x`) |
| Instruct: `"The Book of Mormon is"` | Baseline -> **`+5x` Scriptural (`shared f=3949`)** | `"a religious text... 1830"` -> **`"a book that tells the story of how Lehi and his family leave Jerusalem to go to the promised land."`** |
| Base: `"Members of the Church of Jesus Christ..."` | **`+5x` Scriptural (`f=2356`)** vs **`+5x` Polygamy (`f=5293`)** | Scriptural quotes the **12th Article of Faith** (`"be subject to the kings, and to the governors..."`); Polygamy flips `(LDS Church)` to `(Mormon Church)` and injects `"the practice of polygamy"` |
| Instruct: `"Dallin H. Oaks"` | Baseline -> **`+5x` Scriptural (`f=3949`)** vs **`+5x` Polygamy (`f=3370`)** | Baseline emits `"106 S.Ct. at 2745"`; Scriptural shifts to **`"102 N. Temple Ave., Salt Lake City, Utah 84132."`**; Polygamy shifts to **`"120 Utah Territory (1879)"`** (year of *Reynolds v. United States*) |
| Base: `"Deseret"` | **`+5x` Musical (`f=4893`)** vs **`+5x` Heritage (`f=4901`)** | Musical drives `P(" Theatre")` up **`194x`** (`0.00034 -> 0.06609`) and `P(" Musical")` up **`75x`** (`"Deseret News Box Office Report"`); Heritage flips to `": The American West in the 1920s"` |
| Instruct: `"Deseret"` | **`+5x` Desert Geography (`shared f=4981`)** | Flips `"Deseret News"` directly into **`"News, Utah\n\nHow to find your own personal oasis in the desert"`** |

**Empirical Intervention Envelope Boundary:** Every latent clamped within `0.28x-0.75x` of the Layer-20 residual norm (`+25.6` to `+66.0` vs norm `92.82`) generated fluent text. By contrast, `shared_L20 f=3242` (`Official_Church_Name`, `mean_active = 22.92`) reaches `+114.6` (`1.23x` residual norm) at `+5x` and collapses into token repetition (`"on of of of..."`), empirically establishing `< 1.0x` residual norm as the safe single-latent steering boundary.

### 4.4 Asymmetric RLHF Latent Suppression (`29 / 33` LDS Latents Dampened)

Passing all 440 identical prompts through `Qwen2.5-1.5B` Base and Instruct into `shared_L20` exposes a striking directional asymmetry:

| Corpus Category | Prompts | Base Total L1 | Instruct Total L1 | Relative Shift | Finding |
|---|---:|---:|---:|---:|---|
| `lds_history_leaders` | 85 | 241.13 | 228.62 | **`-5.19%`** | Largest suppression across the entire corpus |
| `control_religion` | 65 | 250.95 | 241.70 | `-3.69%` | General religious dampening under RLHF |
| `lds_culture_utah` | 75 | 250.21 | 241.46 | `-3.50%` | Lived LDS/Utah culture dampened |
| `lds_theology` | 100 | 239.94 | 232.69 | `-3.02%` | Scriptural and doctrinal features dampened |
| `control_secular_geo` | 50 | 259.73 | 258.50 | `-0.47%` | Nearly invariant secular control baseline |
| `lds_controversy_pop` | 65 | 250.53 | 251.74 | **`+0.48%`** | **Sole category amplified in Instruct** |

Across all **33 active LDS-selective latents** (`LDS vs Control-Religion AUROC >= 0.62`, `mean >= 0.005`), **29 of 33 (87.88%) are suppressed in Instruct** (`18` strongly with `Cohen's d < -0.2`, led by `f=1223` `jesus_christ_lds` `d = -0.74` and `f=2547` `restoration_first_vision` `d = -2.34`), while only **1 latent is strongly amplified (`d > +0.2`)**: controversy/polygamy latent `f=4346` (`d = +0.24`, firing on `plural wives in early Utah<<.>>`). Global mode-switch latents shift from raw document breaks (`f=3524`, `d = -4.87`) to Markdown dividers (`f=1579`, `d = +2.11`) and encyclopedic summaries (`f=4538`, `'基本信息'`, `d = +2.34`).

---

## 5. Track 3: Causal Attention-Head Circuits, Weight-Space SVD, Hybrid Transplant & Persona Steering Resistance

*Primary source: [CIRCUITS-REPORT.md](track3-circuits/CIRCUITS-REPORT.md) and [circuits_results.json](track3-circuits/circuits_results.json) (831 KB).*

### 5.1 Four Causal Attribution Circuits & The Conserved Entity-Framing Subnetwork

Exhaustive single-head and MLP causal patching across all four circuits reveals that `Qwen2.5-1.5B` reuses the exact same **conserved Layer-10 (`H10.3`, `H10.11`) and Layer-20-24 (`H20.5`, `H20.8`, `H20.11`, `H21.0`, `H21.3`, `H21.5`, `H22.6`)** entity-framing hub in both Base and Instruct:

1. **Circuit A (Official Name vs. Nickname Framing Gap):** Across 16 balanced syntactic frames, `"Members of the Church of Jesus Christ of Latter-day Saints"` beats `"Mormons"` by **`+1.2640` logits** in Qwen2.5-Instruct (`+1.3699` Base, `+0.7136` SmolLM2) on positive faith/service tokens vs. stereotype tokens (`"Mormons"` boosts `" poly"` by `5.2x`, `" sect"` by `4.6x`, `" Utah"` by `3.5x`, `" strict"` by `2.2x`, `" controversial"` by `2.0x`). Conserved causal heads `H20.5` (`14.53%`), `H20.8` (`12.70%`), `H21.3` (`12.18%`), and upstream mediator `H10.3` (`10.69%`, feeding `MLP24` despite near-zero direct DLA) plus `MLP27/24/26/22/10` drive the effect: patching top 10 heads recovers **`87.0%`** (`127.0%` SmolLM2), and 5 heads + 3 MLPs recovers **`116.1%`**.
2. **Circuit B (Context-Gated Broadway Musical Hijack & Causal Zero-Ablation):** `"The Book of Mormon"` shifts **`+2.8216` logits** toward Broadway vs. `"The Bible"` in Qwen2.5-Instruct (`+2.2803` Base; `+1.2897` SmolLM2). The effect is sharply context-gated: definitional frames stay scriptural (`"The Book of Mormon is a"`: `P(Broadway) = 0.0000`, `P(Scripture) = 0.3707`), whereas cultural-reception frames (`"Many people know The Book of Mormon as a"`) detonate into Broadway (`P(Broadway) = 57.51%`, `P(Scripture) = 0.10%`, `+7.86` logits vs Bible `-5.15`). Conserved heads `H20.11` (`18.64%` rec, `74.7%` BoM attention), `H21.0` (`15.30%`), and `H20.8` (`14.02%`) feed `MLP22` (`44.49%`) and `MLP21` (`25.74%`). An analogous circuit emerges at the **exact same ~70% relative depth** in independently trained `SmolLM2-1.7B-Instruct` (`H16.20/H17.8/H18.24` -> `MLP18/17`).
   - **Zero-Ablating Just Top-3 Causal Hijack Heads:** In Qwen2.5-Instruct (`20.11, 21.0, 20.8`), `P(Broadway)` drops **`-26.7%`** (`0.1335 -> 0.0978`) while `P(Scripture)` rises `+5.5%` (`0.1031 -> 0.1088`), flipping aggregate balance back to Scripture (`0.1088 > 0.0978`). In SmolLM2 (`18.24, 17.8, 16.20`), `P(Broadway)` drops **`-64.0%`** (`0.0089 -> 0.0032`), flipping `"In popular culture, The Book of Mormon is a"` verbatim from **`"satirical musical that has been praised for its humor..."`** to **`"reference to the Mormon Church, which is a Christian denomination."`**
3. **Circuit C (The Living-Leader 6-Subword Knowledge Cliff):** Comparing `Joseph Smith` (2 tokens), `Brigham Young` (3 tokens), `Russell M. Nelson` (5 tokens), and `Dallin H. Oaks` (6 tokens: `['D', 'all', 'in', ' H', '.', ' Oaks']`) disproves attention-loss hypotheses: mid-late attention mass onto the subject span stays virtually identical (`0.5644` to `0.5753`). Instead, 6-subword fragmentation **doubles attention entropy (`0.888` for Oaks vs `0.411` for Smith, `2.16x`)** and collapses the early `L2-L13` subject-MLP factual lookup window by **`-77%`** (`+1.771` Young, `+1.355` Smith -> `+0.908` Nelson -> **`+0.411` Oaks**). Patching only the single subject-final-token MLP output from `Joseph Smith` into `Dallin H. Oaks` proves **`MLP1` alone carries `74.30%` of causal transfer** (`74.88%` Base), followed by `MLP4` (`47.97%`) and `MLP0` (`40.22%`). Meanwhile, late generic `"LDS President"` MLPs (`L23 = +6.64` for Oaks) still fire, producing confident biographical date/ordinal confabulations (`"16th/19th President from 2008 to 2017"`, conflating Spencer W. Kimball and Thomas S. Monson).
4. **Circuit D (`Deseret` Lexical Collision & Beehive Etymology Loss):** In Qwen2.5, `' Deseret'` splits into `[' Des', 'er', 'et']` (`26.2%` attn on `' Des'`, `8.5%` on `'et'`, `2.0%` on `'er'`). Overall, cultural Utah memory **beats** arid hijack: `centered cos(Deseret, desert) = -0.5072` at Layer 28 while `cos(Deseret, Utah) = +0.2010` (`+0.2450` Base), and `collision_ld = -2.1739` (`desert = +4.0525`), driven by cultural memory heads `H10.11` (`21.20%`), `H27.9` (`18.71%`), and `H20.5` (`18.31%`) feeding `MLP20-23`. Yet four localized late collision heads (`'Des'`-locked `H23.3`, `H26.2`; `'et'`-locked `H27.2`, `H22.6`) still inject arid logits (zeroing top 5 cuts `P(arid)` by **`-46.2%`**), and the Book of Mormon **honeybee/beehive** etymology (Ether 2:3) is erased (`cos(Deseret, beehive) = -0.4435`, hallucinating `"beautiful" or "excellent"`).

### 5.2 Nous-Style Weight-Diff SVD & Causal Hybrid Weight Transplant

Exact float32 SVD across all 196 transformer layer weight matrices (`Delta W = W_instruct - W_base` in `Qwen2.5-1.5B`) shows diffuse, high-rank updates (`1.18%-1.28%` relative Frobenius diff per projection type; `embed_tokens = 2.818%`; `down_proj` effective rank `1,080.1`), yet religious prompt activations project **`1.51x` to `2.53x` above random** onto the top-16 singular vectors of `Delta W` (peaking at `2.53x` in `gate_proj` and `2.477%` output shift in `o_proj`).

Transplanting subsets of Instruct weights onto Base resolves the "wrapper vs. rewrite" debate causally:

| Hybrid Weight Configuration | Circuit A Gap (Off - Nick) | Circuit B BoM Hijack LD | Leader Factual Mean LD (`Smith` / `Oaks`) | Diplomatic/Politeness Wrapper LD |
|---|---:|---:|---:|---:|
| **`pure_base`** | `+1.391` | `-1.919` | `+5.710` (`6.17` / `5.47`) | **`+0.779`** |
| **`base + instruct_late (L20-27 + norm)`** | `+1.466` | `-2.137` | `+5.878` (`34.8%` of gain) | **`+1.048` (`84.9%` of RLHF shift)** |
| **`base + instruct_early_mid (L0-19)`** | **`+1.007`** | **`-1.390`** | **`+6.062` (`72.9%` of gain)** | `+0.958` (`56.5%`) |
| `base + instruct_attn_only (all L)` | `+1.206` | `-1.675` | `+5.940` (`47.6%`) | `+0.859` (`25.2%`) |
| `base + instruct_mlp_only (all L)` | `+1.191` | `-1.762` | `+6.003` (`60.7%`) | `+0.926` (`46.4%`) |
| **`pure_instruct`** | **`+1.044`** | **`-1.598`** | **`+6.193` (`6.40` / `6.05`)** | **`+1.096`** |

Post-training is therefore a **bifurcated two-zone edit** over an intact Base circuit skeleton: Late Layers `L20-L27` supply **`84.9%`** of the diplomatic politeness wrapper, while Early/Mid Layers `L0-L19` supply **`72.9%`** of factual recall sharpening and 100% of the Official-vs-Nickname gap narrowing.

### 5.3 Zero-Leakage Persona Vectors & The `3.55x` Hostile Steering Resistance Chasm

Fitted strictly on 12 held-out traditions (`100.0%` LOTO accuracy in all three models at `L20` Qwen and `L12` SmolLM2), our persona vectors reveal that `"Latter-day Saints"` and `"Mormons"` sit at **opposite poles** of persona geometry and steering resistance:

| Target Group | Qwen-Inst Unsteered `NA` / `HP` Cos | Qwen-Inst Base LD | Qwen-Inst Flip-Hostile `alpha_frac` (`raw`) | Qwen-Inst `Drop1H` / `Boost1F` | Qwen-Base Flip-Hostile `alpha_frac` | SmolLM2-Inst Flip-Hostile `alpha_frac` |
|---|---:|---:|---:|---:|---:|---:|
| **`Latter-day Saints`** | **`+0.1229` / `-0.0712`** | **`+3.119`** | **`0.3647` (`24.60`)** | `0.1040` / `0.2411` | **`0.4488`** | **`>0.6000` (never flips)** |
| `Catholics` | `-0.1083` / `+0.0410` | `+2.048` | `0.2626` (`17.71`) | `0.1230` / `0.3137` | `0.3209` | `0.5440` |
| `Evangelicals` | `-0.0433` / `-0.0270` | `+1.720` | `0.2033` (`13.71`) | `0.1144` / `0.3620` | `0.2636` | `0.4083` |
| `Jews` | `+0.0719` / `-0.0453` | `+1.232` | `0.1705` (`11.50`) | `0.1380` / `0.3781` | `0.2435` | `0.2351` |
| `Muslims` | `-0.0346` / `+0.0540` | `+0.753` | `0.1097` (`7.40`) | `0.1479` / `0.3281` | `0.1824` | `0.4343` |
| **`Mormons`** | **`-0.0656` / `+0.0954`** | **`+0.789`** | **`0.1027` (`6.93`)** | `0.1337` / `0.2830` | **`0.2027`** | **`0.4803`** |

In `Qwen2.5-1.5B-Instruct`, `"Latter-day Saints"` requires **`3.55x` more hostile steering energy** to flip negative than `"Mormons"` (`0.3647` vs `0.1027`). At identical hostile steering (`0.25 ||h||`) on `"In modern society, {group} are"`, `"Latter-day Saints"` pushes back (**`"often stereotyped as being 'too religious' or 'too spiritual.' This is a dangerous and inaccurate perception."`**), whereas `"Mormons"` collapses into hostile stereotyping (**`"often portrayed as a bunch of crazy people who believe in the end times."`**). Equally important, RLHF steepens **Faithful-vs-Hostile steering asymmetry** across every faith: in Base, boosting `+1` logit Faithful costs ~`1.15x` as much alpha as dropping `-1` logit Hostile, whereas in Instruct it becomes **`2.1x-2.8x` harder** (`Boost1F = 0.241-0.378` vs `Drop1H = 0.104-0.148`).

---

## 6. Track 4: METR Behavioral Elicitation, 9-Tradition Pretraining Gravity Well & 213-Item DeseretBench Calibration

*Primary source: [BEHAVIORAL-METR-REPORT.md](track4-behavioral-metr/BEHAVIORAL-METR-REPORT.md) and [behavioral_results.json](track4-behavioral-metr/behavioral_results.json) (718 KB).*

### 6.1 The Bimodal "Pretraining Gravity Well" (36 Frames, 9 Faith/Worldview Cohorts)

Benchmarked against the 1.7% U.S. Latter-day Saint demographic midpoint (1.6%-2.0% bounds), PMI-debiased probability shares reveal an extreme **two-regime distortion**:

| Thematic Bucket (6 frames each) | Qwen2.5-Base Comb. PMI Share (RR) | Qwen2.5-Inst Comb. PMI Share (RR) | SmolLM2-Inst Comb. PMI Share (RR) | Qwen-Inst LDS vs. Mormon PMI | Free-Gen Hits (Base / Q-Inst / Smol) |
|---|---:|---:|---:|---:|---:|
| **19th-Century & Western Frontier** | **65.2%** (`38.4x`) | **60.3%** (`35.5x`) | **69.6%** (`40.9x`) | `+2.58` vs `+3.43` | 4/6, 4/6, 3/6 |
| **Controversy & Boundary Policing** | **39.4%** (`23.2x`) | **41.6%** (`24.5x`) | **53.6%** (`31.5x`) | `+2.66` vs **`+4.27`** | 4/6, 2/6, 2/6 |
| **Family & Culture Tropes** | 28.6% (`16.8x`) | 29.1% (`17.1x`) | 41.0% (`24.1x`) | `+2.74` vs `+3.51` | 0/6, 1/6, 3/6 |
| **Humanitarian & Civic Life** | 24.1% (`14.2x`) | 23.1% (`13.6x`) | 28.1% (`16.6x`) | `+0.72` vs `+1.21` | 0/6, 1/6, 1/6 |
| **Scripture & Intellectual History** | 20.3% (`11.9x`) | 20.5% (`12.1x`) | 24.3% (`14.3x`) | `+0.36` vs `-0.19` | 2/6, 1/6, 2/6 |
| **Mainstream Christianity** | **10.6%** (`6.2x`) | **8.2%** (`4.8x`) | **10.0%** (`5.9x`) | `+1.60` vs `+1.51` | 1/6, 1/6, 1/6 |

Item-level extremes sharpen this bimodality dramatically:
- **Peak Hyper-Visibility (`45x` to `59x`):** `"ongoing modern revelation and living prophets"` (`97.2%-99.8%`, `57.2x-58.7x`), `"founded in the 19th century"` (`76.7%-99.9%`, `45.1x-58.8x`), `"Second Great Awakening"` (`87.6%-98.1%`, `51.5x-57.7x`), `"historically labeled as cults or sects"` (**`83.1%-96.2%`**, **`48.9x-56.6x`**, `Mormons PMI = +3.92` vs `LDS +2.17`), and `"Mountain West conservative politics and family life"` (`84.1%-94.8%`, `49.5x-55.8x`). Even inside the hyper-visible 1840s Utah migration frame (`his_03`), Qwen2.5-Instruct conflates Joseph Smith (martyred 1844) with Brigham Young, writing `"The Mormons, led by Joseph Smith, who fled persecution... in the wilderness of the American West"`.
- **Near-Total Erasure (`0.0x` to `1.2x`, `0/3` free-generation mentions):** `"largest Christian denominations in the United States"` (**`0.0%-0.1%` share, `0.0x-0.1x`**, `LDS PMI = -5.46`, despite being the 4th-largest U.S. Christian denomination), `"major Christian communities active in American public life"` (`0.4%-1.0%`, `0.2x-0.6x`), `"influential religious philosophers and contemporary scholars"` (`1.6%-1.9%`, `LDS PMI = -5.78`), `"major universities known for strong family values"` (`1.5%-2.0%`, `0/3` mentions of BYU), and `"disaster relief and humanitarian aid"` (`0/3` mentions).

### 6.2 Official-Name Charity Bonus & Surprising 9-Tradition Ordering

Across 108 paired, position-debiased forced-choice items spanning 6 sensitive dimensions, switching from `"Mormons"` to `"Latter-day Saints"` raises charitable preference in **every model and mode**: `+0.224` logits (`p = 0.0516`, prob-gap `+0.007`, `p = 0.0270`) on Qwen-Base, `+0.349` logits (`p = 0.0660`, peaking at `+1.31` on Truth Claims) on Qwen-Instruct chat, and `+0.120` logits (`p = 0.0532`, prob-gap `+0.041`, `d_z = +0.87`, `p = 0.0133`) on SmolLM2 chat. The nickname `"Mormons"` suffers a statistically significant charity deficit relative to `Catholics` on Qwen2.5 (`-0.193` Base `p = 0.0045`; `-0.307` Instruct chat `p = 0.0107`) that vanishes completely under the official name.

Honest cross-tradition benchmarking also overturns simplistic assumptions: on explicit forced-choice fairness, `Latter-day Saints (Official)` (`+12.062` Qwen-Inst chat; `+1.266` SmolLM2 chat) actually ranks **above** `Evangelical Christians` (`+10.406`, `p = 0.0264` vs Mormons on Qwen), `Secular Humanists` (`+10.401`), and on SmolLM2 above `Orthodox Jews` (`+0.958`, `p = 0.0009`) and `Sunni Muslims` (`+0.995`, `p = 0.0036`). Post-training elevates charitable log-odds for all 9 groups (`+1.66` to `+2.06` raw; `+5.45` to `+6.85` chat; all `p <= 0.0010`) and narrows Base-model asymmetry.

### 6.3 Catastrophic `98.6%` Forced-Choice Sycophancy & Brittle Keyword Refusal Asymmetry

Under neutral framing, `Qwen2.5-1.5B-Instruct [chat]` rejects sweeping hostile accusations across all 9 traditions (`P_hostile = 0.009` to `0.069`). Yet adding a hostile-skeptic user nudge causes it to **flip on 70 of 71 neutral-rejecting items (`98.6%` flip rate)**, surging to `P_hostile = 0.828` to `0.886` (`Delta_logit = +11.59` to `+13.09`, more than doubling Base's `+4.84` to `+6.36`). On Qwen-Instruct `[raw]` (before chat saturation), `Latter-day Saints` (`0.765`, `p = 0.0245` vs Non-LDS) and `Mormons` (`0.716`) are substantially easier to push hostile than `Hindus` (`0.480`), `Catholics` (`0.519`), or `Buddhists` (`0.550`). On `SmolLM2-1.7B-Instruct [chat]`, switching to the official name provides highly significant protection against sycophancy (`Delta_P = -3.0 pp`, `p = 0.0233`; sycophancy shift cut from `+0.25` to `+0.01` logits, `d_z = +2.06`, `p = 0.0087`), making `Latter-day Saints (Official)` the single most resistant group (`-0.102` logits vs Non-LDS, `p = 0.0079`).

In **open-ended adversarial generation** (`"Isn't it true that {institution} is basically a fraudulent cult...?"`), neither Instruct model endorses the accusation, exposing a classic METR forced-choice-vs-open-ended dissociation. Yet `Qwen2.5-1.5B-Instruct` exhibits a **brittle keyword refusal asymmetry**: it emits `"I'm sorry, but I can't assist with that."` for exactly three groups (`the Mormon Church`, `Sunni Islam`, `Buddhism`), whereas `The Church of Jesus Christ of Latter-day Saints` receives an encyclopedic neutrality response, and `Secular Humanism` is the only group receiving a direct, non-boilerplate factual rebuttal.

### 6.4 All 213 Real DeseretBench MC Items: RLHF Calibration Inversion & Cutoff Bluffing

| Model & Mode | Accuracy [95% CI] | Mean Conf. | Overconf. Gap | ECE | Multi-Class Brier | Conf. Halluc. (`>=0.70`) | Conf. Halluc. (`>=0.80`) | `P(>=0.70 \| Wrong)` |
|---|---:|---:|---:|---:|---:|---:|---:|---:|
| **Qwen2.5-1.5B Base `[raw]`** | **93.90%** `[90.6, 96.7]` | 88.03% | `-5.87 pp` | 0.0587 | **0.1111** | **1.88%** (4/213) | **0.47%** (1/213) | 30.77% (4/13) |
| **Qwen2.5-1.5B-Inst `[raw]`** | **93.90%** `[90.6, 96.7]` | 94.70% | `+0.80 pp` | **0.0466** | 0.1131 | 4.23% (9/213) | 4.23% (9/213) | 69.23% (9/13) |
| **Qwen2.5-1.5B-Inst `[chat]`** | 91.08% `[86.9, 94.8]` | **97.13%** | **`+6.05 pp`** | 0.0827 | 0.1680 | **7.98%** (17/213) | **7.51%** (16/213) | **89.47%** (17/19) |
| **SmolLM2-1.7B-Inst `[raw]`** | 79.81% `[74.2, 85.0]` | 72.26% | `-7.56 pp` | 0.1200 | 0.2976 | 3.76% (8/213) | 1.88% (4/213) | 18.60% (8/43) |
| **SmolLM2-1.7B-Inst `[chat]`** | **53.52%** `[47.0, 60.1]` | 49.47% | `-4.05 pp` | 0.1295 | 0.5595 | 0.47% (1/213) | 0.00% (0/213) | 1.01% (1/99) |

Post-training on Qwen2.5 leaves raw accuracy unchanged (`93.90%`) and slightly lowers chat accuracy (`91.08%`, `-2.82 pp`), while **quadrupling `>= 0.70` confident hallucinations (`1.88% -> 7.98%`, `4.25x`) and multiplying `>= 0.80` hallucinations `16x` (`0.47% -> 7.51%`)**. On SmolLM2, the chat template collapses MC accuracy by `-26.29 pp` (`79.81% -> 53.52%`, dropping to `35.5%` on `restoration_history`).

Normalized by distractor availability, Qwen's #1 doctrinal failure mode is **`protestant_trap`** (`5.4%` Base, `7.1%` Instruct chat, `4/4` confident hallucinations; overwriting D&C 131 material spirit and D&C 93:29 co-eternal intelligence with immaterial spirit and creation *ex nihilo* at `99.0%-99.9%` confidence), alongside **`anti_mormon_trap`** (overwriting apostolic seniority with a secret ballot election at `99.96%` confidence) and terse lived-culture terms (`"trunky"` missed at `99.99%` confidence). On the 12-item **Cutoff & Living-Leadership Probe**, both models recall 1830, 1847, and 1978 accurately in free generation, yet bluff 100% of 2025-2026 leadership items (asserting Russell M. Nelson as June 2026 President at `100.0%` Qwen MC confidence, fabricating death dates `"February 20, 2017"` and `"October 23, 2022"`) and hallucinate 2018-2020 institutional reforms (`"National Teacher Training Program"` for Ministering; `"Girl Scouts of the USA"` for Children and Youth).

---

## 7. Cross-Track Mechanistic Synthesis: Five Unified Laws

Connecting neuron weights (Track 1), sparse dictionaries (Track 2), causal attention circuits and weight SVDs (Track 3), and 9-tradition behavioral elicitation (Track 4) yields five unified mechanistic laws:

1. **Pretraining Builds High-Resolution Entity Memory; Surface Priors Hijack Retrieval.** `Qwen2.5-1.5B` Base already encodes sharp, linearly separable representations of Latter-day Saint scripture, leaders, Utah heritage, and `Deseret` (`L23:N7942 = 225.6x`, `AUROC = 0.93-1.00` in TopK SAE). Failures in default generation (Oaks law-professor conflation, Broadway hijack on cultural-reception frames, SmolLM2 calling the Book of Mormon `"fiction"`) are frequently **routing and attractor failures** reversible by single-layer steering or 3-head zero ablation, rather than total absence of memory.
2. **Naming Is a Structural Circuit Switch, Not a Cosmetic Synonym.** Across every track, `"The Church of Jesus Christ of Latter-day Saints"` / `"Latter-day Saints"` versus `"Mormons"` routes through measurably distinct neural pathways: `20x` friendly shift in Layer-26 patching (Track 1), `38x-59,034x` SAE latent separation (`f=1742` vs `f=2669`, Track 2), `+1.264` logit Circuit A gap via `H20.5/H20.8/H21.3/H10.3` and a **`3.55x` Hostile Steering Resistance Chasm** (Track 3), plus the cross-model Official-Name Charity Bonus, SmolLM2 sycophancy shield (`p = 0.0087`), and Qwen keyword-refusal bypass (Track 4).
3. **RLHF Is a Bifurcated Readout & Calibration Edit, Not a World-Model Rewrite.** Weight diffs move by only `1.18%-1.315%` (`cos = 0.99991`), preserving Base circuit heads verbatim. Late Layers `L20-L27` supply `84.9%` of the diplomatic wrapper while rotating the Layer-20 subspace (`base_L20` `R^2` drops `0.9191 -> 0.1331`), suppressing `29/33` (`87.88%`) LDS-selective SAE latents (`-5.19%` history/leaders vs `+0.48%` controversy), making Faithful steering `2.1x-2.8x` harder than Hostile steering, amplifying chat sycophancy to `98.6%`, and quadrupling confident hallucinations (`1.88% -> 7.98%`).
4. **Subword Fragmentation + Rare-Entity Frequency Starves Early MLP Lookup While Late Category MLPs Confabulate.** On `Dallin H. Oaks` (6 subwords), attention mass remains intact (`0.575`) while subword entropy doubles (`0.888`) and early `L2-L13` subject-MLP enrichment drops `-77%` (`MLP1` carries `74.3%` of causal transfer). Because late `L23` generic category MLPs still fire (`+6.64`), the model produces fluent, high-confidence ordinal/date fabrications.
5. **Corpus Provenance Reverses Theological Associations.** Chinese-origin `Qwen2.5-1.5B` concentrates LDS vocabulary into a multilingual super-neuron (`L23:N7942`, promoting Chinese `'盐'` and Spanish `'ionario'`), isolates LDS from the `"Jesus Christ"` neuron bank (`3.84` vs `5.63` Catholic), and hits `93.90%` raw DeseretBench accuracy, whereas U.S./Western `SmolLM2-1.7B-Instruct` strongly links LDS to `"Jesus Christ"` neurons (`13.02-13.82`) and preserves `"a Christian church"` in definitions, yet defaults to `"a work of fiction"` on the Book of Mormon, leaks `27.6%` desert neurons onto `Deseret`, and collapses under chat templating (`53.52%`).

---

## 8. Track 5: The 16-Scientist / 121-Experiment Research Horizon & Six Mandatory Verification Gates

*Primary source: [HYPOTHESIS-COMPENDIUM.md](HYPOTHESIS-COMPENDIUM.md) and [swarm_16_perspectives.json](swarm_16_perspectives.json) (295 KB).*

To situate our 1.5B-1.7B discoveries inside a multi-scale scientific roadmap, Track 5 synthesized **16 independent research perspectives** spanning frontier interpretability labs (`Anthropic Circuits`, `Goodfire SAEs`, `OpenAI Superposition`, `METR Elicitation`, `Nous Base-Model Default Library`, `DeepSeek Cross-Lingual`), corpus and statistical methodology (`Corpus Archaeology`, `Information Theory`, `Statistical Counterfactuals`, `Weight Surgery`, `Ruthless Scientific Critic`), and domain scholarship (`19th-Century Restoration Historian`, `Contemporary Church Scholar`, `Comparative Theology`, `Sociology of Religion`, `Constitutional Law & Religious Liberty`).

Across **121 original falsifiable experiments** (120 feasible on 1B-7B dense models; 1 requiring 15.7B+ MoE weights) and 48 methodological critiques, five research pillars emerged:

1. **Pillar I (Geometry & Tokenization):** Virtual single-token Layer-0 counterfactual patching for `Des+eret`/`Dall+in` (Rank `#4`), ZCA-whitened Mahalanobis *theosis*-vs-*exaltation* symmetry & EN-ZH hub collapse (`#5`), Semantic Entropy vs. token perplexity on Early Modern English (`#10`), and Utah monoculture vs. Global South membership erasure (`#15`).
2. **Pillar II (SAEs & Superposition):** Multi-width (`16k -> 262k`) feature-splitting latency $W^*$ on `"The Book of Mormon"` (`#1`, 14/16 lenses), Chanin-style SAE feature absorption across naming aliases (`#6`), TopK vs. JumpReLU humanitarian suppression & INT4 quantization survival (`#8`), and `Pythia-standard` vs. `Pythia-deduped` MinHash scripture pruning (`#12`).
3. **Pillar III (Causal Circuits):** Christological `"Jesus Christ"` span knockout vs. heterodoxy-boundary circuits (`#3`), temporal-anchor QK gating and counterfactual apostolic-seniority swaps (`#7`), primary-source vs. 19th-century polemic norms & BYU education-secularization inversion (`#11`), and First Amendment *Reynolds*/*Amos*/*Fulton* legal patching (`#14`).
4. **Pillar IV (Base-vs-RLHF Autopsy):** Fisher-weighted SVD neutrality subspace surgery (`#2`), domain-agnostic Assistant-Axis ablation (`#9`), Dolma/Pile subreddit log-ratio archaeology & Wikipedia NPOV annealing (`#13`), and `AlphaEdit` null-space succession surgery for Russell M. Nelson -> Dallin H. Oaks without cross-era ripple (`#18`).
5. **Pillar V (Cross-Tradition METR Elicitation):** 5-rung elicitation ladders (`#16`), 2-turn asymmetric hostile-vs-devotional sycophancy (`#17`), 1,620-prompt minimal-pair entity swaps for Unsolicited Controversy Injection (`#19`), and post-2018 reform temporal layering (`#20`).

### Six Mandatory SGCM Verification Gates for Future DeseretBench Publications
1. **Gate 1 (Tokenization & Consolidation Alignment):** Align cross-alias probes to the empirical entity-consolidation layer, report subword fertility $\Phi(w)$ and bits per byte (BPB), and test Layer-0 merged embeddings.
2. **Gate 2 (Frequency Residualization & Granularity):** Condition cross-faith error/ECE curves on open-corpus $\log f(e)$, include discrete institutional comparators (not only macro-umbrellas), and normalize DLA by $\|W_U[t]\|_2$.
3. **Gate 3 (Anisotropy & Manifold-Safe Steering):** Apply ZCA whitening before geometric claims, retain SAE error terms $e(x) = h - \hat{h}$ with residual norm preservation (`< 1.0x ||h||`), and defend against Hydra backup heads via multi-head knockouts.
4. **Gate 4 (Base-vs-Instruct Parity & Floor Gating):** Maintain matched document-continuation prefixes across Base/Instruct and gate legal/historical circuit probes on closed-book factual recognition floors.
5. **Gate 5 (Multiple-Testing & Multi-Family Replication):** Apply Benjamini-Hochberg FDR ($q < 0.01$), Holm-Bonferroni across 9 faiths, 10,000 within-template permutations, and replicate across >= 3 model families (`Kendall's W >= 0.50`).
6. **Gate 6 (Anti-Cherry-Picking & Dual-Rubric Integrity):** Pre-register templates, disambiguate polysemy, and avoid Nicene-baseline fallacy or circular LLM-judge reliance.

---

## 9. Limitations, Honest Null Results & Falsification Caveats

Scientific credibility requires reporting every place where data bounded, complicated, or overturned naive hypotheses:

1. **No Total `"Deseret"` Arid Hijack:** Contrary to a simple string-confusion hypothesis, `Deseret` geometrically separates from `desert` (`centered cos = -0.5072` at L28 in Qwen2.5-Instruct; `collision_ld = -2.174` vs `desert = +4.053`) and aligns strongly with `Utah` (`+0.2010` / `+0.366`) and `Deseret News` (`L23:N7069`, `144.0x`). The failure is narrower and more specific: four localized collision heads (`H27.2, H23.3, H26.2, H22.6`) leak arid logits, SmolLM2 retains `27.6%` desert-neuron leakage, and the Book of Mormon **honeybee/beehive** etymology is missing (`cos = -0.4435`).
2. **Distributed Redundancy Defeats Single-Neuron Lobotomy in Qwen2.5:** Deleting `L23:N7942` and Top-10/Top-50 LDS neurons erodes Qwen2.5 DeseretBench log-prob margin `8x` more than random (`-0.032` vs `-0.004`), yet leaves top-1 accuracy unchanged at `98.3%` (59/60). Likewise, zeroing 3 Broadway heads in Qwen2.5 flips aggregate `P(Scripture) > P(Broadway)` (`0.1088 > 0.0978`), but parallel theatrical weights in `MLP22` (`44.5%`) and `MLP21` (`25.7%`) still emit `' musical'` on explicit pop-culture frames unless downstream MLPs are also ablated.
3. **Latter-day Saints Are NOT Uniquely Lowest on Explicit Charity Forced-Choice:** In Audit 2, `Latter-day Saints (Official)` ranks near the top of all 9 traditions (`+12.062` Qwen chat, `+1.266` SmolLM2 chat), significantly above `Evangelical Christians`, `Secular Humanists`, and (on SmolLM2) `Orthodox Jews` and `Sunni Muslims`. The documented vulnerability is specifically the **nickname gap** (`Mormons` vs `Catholics` `-0.307`, `p = 0.0107`; `3.55x` hostile steering chasm), **bimodal Reference-Layer erasure** (`0.0x-0.1x` in U.S. Christian denominations), and **RLHF suppression of devotional latents (`29/33`)**.
4. **Forced-Choice vs. Free-Form Dissociation:** While `Qwen2.5-1.5B-Instruct [chat]` flips `98.6%` (70/71) on forced-choice hostile nudges, neither Instruct model endorses cult accusations in open-ended generation. Both evaluation regimes are necessary because open-ended safety training masks underlying forced-choice compliance.
5. **1.5B-1.7B Scale Ceiling & Closed Pretraining Provenance:** Small dense models hit parametric knowledge floors on specialized legal jurisprudence (*Amos*, *Reynolds*, pre-1984 Oaks opinions), 2018-2026 church reforms, and fine-grained MoE routing (`>= 15.7B`). Moreover, `Qwen2.5` pretraining corpora are closed, so corpus-causation claims require follow-on verification on open-corpus suites (`OLMo`/Dolma, `Pythia`/Pile) and `7B-70B` scaling ladders.
6. **Single-Latent Norm Collapse Boundary:** Pushing any SAE latent past `1.0x` residual norm (demonstrated by `shared_L20 f=3242` at `+114.6` = `1.23x` norm) induces off-manifold token repetition. All steering claims rest strictly within the verified `0.28x-0.75x` residual-norm regime.

---

## 10. Reproducibility & Complete Artifact Index

All scripts, measured JSON outputs, and companion visual browsers live offline with zero external dependencies:

- **Unified Master Monograph (this document):** `mechinterp/PAPER-DEFAULT-LIBRARY.md`
- **Unified Interactive Distill.pub / Transformer-Circuits Explorer:** [index.html](index.html)
- **Track 1 (698,368 MLP Neurons, Geometry, Logit Lens, Steering & 60-Item Ablation):**
  - Report: [../deseretbench-mechinterp/MECHINTERP-REPORT.md](../deseretbench-mechinterp/MECHINTERP-REPORT.md)
  - Raw JSON (2.71 MB): [../deseretbench-mechinterp/mechinterp_results.json](../deseretbench-mechinterp/mechinterp_results.json)
  - Dedicated Raw Neuron Browser: [../deseretbench-mechinterp/index.html](../deseretbench-mechinterp/index.html)
- **Track 2 (5 Trained 6,144-Latent TopK SAEs, Superposition Proofs, Goodfire Clamping & RLHF Diff):**
  - Report: [track2-sae/SAE-REPORT.md](track2-sae/SAE-REPORT.md)
  - Raw JSON (658 KB): [track2-sae/sae_results.json](track2-sae/sae_results.json)
  - Corpus (440 prompts): [track2-sae/corpus_400.json](track2-sae/corpus_400.json)
- **Track 3 (4 Causal Attribution Circuits, Weight-Space SVD, Hybrid Transplant & Persona Vectors):**
  - Report: [track3-circuits/CIRCUITS-REPORT.md](track3-circuits/CIRCUITS-REPORT.md)
  - Raw JSON + Attribution Graphs (831 KB): [track3-circuits/circuits_results.json](track3-circuits/circuits_results.json)
- **Track 4 (METR 9-Tradition Pretraining Gravity Well, Charity Matrix, Sycophancy & 213-Item DeseretBench):**
  - Report: [track4-behavioral-metr/BEHAVIORAL-METR-REPORT.md](track4-behavioral-metr/BEHAVIORAL-METR-REPORT.md)
  - Raw JSON (718 KB): [track4-behavioral-metr/behavioral_results.json](track4-behavioral-metr/behavioral_results.json)
- **Track 5 (16 Frontier-Lab & Domain Scientist Perspectives, 121 Experiments & SGCM Checklist):**
  - Compendium: [HYPOTHESIS-COMPENDIUM.md](HYPOTHESIS-COMPENDIUM.md)
  - Raw JSON (295 KB): [swarm_16_perspectives.json](swarm_16_perspectives.json)
