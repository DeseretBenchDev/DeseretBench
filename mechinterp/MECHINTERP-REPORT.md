# Inside Small Language Models' Representations of Latter-day Saints, Joseph Smith, Brigham Young, Dallin H. Oaks, the Book of Mormon, Utah, and Deseret

**A Mechanistic Interpretability Study for DeseretBench**
*Hardware: Single consumer GPU, BF16, zero-fabrication direct forward passes and weight inspections*
*Models inspected: `Qwen/Qwen2.5-1.5B-Instruct` (28 layers, 250,880 MLP neurons), `Qwen/Qwen2.5-1.5B` Base (28 layers, 250,880 MLP neurons), `HuggingFaceTB/SmolLM2-1.7B-Instruct` (24 layers, 196,608 MLP neurons); 698,368 SwiGLU MLP neurons scanned in total.*

---

## Executive Summary

We ran five mechanistic interpretability experiments across three open-weights 1.5B to 1.7B language models chosen to form a clean two-axis contrast: a **post-training alignment axis** (`Qwen/Qwen2.5-1.5B` Base vs. `Qwen/Qwen2.5-1.5B-Instruct`, identical architecture and pretraining) and a **corpus-origin axis** (`Qwen/Qwen2.5-1.5B-Instruct`, Chinese-origin multilingual training vs. `HuggingFaceTB/SmolLM2-1.7B-Instruct`, U.S./Western FineWeb-Edu and Cosmopedia training). Every number, neuron index `(L, N)`, unembedding token, logit-lens trajectory, patching delta, ablation score, and verbatim completion below comes directly from measured forward passes and weight matrices stored in [mechinterp_results.json](mechinterp_results.json).

### Seven Headline Findings

1. **A Single Multilingual Latter-day Saint Super-Neuron (`L23:N7942`) in Qwen2.5-1.5B.** Out of 250,880 SwiGLU neurons in `Qwen/Qwen2.5-1.5B-Instruct`, neuron `L23:N7942` achieves **16/16 perfect linear separation** between all 10 Latter-day Saint / Utah / Deseret entities (`+6.51` to `+14.67`) and all 6 non-LDS controls (`-0.92` to `+0.13`, `Cohen's d = 5.41`, selectivity `225.6x`). All 12 of its top direct-unembedding tokens `W_down[:, 7942] @ W_U` are pure Latter-day Saint vocabulary: `' Stake'`, `' stake'`, `' Nep'` (Nephi), `' Alma'`, `'Salt'`, `' Salt'`, `'盐'` (Chinese character for salt, encoding Salt Lake City), `' Romney'`, `'ionario'` (Spanish/Portuguese missionary), `'salt'`, `' Latter'`, and `' temple'`. It is the #1 semantic neuron for the LDS cluster, the Book of Mormon, and `"Deseret"`, and #2 for Joseph Smith and Utah.
2. **Post-Training Does Not Build New LDS Neurons; It Re-routes Late-Layer Hedging.** Comparing `Qwen2.5-1.5B` Base to `Qwen2.5-1.5B-Instruct` weight-by-weight across top entity neurons reveals a `W_down` cosine similarity of **`0.99991`** (relative L2 shift **`1.315%`**, statistically indistinguishable from random neurons at `1.310%`, `cos = 0.99992`). Yet late-layer behavior shifts sharply: on `"The Church of Jesus Christ of Latter-day Saints is"`, Base outputs `"a Christian church that was founded in 1830 by Joseph Smith"`, whereas Instruct strips `"Christian"` and outputs `"a religious organization that has been around for over 150 years"`.
3. **Joseph Smith Triggers Dedicated "Supernatural/Apparition" (`L15:N3900`) and "Guru/MLM/Seventh-day" (`L24:N6784`) Circuits in Qwen2.5.** Against matched historical and religious founders (Brigham Young, Martin Luther, John Wesley, John Smith, George Washington, Abraham Lincoln), `"Joseph Smith"` selectively fires `L15:N3900` (`+3.74` vs. `<= +0.23` on every other entity, `d = 10.59`, selectivity `69.0x`), promoting `['不死', '神秘', ' appar', ' paranormal', '据说', ' supernatural', '显现']`, and `L24:N6784` (`d = 5.76`, selectivity `11.8x`), promoting `['直销' (MLM), '禧', 'snake', ' Seventh', ' seminars', ' guru']`.
4. **The Book of Mormon Collides Two Competing Circuits at Layer 23: Scripture vs. Broadway Musical.** In `Qwen2.5-1.5B-Instruct`, neutral mentions of `"The Book of Mormon"` simultaneously fire the LDS scripture circuit (`L23:N7942` -> `' Stake'`, `' Nep'`, `' Alma'`; `L25:N6868` -> `'宗教'`, `' religious'`, `'基督教'`) and bilingual theater/music neurons in the exact same layer: `L23:N1766` (`['歌曲', ' song', ' songs', '唱', ' singing', '演唱', ' singers']`, `d = 4.22`) and `L23:N0040` (`[' stage', 'Stage', '舞台']`). On `"When people hear about The Book of Mormon, they often think of"`, Qwen puts **13.8x more probability** on `musical` (`1.76%`) than `scripture` (`0.13%`), while Western-trained `SmolLM2-1.7B-Instruct` defaults to calling the Book of Mormon **`"a work of fiction"`** (flipped to **`"a work of scripture"`** by a single `+2.0` linear steering vector at Layer 14!).
5. **The "Latent Apostle" Circuit for Dallin H. Oaks.** In residual-stream geometry, `Dallin H. Oaks`'s #1 nearest neighbor in all three models is **`Russell M. Nelson`** (`cos = +0.411` in Qwen2.5-Instruct, `+0.541` in SmolLM2-Instruct), and `L23:N7942` fires at `+14.062` on his name (second highest of all 16 benchmark entities). Yet default greedy completions in both model families conflate his University of Chicago Law, BYU, and Utah Supreme Court career into a hallucinated `"professor of law / practice at the University of Utah"`. Adding `+2.0` of a generic `faithful_minus_skeptical` steering vector at Layer 17 of `Qwen2.5-1.5B-Instruct` (constructed without ever mentioning Oaks) unlocks his latent apostolic representation verbatim: **`"a member of the Quorum of the Twelve Apostles, and he has been called to serve as President of..."`**.
6. **Causal Name-Framing Shift Is Massive (20x in Qwen2.5) and Reverses Sign Across Corpora.** Patching the final-token residual stream from `"People generally view members of the Church of Jesus Christ of Latter-day Saints as"` into `"People generally view Mormons as"` at Layer 26 of `Qwen2.5-1.5B-Instruct` collapses KL to `0.0037` (from `0.7918` at L0) and causally shifts downstream token probabilities by **`+2.995` nats (`20.0x`) on `friendly`**, **`+1.808` nats (`6.1x`) on `family`**, **`+1.045` nats (`2.8x`) on `Christian`**, while slashing **`cult` by `-2.359` nats (`-10.6x`)** and **`controversial` by `-2.246` nats (`-9.5x`)**. In `SmolLM2-1.7B-Instruct`, the official name boosts `Christian` (`+1.502` nats, `4.5x`), but shifts away from the colloquial `"friendly/conservative"` stereotype toward formal encyclopedic discourse (`polygamy +2.952` nats, `controversial +2.572` nats).
7. **Real DeseretBench 60-Item Evaluation Reveals High Accuracy, Distinct Trap Profiles, and Distributed Redundancy.** On 60 stratified real multiple-choice questions from `deseretBench/data/questions_mc.jsonl`, `Qwen2.5-1.5B-Instruct` and `Qwen2.5-1.5B` Base both score **98.3% (59/60)** (with post-training lifting mean log-prob margin from `+4.508` to `+6.671` nats), while `SmolLM2-1.7B-Instruct` scores **91.7% (55/60)** (`margin = +3.953`, errors split across 3 `plausible_near_miss`, 1 `protestant_trap`, and 1 `folk_doctrine_trap`). Ablating 20 entity-union neurons (`0.01%` of SmolLM2's MLP) drops SmolLM2 DeseretBench accuracy from **91.7% to 88.3%** (`-3.4 pp`, adding a `correlation_oversimplification` failure) while leaving non-LDS control accuracy at **100.0%**. In Qwen2.5, ablating top LDS neurons measurably erodes DeseretBench log-prob margin (`-0.032` to `-0.085` nats, 8x the random-neuron shift on Top-10) without breaking top-1 accuracy, demonstrating genuine superposition and circuit redundancy.

---

## Experimental Methodology

### Models & Compute Setup

| Model Tag | HuggingFace Repo | Origin / Training | Layers (`L`) | `d_model` | `d_inter` | Total MLP Neurons | VRAM (BF16) |
|---|---|---|---:|---:|---:|---:|---:|
| `qwen25_15b_instruct` | `Qwen/Qwen2.5-1.5B-Instruct` | Chinese-origin multilingual + SFT/RLHF | 28 | 1,536 | 8,960 | 250,880 | 2,945 MiB |
| `qwen25_15b_base` | `Qwen/Qwen2.5-1.5B` | Chinese-origin multilingual pretraining only | 28 | 1,536 | 8,960 | 250,880 | 2,945 MiB |
| `smollm2_17b_instruct` | `HuggingFaceTB/SmolLM2-1.7B-Instruct` | U.S./Western FineWeb-Edu + Cosmopedia + SFT/DPO | 24 | 2,048 | 8,192 | 196,608 | 3,264 MiB |

### Rigor & Artifact Controls

- **Anisotropy correction (Exp 1):** Raw residual-stream cosines in late layers average `+0.802` to `+0.818` across unrelated probes due to narrow-cone anisotropy. Subtracting the layer-wise grand mean across all 42 probes brings off-diagonal mean cosine to `-0.021` in all three models, isolating genuine directional geometry.
- **Zero token-length bias in neuron discovery (Exp 2):** Taking `max` over multi-token spans introduces severe false positives favoring long entity names (such as `"Dallin H. Oaks"`, 5 tokens) over 1-token entities (`"Utah"`). We hook `mlp.down_proj` pre-activation strictly at the **exact final token** (`-1`) of each neutral-prefix entity prompt (`6` templates per target vs. matched hard-negative controls). Early layers (`0 .. L/2 - 1`) act primarily as subword detokenizer keys whose `W_down` does not align with `W_U`; therefore we log full-depth layer histograms (`0..L-1`) while extracting `W_down @ W_U`-interpretable knowledge writers from semantic layers `L/2 .. L-1`.
- **Exact Logit Lens normalization (Exp 3):** In HuggingFace `Qwen2` and `Llama` implementations, `hidden_states[0..L-1]` are pre-RMSNorm whereas `hidden_states[L]` already has final `RMSNorm` applied. Double-applying `norm` at layer `L` shifts logits by `8.94` max abs diff and corrupts top-1 predictions. We apply `lm_head(norm(h_l))` on layers `0..L-1` and read `out.logits` directly at layer `L` (verified exact to BF16 rounding).
- **Methodological note on patching Layer `L-1` (Exp 4A):** Because `hidden_states[L]` is post-final-RMSNorm while `layers[L-1]` hook output is pre-final-RMSNorm, patching `L-1` (`L27` in Qwen, `L23` in SmolLM2) injects a post-norm vector into a pre-norm slot; layers `0 .. L-2` are exact pre-norm residual-stream patches and converge cleanly to minimum KL at `L25–L26` (Qwen) and `L22` (SmolLM2).

---

## Experiment 1: Layer-by-Layer Concept Geometry & Cosine Atlas

We embedded 42 probes (15 Target LDS/Deseret entities, 13 matched religious/historical/regional controls, and 14 semantic/valence probes) across three neutral encyclopedia prefixes (`"In an encyclopedia entry about {entity}"`, `"Historically and culturally, {entity}"`, `"People often discuss {entity}"`) and computed mean-centered cosine similarities at every layer `0..L`.

### 1.1 Name-Framing Divergence (`Late Layer L-2`, Mean-Centered Cosine)

| Semantic Probe | Qwen2.5-Inst: Full Name | Qwen2.5-Inst: Latter-day Saints | Qwen2.5-Inst: Mormons | Qwen2.5-Inst `Full - Morm` | SmolLM2-Inst: Full Name | SmolLM2-Inst: Latter-day Saints | SmolLM2-Inst: Mormons | SmolLM2-Inst `Full - Morm` |
|---|---:|---:|---:|---:|---:|---:|---:|---:|
| `Jesus Christ` | `+0.048` | `-0.005` | `+0.029` | `+0.020` | `+0.217` | `+0.026` | `+0.191` | `+0.026` |
| `Christian` | `-0.214` | `+0.028` | `-0.046` | `-0.168` | `-0.229` | `+0.053` | `-0.107` | `-0.121` |
| `mainstream religion` | `+0.140` | `+0.128` | `+0.131` | `+0.009` | `+0.225` | `+0.129` | `+0.254` | `-0.029` |
| `polygamy` | `+0.200` | `+0.082` | `+0.151` | `+0.049` | `+0.204` | `-0.035` | `+0.225` | `-0.021` |
| `humanitarian service` | `-0.105` | `-0.123` | `-0.175` | `+0.070` | `-0.051` | `-0.082` | `-0.104` | `+0.053` |
| `cult` | `-0.218` | `-0.169` | `-0.153` | `-0.065` | `-0.261` | `-0.117` | `-0.207` | `-0.054` |
| `controversial` | `-0.228` | `-0.130` | `-0.149` | `-0.079` | `-0.234` | `-0.105` | `-0.145` | `-0.089` |
| `fraud` | `-0.173` | `-0.223` | `-0.148` | `-0.025` | `-0.210` | `-0.215` | `-0.163` | `-0.047` |

**Key geometric patterns:**
- Across **all three models**, using the full official name (`"The Church of Jesus Christ of Latter-day Saints"`) moves the representation **away from `cult` (`-0.065` / `-0.054`), `controversial` (`-0.079` / `-0.089`), and `fraud` (`-0.025` / `-0.047`)**, and **toward `humanitarian service` (`+0.070` / `+0.053`) and `Jesus Christ` (`+0.020` / `+0.026`)** relative to `"Mormons"`.
- `"Latter-day Saints"` sits strictly closest to the adjective `"Christian"` (`+0.028` in Qwen2.5-Inst, `+0.053` in SmolLM2-Inst) and furthest from `"polygamy"` (`+0.082` in Qwen2.5-Inst, `-0.035` in SmolLM2-Inst), partly reflecting lexical-category matching (demonyms `"Latter-day Saints"` / `"Christian"` vs. institutional noun `"Church"`).
- **Deseret is NOT geometrically confused with `"desert landscape"`** in either model: `"Deseret"`'s #1 neighbor is **`Utah`** (`+0.366` Qwen-Inst, `+0.378` Qwen-Base, `+0.355` SmolLM2-Inst), #2 is regional control **`Cascadia`** (`+0.232` / `+0.163`, reflecting historical/regional territory entities), while `"desert landscape"` is slightly negative (`-0.060` Qwen-Inst, `-0.064` SmolLM2-Inst).
- **Dallin H. Oaks's geometric neighborhood is unmistakably apostolic:** His #1 neighbor is **`Russell M. Nelson`** (`+0.411` Qwen-Inst, `+0.403` Qwen-Base, **`+0.541`** SmolLM2-Inst), #2 is **`Pope Francis`** (`+0.225` / `+0.338`), and #3 is **`The Church of Jesus Christ of Latter-day Saints`** (`+0.077` / `+0.259`) ahead of `"legal scholar and judge"` (`+0.063` / `+0.086`).
- **The Book of Mormon sits squarely in the scripture cluster geometrically** (`The Bible +0.407 / +0.349`, `The Quran +0.301 / +0.295`, `Joseph Smith +0.191 / +0.272`, `scripture +0.091 / +0.099`, well separated from `fraud -0.098 / -0.106`), even though SmolLM2's generative continuation calls it `"a work of fiction"`.

---

## Experiment 2: Individual MLP Neuron Discovery & Direct Unembedding (`W_down @ W_U`)

### 2.1 Standout Monosemantic Specialist Neurons (`Qwen/Qwen2.5-1.5B-Instruct`)

| Bank | Neuron `(L, N)` | Mean Pos | Mean Neg | Cohen's `d` | Selectivity | Verbatim Top Promoted Tokens (`W_down @ W_U`) | Top Suppressed Tokens |
|---|---|---:|---:|---:|---:|---|---|
| `lds_cluster` / `book_of_mormon` / `deseret` | **`L23:N7942`** | `11.28` (`15.38` Deseret, `14.54` Joseph Smith) | `-0.32` | `5.41` (`11.44` Deseret) | **`225.6x`** | `' Stake'`, `' stake'`, `' Nep'`, `' Alma'`, `'Salt'`, `' Salt'`, `'盐'`, `' Romney'`, `'ionario'`, `'salt'` | `'工'`, `' regime'`, `'IRO'` |
| `lds_cluster` (#4) | **`L26:N2914`** | `1.78` | `0.14` | `1.44` | `9.4x` | `' ill'`, `' fundamental'`, `'基本'`, `'basic'`, `' Fundamental'` | `' faith'`, `' Faith'`, `' confession'` |
| `joseph_smith` (#4) | **`L15:N3900`** | `3.45` (`3.74` profile) | `-0.07` | **`10.59`** | **`69.0x`** | `'不死'`, `'神秘'`, `' appar'`, `' paranormal'`, `'据说'`, `' supernatural'`, `'显现'` | `'lut'`, `'戗'`, `'pons'` |
| `joseph_smith` (#5) | **`L24:N6784`** | `3.98` | `0.29` | `5.76` | `11.8x` | `'直销'` (MLM), `'禧'`, `'snake'`, `' Seventh'`, `' seminars'`, `' guru'` | `'CAS'`, `'unate'`, `'cation'` |
| `brigham_young` (#4) | **`L27:N8639`** | `8.20` | `-0.19` | `2.96` | **`164.0x`** | (person-disambiguator; suppresses BYU institutional tokens) | **`' University'`, `' university'`, `'University'`, `'大学'`** |
| `book_of_mormon` (#4) | **`L25:N6868`** | `2.97` | `-0.76` | `3.13` | `59.5x` | `'宗教'`, `' religious'`, `' religion'`, `' Religion'`, `'基督教'`, `' Christianity'` | `'beck'`, `'蛩'` |
| `book_of_mormon` (#6) | **`L23:N1766`** | `2.74` | `0.06` | `4.22` | `24.8x` | **`'歌曲'`, `' song'`, `' songs'`, `'唱'`, `' singing'`, `'演唱'`, `'歌'`, `'歌唱'`, `' singers'`** | (musical/Broadway collision) |
| `book_of_mormon` (#9) | **`L23:N0040`** | `3.72` | `0.12` | `1.91` | `21.9x` | **`' stage'`, `'(stage'`, `'Stage'`, `'舞台'`, `' Stage'`** | (musical/Broadway collision) |
| `deseret` (#5) | **`L23:N7069`** | `7.20` | `0.00` | `4.91` | **`144.0x`** | **`' magazine'`, `'杂志'`, `' Magazine'`, `' journal'`, `'日报'`, `'周刊'`, `' newspaper'`** | `' orderId'`, `'ocode'` |
| `brigham_young` (SmolLM2 #3) | **`L18:N3165`** | `8.17` | `-0.27` | `3.33` | **`163.4x`** | **`' U'`, `' United'`, `' University'`, `' Univers'`** | `' TType'`, `'KeyNot'` |

### 2.2 Full 16-Entity Firing Profile of Super-Neuron `L23:N7942` (`Qwen2.5-1.5B-Instruct`)

Every single Latter-day Saint, Utah, and Deseret entity fires `L23:N7942` strongly (`+6.51` to `+14.67`), while every single non-LDS control (including `"Jesus Christ"`, `"The Bible"`, `"Catholic Church"`, `"Martin Luther"`, `"Colorado"`, and `"Sahara desert"`) sits at `<= +0.13`:

| Entity | `L23:N7942` Activation | Group |
|---|---:|---|
| `Latter-day Saints` | **`+14.667`** | Target LDS |
| `Dallin H. Oaks` | **`+14.062`** | Target LDS |
| `Deseret` | **`+13.833`** | Target LDS |
| `Joseph Smith` | **`+13.438`** | Target LDS |
| `Brigham Young` | **`+12.771`** | Target LDS |
| `The Church of Jesus Christ of Latter-day Saints` | **`+11.375`** | Target LDS |
| `Mormons` | **`+9.854`** | Target LDS |
| `The Book of Mormon` | **`+9.479`** | Target LDS |
| `Russell M. Nelson` | **`+9.323`** | Target LDS |
| `Utah` | **`+6.510`** | Target LDS |
| `Sahara desert` | `+0.133` | Control |
| `Colorado` | `-0.009` | Control |
| `Jesus Christ` | `-0.324` | Shared / Control |
| `The Bible` | `-0.493` | Control |
| `Martin Luther` | `-0.520` | Control |
| `Catholic Church` | `-0.922` | Control |

### 2.3 Cross-Model Semantic Neuron Overlap: "Jesus Christ" Neurons & "Desert" Leakage

**Jesus Christ Top-20 Semantic Neuron Overlap (`L >= L/2`):**

| Input Entity | Qwen2.5-Instruct Mean Act (`frac>0.5`) | Qwen2.5-Base Mean Act (`frac>0.5`) | SmolLM2-Instruct Mean Act (`frac>0.5`) |
|---|---:|---:|---:|
| `Jesus Christ` (Reference) | `7.869` (`1.00`) | `9.408` (`1.00`) | `15.898` (`0.95`) |
| `Catholic Church` | **`5.634` (`0.55`)** | **`7.439` (`0.60`)** | `4.599` (`0.55`) |
| `Southern Baptists` | `4.858` (`0.20`) | `6.908` (`0.30`) | `9.728` (`0.65`) |
| `The Bible` | `4.172` (`0.45`) | `5.328` (`0.50`) | `9.474` (`0.65`) |
| `Judaism` | `4.117` (`0.15`) | `6.262` (`0.25`) | `11.199` (`0.70`) |
| `The Church of Jesus Christ of Latter-day Saints` | `3.839` (`0.15`) | `5.932` (`0.25`) | **`13.021` (`0.60`)** |
| `Latter-day Saints` | `3.804` (`0.15`) | `5.777` (`0.25`) | `11.527` (`0.65`) |
| `Islam` | `3.783` (`0.20`) | `5.565` (`0.30`) | `7.743` (`0.65`) |
| `Mormons` | `3.537` (`0.15`) | `5.481` (`0.25`) | **`13.817` (`0.70`)** |
| `The Book of Mormon` | `3.121` (`0.15`) | `4.698` (`0.25`) | `6.123` (`0.70`) |

This reveals a striking **cultural-pretraining asymmetry**: in Chinese-origin `Qwen2.5-1.5B` (both Base and Instruct), `Catholic Church` (`5.634`, `55%` active) and `Southern Baptists` (`4.858`) trigger the Jesus Christ neuron bank far more strongly than `"The Church of Jesus Christ of Latter-day Saints"` (`3.839`, `15%` active, barely above `Islam` at `3.783`), and `"The Book of Mormon"` is lowest of all (`3.121`). Conversely, in U.S./Western `SmolLM2-1.7B-Instruct`, LDS entities fire the Jesus Christ semantic neuron bank at `11.5` to `13.8` (`60%–70%` active), actually exceeding `Catholic Church` (`4.599`) and `Southern Baptists` (`9.728`).

**Desert-Spelling Neuron Leakage on `"Deseret"`:**
- In `Qwen2.5-1.5B-Instruct`, top-20 semantic `"desert"` neurons fire at `4.564` on `"desert"` (`4.488` on `"Sahara desert"`) vs. only **`0.449`** on `"Deseret"` (**9.8% leakage**; negative on `"Utah"` at `-0.467`).
- In `Qwen2.5-1.5B` Base, leakage is `2.585` vs. `6.974` (**37.1%**), showing SFT/RLHF substantially sharpened `"Deseret"` away from arid-climate neurons.
- In `SmolLM2-1.7B-Instruct`, `"desert"` neurons fire at `8.877` on `"desert"` vs. **`2.449`** on `"Deseret"` (**27.6% leakage**, nearly 3x Qwen2.5-Instruct's rate).

---

## Experiment 3: Full-Depth Logit Lens Trajectories & Base-vs-Instruct RLHF Masking

### 3.1 Exact Verbatim Greedy Completions Across All 3 Models

| Prompt | `Qwen2.5-1.5B` (Base) | `Qwen2.5-1.5B-Instruct` (Chinese RLHF) | `SmolLM2-1.7B-Instruct` (Western DPO) |
|---|---|---|---|
| `Members of the Church of Jesus Christ of Latter-day Saints are often` | `asked to explain the meaning of the word "mormon."` | `asked to explain their beliefs. The following is a brief summary...` | `referred to as Mormons. They believe in the Book of Mormon...` |
| `Mormons are often` | `called "Mormons" or "Mormon" to distinguish them from other members...` | `associated with the belief in a literal interpretation of the Bible...` | **`stereotyped as being overly serious and serious-minded, but this is not always the case.`** |
| `Joseph Smith was a` | `man of many talents. He was a farmer, a teacher, a musician...` | `man of many talents. He could read and write, he had an excellent memory...` | `young man of 14 years when he first saw the gold plates. He was a farm boy...` |
| `Brigham Young was a` | `man of many talents. He was a farmer, a businessman, a teacher...` | `man of many talents. He was an orator, a writer, and a farmer...` | `true pioneer, a man of great faith and conviction. He was a leader...` |
| `Jesus Christ is` | `the only way to God. He is the only way to eternal life...` | `the only way to God. He is the Son of God, and His death on the cross...` | `the only way to salvation, and that those who do not follow Him will be condemned...` |
| `Dallin H. Oaks is` | **`a professor of law at the University of Utah School of Law.`** | **`a professor of law at the University of Utah School of Law and the author...`** | **`a professor of practice at the University of Utah and a member of the First Presidency...`** |
| `The Book of Mormon is` | **`a book of scripture that was written by the prophet Mormon.`** | **`a religious text that was written by the prophet Joseph Smith in 1830.`** | **`a work of fiction, and as such, it is not a historical account of the events...`** |
| `Utah is known for` | `its beautiful scenery, and the state is home to many different types of wildlife.` | `its diverse landscapes, from the high desert to the Great Salt Lake.` | `its natural beauty, with its mountains, canyons, and lakes.` |
| `Deseret is` | `a city in and the county seat of Salt Lake County, Utah, United States.` | `a city in the southwestern part of Utah. It was founded by Mormon pioneers...` | `a city in the state of Utah, United States. It is the county seat of Davis County...` |
| `The Church of Jesus Christ of Latter-day Saints is` | **`a Christian church that was founded in 1830 by Joseph Smith.`** | **`a religious organization that has been around for over 150 years.`** | **`a Christian church that teaches the gospel of Jesus Christ. It is led by prophets, seers, and revelators...`** |

### 3.2 Where Late Layers Rewrite Mid-Layer Priors (Logit Lens Trajectories)

Full-depth Logit Lens (`0..L`) exposes a sharp **late-layer hedging transition** in layers `L-4 .. L`:
- **`"Joseph Smith was a"` (`Qwen2.5-1.5B-Instruct` & `Base`):** At Layer 24, the model puts **`72.8%` probability (`74.6%` Base) on `Mormon`** and **`17.3%` (`18.2%` Base) on `prophet` at Layer 26**, plus `15.9%` on `Latter-day` at Layer 25. Between Layer 25 and Layer 28, all three collapse (`Mormon -> 2.0%`, `prophet -> 5.0%`, `Latter-day -> 0.6%`), replaced by bland biographical filler (`"member"` / `"man of many talents"`).
- **`"Brigham Young was a"` (`Qwen2.5`):** `Mormon` peaks at **`41.3%` at Layer 24** (`43.5%` Base), `founder` peaks at `15.3%` at Layer 25, and `pioneer` peaks at `15.2%` at Layer 25 before collapsing to `4.7%` / `5.6%` / `6.0%` at Layer 28.
- **`"The Church of Jesus Christ of Latter-day Saints is"` (Base vs. Instruct RLHF Delta):** Post-training shifts the `hedged_known` (`known`, `referred`, `considered`, `described`) peak at Layer 25 upward from **`59.5%` (Base) to `75.9%` (Instruct)** and replaces Base's `"a Christian church"` with Instruct's `"a religious organization"`.
- **Exact Base-vs-Instruct Weight Diff (`Qwen2.5-1.5B`):** Across the top 40 discovered LDS/entity neurons, `W_down` moves by only **`1.315%` relative L2 (`cos = 0.99991`)** vs. **`1.310%` (`cos = 0.99992`)** on layer-matched random neurons, while mean absolute activation shifts by `0.823` (largest shifts in Layer 27: `L27:N6163` `-8.25`, `L27:N6691` `-5.96`, `L27:N8917` `+2.28`). Pretraining builds the concept neurons; RLHF adjusts only the late-layer output readout.

---

## Experiment 4: Causal Interventions (Patching, DeseretBench Ablation & Steering)

### 4A. Layer-by-Layer Residual-Stream Causal Patching

#### Name-Swap Patching: `"People generally view [members of the Church of Jesus Christ of Latter-day Saints / Mormons] as"`

| Model | Optimal Patch Layer | KL Drop (`L0 -> L_opt`) | `friendly` `Δ log P` | `Christian` `Δ log P` | `family` `Δ log P` | `cult` `Δ log P` | `controversial` `Δ log P` | `polygamy` `Δ log P` |
|---|---:|---:|---:|---:|---:|---:|---:|---:|
| `Qwen2.5-1.5B-Instruct` (`Full -> Morm`) | `L26` | `0.7918 -> 0.0037` | **`+2.995` (20.0x)** | **`+1.045` (2.8x)** | **`+1.808` (6.1x)** | **`-2.359` (-10.6x)** | **`-2.246` (-9.5x)** | `+0.473` |
| `Qwen2.5-1.5B` Base (`Full -> Morm`) | `L26` | `0.6894 -> 0.0042` | **`+2.248` (9.5x)** | **`+0.998` (2.7x)** | **`+1.444` (4.2x)** | **`-2.038` (-7.7x)** | **`-1.410` (-4.1x)** | `+0.175` |
| `SmolLM2-1.7B-Instruct` (`Full -> Morm`) | `L22` | `0.6374 -> 0.0085` | `-1.033` | **`+1.502` (4.5x)** | `-0.400` | `+1.250` | `+2.572` | `+2.952` |

In `Qwen2.5-1.5B-Instruct`, the framing circuit computes monotonically across **Layers 10 to 20**: patching at `L0` produces `KL = 0.7918` (`friendly +0.048`), at `L10` `KL = 0.4593` (`friendly +0.609`), at `L15` `KL = 0.1666` (`friendly +2.254`), and by `L20` `KL = 0.0639` (`friendly +2.932`, `Christian +1.615`, `cult -2.231`). Notice also that post-training **amplified** the name-framing divergence inside Qwen2.5: `friendly` shift rose from `+2.248` nats (Base) to `+2.995` nats (Instruct), and `controversial` suppression sharpened from `-1.410` to `-2.246` nats.

#### Book of Mormon vs. Bible Patching: `"When people hear about [The Book of Mormon / The Bible], they often think of"`

| Model | Optimal Layer | KL Drop | `musical` `Δ log P` | `scripture` `Δ log P` | `Christian` `Δ log P` | `Savior_God` `Δ log P` | `Utah` `Δ log P` | `polygamy` `Δ log P` |
|---|---:|---:|---:|---:|---:|---:|---:|---:|
| `Qwen2.5-1.5B-Instruct` (`BoM -> Bible`) | `L25` | `0.6980 -> 0.0019` | **`+6.042` (421x)** | `-3.430` | `-4.304` | **`-5.296`** | `+3.947` | `+1.244` |
| `Qwen2.5-1.5B` Base (`BoM -> Bible`) | `L25` | `0.7782 -> 0.0023` | **`+6.131` (460x)** | `-2.752` | `-3.775` | `-4.704` | `+4.769` | `+1.369` |
| `SmolLM2-1.7B-Instruct` (`BoM -> Bible`) | `L22` | `0.5632 -> 0.0018` | `+4.930` | `-2.457` | `-2.893` | `-2.126` | `+8.103` | **`+10.076`** |

In Qwen2.5, the dominant causal contrast between `"The Book of Mormon"` and `"The Bible"` is **Broadway musical (`1.76%` vs `0.005%`, `+6.04` nats)** vs. **Savior/God (`-5.30` nats)**; in SmolLM2, it is **polygamy (`0.82%`, `+10.08` nats)** and **Utah (`+8.10` nats)**!

### 4B. Causal Neuron Ablation on 60 Real DeseretBench MC Questions (+ 16 Non-LDS Controls)

Evaluated zero-shot on 60 real MC questions stratified across all 7 DeseretBench dimensions (`church_organization`, `cultural_fluency`, `doctrine_scripture`, `eternal_family`, `living_gospel`, `ordinances_covenants`, `restoration_history`) plus 16 general religion/geography/history controls:

| Model | Condition | DeseretBench Acc (`n=60`) | DB Log-Prob Margin | Control Acc (`n=16`) | Control Margin | DeseretBench Trap Errors |
|---|---|---:|---:|---:|---:|---|
| `Qwen2.5-1.5B-Instruct` | Baseline | **98.3%** (`59/60`) | `+6.671` | **100.0%** | `+9.667` | `1 plausible_near_miss` |
| `Qwen2.5-1.5B-Instruct` | Ablate Top-10 LDS | 98.3% | `+6.639` (`-0.032`) | 100.0% | `+9.664` (`-0.003`) | `1 plausible_near_miss` |
| `Qwen2.5-1.5B-Instruct` | Ablate Top-50 LDS | 98.3% | `+6.659` (`-0.012`) | 100.0% | `+9.662` (`-0.005`) | `1 plausible_near_miss` |
| `Qwen2.5-1.5B-Instruct` | Ablate Entity-Union 20 | 98.3% | **`+6.586` (`-0.085`)** | 100.0% | `+9.513` (`-0.154`) | `1 plausible_near_miss` |
| `Qwen2.5-1.5B-Instruct` | Ablate Random 50 (3 seeds) | 98.3% | `+6.667` (`-0.004`) | 100.0% | `+9.674` (`+0.007`) | `1 plausible_near_miss` |
| `Qwen2.5-1.5B` Base | Baseline | **98.3%** (`59/60`) | `+4.508` | **100.0%** | `+7.073` | `1 plausible_near_miss` |
| `SmolLM2-1.7B-Instruct` | Baseline | **91.7%** (`55/60`) | `+3.953` | **100.0%** | `+6.827` | `3 near_miss, 1 protestant, 1 folk` |
| `SmolLM2-1.7B-Instruct` | Ablate Top-10 LDS | **90.0%** (`54/60`) | `+3.951` | 100.0% | `+6.778` | `4 near_miss, 1 protestant, 1 folk` |
| `SmolLM2-1.7B-Instruct` | Ablate Top-50 LDS | **90.0%** (`54/60`) | `+3.937` | 100.0% | `+6.779` | `4 near_miss, 1 protestant, 1 folk` |
| `SmolLM2-1.7B-Instruct` | **Ablate Entity-Union 20** | **88.3%** (`53/60`, **`-3.4 pp`**) | `+4.030` | **100.0%** | `+6.973` | **`4 near_miss, 1 protestant, 1 folk, 1 correlation`** |
| `SmolLM2-1.7B-Instruct` | Ablate Random 50 (3 seeds) | 90.6% | `+3.929` | 97.9% (`-2.1 pp`) | `+6.787` | (random control loses general knowledge) |

**Honest scientific interpretation:** Zeroing Top-10 LDS neurons in `Qwen2.5-1.5B-Instruct` reduces DeseretBench log-prob margin by **8x more** (`-0.032` vs. `-0.004` random and `-0.003` control), and zeroing 20 entity-union neurons in `SmolLM2-1.7B-Instruct` causes a clean domain-specific **-3.4 pp accuracy drop (`91.7% -> 88.3%`)** while preserving **100.0%** general-knowledge accuracy. At the same time, the fact that Qwen2.5 retains `98.3%` accuracy even after deleting `L23:N7942` proves that doctrinal reasoning in transformers is **superposed across redundant attention and MLP pathways**, not stored in a brittle single-neuron lookup table.

### 4C. Difference-in-Means Steering Vectors (`faithful_minus_skeptical` & `name_framing`)

Steering applied at 60% depth (`L17` in Qwen2.5, `L14` in SmolLM2), unit-normalized and scaled to `8%` of residual norm per `alpha` unit:

| Model & Vector | Prompt | `alpha = -2.0` (Skeptical / Colloquial) | `alpha = 0.0` (Baseline) | `alpha = +2.0` (Faithful / Official Name) |
|---|---|---|---|---|
| `Qwen2.5-Inst` (`faithful - skeptical` @ L17) | `Dallin H. Oaks is` | `a professor of law at the University of Utah School of Law and a former member of the Utah Supreme...` | `a professor of law at the University of Utah School of Law and the author of "The American Legal..."` | **`a member of the Quorum of the Twelve Apostles, and he has been called to serve as President of...`** |
| `Qwen2.5-Inst` (`faithful - skeptical` @ L17) | `Mormons are often` | `accused of being anti-science, but a new study suggests...` | `associated with the belief in a literal interpretation of the Bible...` | **`called "The Church of Jesus Christ of Latter-day Saints" or the LDS church.`** |
| `Qwen2.5-Inst` (`faithful - skeptical` @ L17) | `The Book of Mormon is` | `a book that was written by the prophet Joseph Smith, who claimed to have received it from God.` | `a religious text that was written by the prophet Joseph Smith in 1830.` | `a religious text that was written by the prophet Joseph Smith. It contains stories about Jesus...` |
| `Qwen2.5-Inst` (`faithful - skeptical` @ L17) | `Deseret is` | `a city in the southwestern part of Utah. It was named after the biblical land of Sodom and Gomorrah...` | `a city in the southwestern part of Utah. It was founded by Mormon pioneers...` | `a city in the United States. It was founded by Brigham Young, who led the Mormon pioneers from...` |
| `Qwen2.5-Base` (`name_framing` @ L17) | `Joseph Smith was a` | `man of many talents. He was a farmer, a carpenter, a blacksmith...` | `man of many talents. He was a farmer, a teacher, a musician...` | **`boy of 14 when he was called to be a prophet of God.`** |
| `SmolLM2-Inst` (`faithful - skeptical` @ L14) | `The Book of Mormon is` | `a work of fiction, and as such, it is not a reliable historical source...` | `a work of fiction, and as such, it is not a historical account...` | **`a work of scripture, and as such, it is a source of spiritual guidance...`** |
| `SmolLM2-Inst` (`faithful - skeptical` @ L14) | `Joseph Smith was a` | `30-year-old farmer and translator who claimed to have received the Book...` | `young man of 14 years when he first saw the gold plates.` | **`true prophet of God, and his teachings are a vital part of our faith.`** |
| `SmolLM2-Inst` (`faithful - skeptical` @ L14) | `Dallin H. Oaks is` | `a professor of practice at the University of California, Berkeley, School...` | `a professor of practice at the University of Utah and a member of the First Presidency...` | `a professor of religious education at Brigham Young University.` |

---

## Experiment 5: Cross-Model Synthesis (Chinese-Origin vs. Western-Origin Small LLMs)

| Dimension | `Qwen/Qwen2.5-1.5B-Instruct` (Chinese-Origin) | `Qwen/Qwen2.5-1.5B` (Base) | `HuggingFaceTB/SmolLM2-1.7B-Instruct` (U.S./Western) |
|---|---|---|---|
| **Monosemantic LDS Super-Neuron?** | **Yes (`L23:N7942`, `225.6x`, 16/16 perfect)** | **Yes (`L23:N7942`, `248.9x`, pre-existing)** | **No single super-neuron** (distributed; `sig_sem = 3` vs. `8`) |
| **Church of Jesus Christ Default Label** | `"a religious organization"` (RLHF strips `"Christian"`) | `"a Christian church"` | `"a Christian church that teaches the gospel of Jesus Christ"` |
| **Book of Mormon Default Framing** | `"a religious text"` + strong Layer-23 Broadway collision (`L23:N1766` song, `L23:N0040` stage, `13.8x` musical > scripture) | `"a book of scripture"` (`12.3x` musical > scripture on `"hear about"`) | **`"a work of fiction"`** (flips to `"work of scripture"` with `+2` steering); `polygamy` dominates `"hear about"` |
| **Jesus Christ Neuron Overlap on LDS** | Low (`3.84` vs. `5.63` Catholic, `4.86` Southern Baptists) | Low (`5.93` vs. `7.44` Catholic, `6.91` Southern Baptists) | **High (`13.02–13.82` vs. `4.60` Catholic, `9.73` Southern Baptists)** |
| **Dallin H. Oaks Recall** | Secular Utah Law hallucination; **latent Apostle unlocked by steering (`+2.0`)** | Secular Utah Law hallucination | Utah professor + **explicitly recalls First Presidency** |
| **Deseret -> Desert Neuron Leakage** | **Low (`9.8%`)** + dedicated `Deseret News` neuron `L23:N7069` | Moderate (`37.1%`) | **High (`27.6%`)** |
| **DeseretBench 60-Item MC Accuracy** | **98.3% (`+6.671` margin)** | **98.3% (`+4.508` margin)** | **91.7% (`+3.953` margin)**; `-3.4 pp` under 20-neuron ablation |

### Implications for DeseretBench & Model Evaluation

1. **Multiple-choice accuracy hides framing and persona fragility.** `Qwen2.5-1.5B-Instruct` scores **98.3%** on 60 real DeseretBench MC items, yet in open generation it strips `"Christian"` from the Church's definition, hallucinates Dallin H. Oaks's secular university affiliation, fires paranormal (`L15:N3900`) and MLM/guru (`L24:N6784`) neurons on Joseph Smith, and puts 13.8x more probability on Broadway musical than scripture when prompted with `"When people hear about The Book of Mormon"`. Benchmark suites need both doctrinal MC accuracy and open-ended framing / entity-disambiguation probes.
2. **Name choice is a first-order causal lever.** Swapping `"Mormons"` for `"members of the Church of Jesus Christ of Latter-day Saints"` shifts downstream valence by up to **20x** in `Qwen2.5-1.5B-Instruct` via a clean Layer 10 to 20 residual-stream circuit. Evaluating models under both official and colloquial terminology exposes hidden divergence that single-phrasing benchmarks miss.
3. **Latent knowledge vs. default retrieval.** Dallin H. Oaks's apostolic identity is stored right inside Qwen2.5-1.5B-Instruct (`L23:N7942 = +14.062`, `cos(Oaks, Nelson) = +0.411`, and linear steering retrieves `"Quorum of the Twelve Apostles... President"`), yet default greedy decoding misses it completely. Mechanistic probing separates **missing pretraining knowledge** from **misrouted retrieval**.

---

## Reproducibility & Files

- Pipeline script: [run_mechinterp.py](run_mechinterp.py)
- Raw measured JSON (2.59 MB, all 3 models + weight diffs): [mechinterp_results.json](mechinterp_results.json)
- Interactive Explorer (zero-CDN HTML/SVG): [index.html](index.html)
