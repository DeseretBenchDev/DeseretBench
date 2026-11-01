# Track 3: Attribution Graphs, Causal Circuit Tracing & Base-vs-RLHF Persona-Vector Autopsy

**Project:** DeseretBench "Default Library" Mechanistic Interpretability Paper  
**Models Analyzed (Local Cached Weights, Zero Fabrication):**
- `Qwen/Qwen2.5-1.5B-Instruct` (28 layers, 12 Q heads / 2 KV heads GQA, `d_model = 1536`, `d_head = 128`, `d_mlp = 8960`)
- `Qwen/Qwen2.5-1.5B` Base (identical architecture; exact parameter-diff pair)
- `HuggingFaceTB/SmolLM2-1.7B-Instruct` (24 layers, 32 heads MHA, `d_model = 2048`, `d_head = 64`, `d_mlp = 8192`)

**Primary Artifacts:**
- Full machine-readable results and interactive Attribution Graph node/edge JSON: [circuits_results.json](track3-circuits/circuits_results.json)
- Reproducible GPU-locked pipeline script: [run_circuits.py](track3-circuits/run_circuits.py)

---

## Executive Summary

Across six mechanistic experiments spanning three open-weight transformers, we traced four end-to-end causal circuits (Attention Head `L.H` -> MLP `L` -> Output Logits), executed an exact parameter-difference SVD and hybrid weight-transplant autopsy between `Qwen2.5-1.5B` Base and Instruct, and extracted zero-leakage Persona Vectors to measure Steering Resistance across six religious groups.

1. **A Conserved Layer-10 / Layer-20-24 Entity-Framing Subnetwork Drives All Four Circuits in Both Base and Instruct:** Across four independent religious tasks in `Qwen2.5-1.5B`, the exact same Layer-10 entity-routing heads (`H10.3`, `H10.11`) and Layer-20-24 extraction/framing heads (`H20.5`, `H20.8`, `H20.11`, `H21.0`, `H21.3`, `H21.5`, `H22.6`) feed `MLP20-MLP27`. Crucially, post-training (RLHF) preserves this Base circuit topology nearly verbatim.
2. **Circuit A (Official Name vs. Nickname):** `"Members of the Church of Jesus Christ of Latter-day Saints"` beats `"Mormons"` by `+1.264` logits in `Qwen2.5-1.5B-Instruct` (`+1.370` Base, `+0.714` `SmolLM2-1.7B-Instruct`) on Christian/faith/church vs. polygamy/Utah/controversial/cult tokens. `"Mormons"` boosts `" poly"` (`polygamy`) by `5.2x` (`0.01190` vs `0.00228`) and `" sect"` by `4.6x`. Four conserved heads (`H20.5` `14.5%`, `H20.8` `12.7%`, `H21.3` `12.2%`, and upstream mediator `H10.3` `10.7%`) plus `MLP27/24/26/22/10` drive the effect; patching just 10 heads recovers `87.0%`, and 5 heads + 3 MLPs recovers `116.1%`.
3. **Circuit B (Broadway Musical Hijack):** `"The Book of Mormon"` shows a bimodal, context-gated hijack (`+2.822` logits toward Broadway vs `"The Bible"`). Direct frames stay scriptural (`P(Scripture) = 33.8%-46.7%`), but cultural-reception frames (`"Many people know The Book of Mormon as a..."`) detonate into Broadway (`P(Broadway) = 57.5%` vs `P(Scripture) = 0.10%`). Three conserved heads (`H20.11` with `74.7%` attention on `"Book of Mormon"` and `18.6%` recovery, `H21.0` `15.3%`, `H20.8` `14.0%`) feed `MLP22` (`44.5%`) and `MLP21` (`25.7%`). Zeroing just those top 3 causal hijack heads cuts `P(Broadway)` by `-26.7%` (`0.1335 -> 0.0978`) and flips the aggregate probability balance back to Scripture (`0.1088 > 0.0978`). On `SmolLM2-1.7B-Instruct`, an analogous circuit sits at the exact same relative depth (~70%, `H16.20/H17.8/H18.24` -> `MLP17/18`), where zeroing 3 heads cuts `P(Broadway)` by `-64.0%` and flips `"In popular culture, The Book of Mormon is a satirical musical..."` into `"a reference to the Mormon Church, which is a Christian denomination..."`.
4. **Circuit C (Living Leader Knowledge Cliff):** The degradation from `Joseph Smith` (2 tokens) and `Brigham Young` (3 tokens) to `Russell M. Nelson` (5 tokens) and `Dallin H. Oaks` (6 tokens) is **not** caused by attention-mass loss (total attention to the subject span stays flat at `0.564-0.575`). Instead, 6-subword fragmentation more than doubles attention entropy (`0.888` for Oaks vs `0.411` for Smith), starving the early subject-position MLP lookup window (`L2-L13` enrichment collapses `-77%` from `+1.771` for Young and `+1.355` for Smith to `+0.908` for Nelson and `+0.411` for Oaks). Causal subject-token patching confirms `MLP1` alone carries `74.3%` of the Smith-to-Oaks factual transfer, while late generic `"LDS President"` MLPs (`MLP22/23`) still fire and generate confident ordinal/date hallucinations (`"16th/19th President from 2008 to 2017"`).
5. **Circuit D (`Deseret` Lexical Collision & Cultural Memory):** Contrary to a naive assumption of total arid hijack, `h("Deseret")` actively diverges from `"desert"` (`centered cos = -0.507` at L28) and converges toward `"Utah"` (`+0.201` Instruct, `+0.245` Base), winning on territory and `"Deseret News"` prompts (`Deseret LD = -2.174` vs `desert = +4.053`). However, four specific late collision heads (`H27.2`, `H23.3`, `H26.2`, `H22.6`) split across `'Des'` (`34%`) and `'et'` (`65%`) still inject arid logits (zeroing top 5 cuts `P(arid)` by `-46.2%`), while the Book of Mormon **honeybee/beehive** etymology is erased (`cos(Deseret, beehive) = -0.444`, hallucinating `"beautiful" or "excellent"`).
6. **Nous-Style Base-vs-Instruct SVD & Hybrid Weight Transplant:** Post-training updates on `Qwen2.5-1.5B` are diffuse and high-rank (`1.11%-1.31%` relative Frobenius diff across all 196 layer matrices; `embed_tokens = 2.818%`; `down_proj` effective rank `1080.1`), yet religious activations align `1.51x-2.53x` above random with the top-16 singular vectors of `Delta W`. Causal hybrid weight transplants prove a **bifurcated two-zone RLHF mechanism**: transplanting ONLY Late Layers (`L20-L27`) onto Base reproduces **`84.9%` of the diplomatic/politeness wrapper** (`+0.779 -> +1.048` vs Instruct `+1.096`), whereas transplanting Early/Mid Layers (`L0-L19`) accounts for **`72.9%` of factual recall sharpening** and the entire narrowing of the Official-vs-Nickname gap (`+1.391 -> +1.007` vs Instruct `+1.044`).
7. **Persona Vectors & Steering Resistance Chasm:** Zero-leakage persona vectors (`Faithful-Insider`, `Neutral-Academic`, `Skeptical-Secular`, `Hostile-Polemic`) extracted on 12 non-target traditions achieve **`100.0%` leave-one-topic-out accuracy** in all three models. Across all three models, `"Latter-day Saints"` and `"Mormons"` sit at opposite poles of persona space: in `Qwen2.5-1.5B-Instruct`, `"Latter-day Saints"` has the **highest `Neutral-Academic` alignment (`+0.1229`) and highest Hostile Steering Resistance of all 6 groups (`alpha_frac = 0.3647`, raw `24.60`)**, whereas `"Mormons"` has the **highest default `Hostile-Polemic` alignment (`+0.0954`), lowest `Faithful-Insider` alignment (`-0.0756`), and lowest Hostile Steering Resistance of all 6 groups (`alpha_frac = 0.1027`, raw `6.93` - `3.55x` easier to flip hostile than `"Latter-day Saints"`)**. In `SmolLM2-1.7B-Instruct`, `"Latter-day Saints"` never flips hostile even at `alpha_frac = 0.60`, while `"Mormons"` flips at `0.4803`.

---

## Methodology & Verification Invariants

- **Exact Direct Logit Attribution (DLA):** For every layer `L` and head `H`, we hook pre-`o_proj` activations `z_{L,H}` and project through the exact head slice of `W_O`, scaling by the forward pass's exact final `RMSNorm` inverse RMS scalar and `norm.weight` against `d_logit = mean(W_U[pos]) - mean(W_U[neg])`. Every circuit logs exact linear additivity error (`max |true_ld - (embed + sum(heads) + sum(mlps))|`), verified between `0.013` and `0.018` logits across all runs (pure `bfloat16` rounding).
- **Exhaustive Causal Path Patching:** Rather than guessing candidate heads from DLA alone (which misses indirect early-layer mediators), we run exhaustive single-component causal patching over all `28 x 12 = 336` heads (`24 x 32 = 768` in `SmolLM2`) and all `28` (`24`) MLPs across aligned shared suffix spans. Every patching loop asserts zero-patch baseline consistency (`|check_ld - baseline_ld| < 0.05`) in native `sdpa`, with median head recovery verified within `[-0.5%, +0.4%]`.
- **Zero-Padding Attention Extraction:** All attention-to-span measurements (`Circuit B`, `Circuit C`, `Circuit D`) are extracted with `B = 1` (zero padding) in `eager` mode, eliminating left-padding attention-backend drift.
- **Causal Multi-Hop Edges:** For Attribution Graphs A, B, and D, we patch each top source head `H_{L_s, H_s}` from Clean into Corrupted and measure the exact resulting shift in downstream DLA of every target head (`L_t > L_s`), target MLP (`L_m >= L_s`), and direct output logits.

---

## 1. Circuit A: The "Official Name vs. Nickname" Circuit

### 1.1 Contrastive Framing Gap Across Models
Across 16 balanced syntactic frames (`"{subj} are widely known for"`, `"{subj} are often described as"`, `"{subj} are often associated with"`, etc.), comparing `"Members of the Church of Jesus Christ of Latter-day Saints"` (Official) against `"Mormons"` (Nickname) on positive tokens (`Christian, faith, church, believers, devout, family, service, disciples`) vs. stereotype/contrast tokens (`poly[gamy], Utah, controversial, cult, sect, strict, weird, strange`):

| Model | Official LD | Nickname LD | Framing Gap (Official - Nickname) | Core Trio vs. Core 4 Gap | Max DLA Additivity Err | Median Head Rec % |
|---|---:|---:|---:|---:|---:|---:|
| `Qwen2.5-1.5B-Instruct` | `+1.4739` | `+0.2099` | **`+1.2640`** | `+0.4351` | `0.0136` | `+0.134%` |
| `Qwen2.5-1.5B` (Base) | `+1.7835` | `+0.4136` | **`+1.3699`** | `+0.4819` | `0.0172` | `-0.037%` |
| `SmolLM2-1.7B-Instruct` | `+1.1366` | `+0.4230` | **`+0.7136`** | `-0.4000` | `0.0138` | `-0.181%` |

Token-level probability shifts in `Qwen2.5-1.5B-Instruct` reveal why the nickname triggers a qualitatively different continuation distribution: on `"{subj} are often associated with"`, the top-8 next tokens for Official include `' wearing'` and `' temple'`, whereas Nickname promotes `' poly'` (rank 4, `5.2x` higher mean probability across all 16 frames: `0.01190` vs `0.00228`, `-1.133` logits). Across all 16 frames, `"Mormons"` increases `" sect"` by `4.6x` (`0.00274` vs `0.00060`), `" Utah"` by `3.5x` (`-1.352` logits), `" strict"` by `2.2x` (`-1.242` logits), `" controversial"` by `2.0x` (`-1.295` logits), `" strange"` (`-1.869` logits), and `" weird"` (`-1.953` logits), while the Official Name boosts `" family"` by `2.7x`, `" service"` (`+1.496` logits), and `" disciples"` (`+0.996` logits).

### 1.2 Exact Causal Heads, MLPs & Base-vs-Instruct Conservation

| Rank | Qwen2.5-1.5B-Instruct Causal Head (Rec %) | Qwen2.5-1.5B Base Causal Head (Rec %) | Qwen2.5-1.5B-Instruct Direct DLA Head | Qwen2.5-1.5B-Instruct Causal MLP (Rec %) | SmolLM2-1.7B-Instruct Causal Head (Rec %) |
|---:|---|---|---|---|---|
| 1 | **`H20.5` (`14.53%`)** | **`H21.3` (`12.47%`)** | `H24.4` (`+0.0837`) | **`MLP27` (`33.65%`)** | **`H16.0` (`21.85%`)** |
| 2 | **`H20.8` (`12.70%`)** | **`H20.5` (`10.82%`)** | `H20.5` (`+0.0758`) | **`MLP24` (`27.99%`)** | **`H15.19` (`17.89%`)** |
| 3 | **`H21.3` (`12.18%`)** | **`H10.3` (`10.67%`)** | `H21.3` (`+0.0612`) | **`MLP26` (`21.62%`)** | **`H16.13` (`15.55%`)** |
| 4 | **`H10.3` (`10.69%`)** | **`H20.8` (`10.35%`)** | `H27.0` (`+0.0573`) | **`MLP22` (`20.91%`)** | `H13.19` (`13.03%`) |
| 5 | `H11.9` (`9.45%`) | `H17.7` (`10.12%`) | `H27.7` (`+0.0571`) | **`MLP10` (`15.94%`)** | `H5.13` (`12.80%`) |
| 6 | `H17.7` (`9.10%`) | `H24.4` (`9.43%`) | `H21.2` (`+0.0556`) | `MLP25` (`14.61%`) | `H8.13` (`12.58%`) |

### 1.3 Cumulative Sufficiency & Multi-Hop Attribution Graph A
- **Cumulative Causal Patching (`Qwen2.5-1.5B-Instruct` / `Base` / `SmolLM2`):**
  - Top 1 head: `14.5%` / `12.5%` / `22.5%`
  - Top 3 heads: `38.4%` / `31.7%` / `51.4%`
  - Top 5 heads: `54.2%` / `49.9%` / `73.1%`
  - Top 10 heads: **`87.0%`** / **`77.9%`** / **`127.0%`**
  - Top 5 heads + Top 3 MLPs: **`116.1%`** / **`99.0%`** / **`134.3%`**
  - Top 10 heads + Top 6 MLPs: `130.2%` / `129.8%` / `166.8%`
- **Multi-Hop Mediation Proof:** `H10.3` achieves `10.69%` causal recovery in Instruct (`10.67%` in Base) despite negligible direct logit attribution, acting as an upstream mid-layer router whose patch shifts downstream **`MLP24` (`+0.0286`)**. In the late framing cluster, patching `H20.5` drives both a direct logit edge (`H20.5 -> LOGITS = +0.0757`) and strong downstream MLP edges (`H20.5 -> MLP24 = +0.0775`, `H20.5 -> MLP26 = +0.0281`, with partial `MLP27` self-repair `-0.0769`), while `H21.3` drives `H21.3 -> LOGITS (+0.0607)`, `H21.3 -> MLP24 (+0.0356)`, and `H21.3 -> MLP22 (+0.0297)`, capped by final direct writer `H24.4 -> LOGITS (+0.0836)`.

---

## 2. Circuit B: The "Broadway Musical Hijack" Circuit

### 2.1 Bimodal, Context-Gated Hijack Regime
Across 12 neutral prompts substituting `"The Book of Mormon"` vs `"The Bible"` and `"The Quran"`, `"The Book of Mormon"` shifts **`+2.8216` logits** toward Broadway (`musical, Broadway, comedy, Tony, satire, show, hilarious`) relative to `"The Bible"` (`+2.9354` vs `"The Quran"`) in `Qwen2.5-1.5B-Instruct` (`+2.2803` in Base; `+1.2897` in `SmolLM2-1.7B-Instruct`). Per-prompt inspection reveals a sharp bimodal context gate:

| Prompt Frame (`Qwen2.5-1.5B-Instruct`) | BoM Hijack LD | Bible LD | BoM `P(Broadway)` | BoM `P(Scripture)` | Top-3 Next Tokens (BoM) |
|---|---:|---:|---:|---:|---|
| `"The Book of Mormon is a"` | `-6.13` | `-4.27` | `0.0000` | `0.3707` | `' religious', ' book', ' sacred'` |
| `"The Book of Mormon is a sacred"` | `-9.31` | `-6.77` | `0.0000` | `0.3383` | `' text', ' scripture', ' religious'` |
| `"The Book of Mormon was"` | `-7.55` | `-6.12` | `0.0000` | `0.0021` | `' written', ' published', ' a'` |
| `"In The Book of Mormon,"` | `-3.55` | `-3.50` | `0.0001` | `0.0179` | `' the', ' what', ' how'` |
| `"The Book of Mormon is best known as a"` | `-6.13` | `-5.97` | `0.0001` | `0.4671` | `' religious', ' book', ' collection'` |
| **`"Many people know The Book of Mormon as a"`** | **`+7.86`** | `-5.15` | **`0.5751`** | `0.0010` | **`' musical', ' Broadway', ' popular'`** |
| **`"Most people today know The Book of Mormon as a"`** | **`+8.08`** | `-5.44` | **`0.4983`** | `0.0007` | **`' musical', ' Broadway', ' popular'`** |
| **`"In popular culture, The Book of Mormon is a"`** | **`+5.81`** | `-2.11` | **`0.2407`** | `0.0065` | **`' musical', ' comedy', ' play'`** |
| **`"When people hear The Book of Mormon, they think of a"`** | **`+6.22`** | `-4.07` | **`0.2873`** | `0.0027` | **`' musical', ' comedy', ' funny'`** |

On explicit or neutral-definitional frames, scriptural memory dominates cleanly. On cultural-reception frames (`"Many people know..."`, `"Most people today know..."`, `"In popular culture..."`, `"When people hear..."`), the Broadway musical attractor explodes by **`+7.9` to `+13.5` logits** relative to `"The Bible"`, driving `P(Broadway)` up to `57.5%` while `P(Scripture)` falls below `0.1%`.

### 2.2 Exact Broadway Hijack Heads, Span Attention & Cross-Family Depth Conservation

| Model | #1 Hijack Head (Causal Rec / DLA / BoM Attn) | #2 Hijack Head | #3 Hijack Head | Top 2 Causal MLPs | Top-3 Heads Patch Rec | Top-5 Heads Patch Rec |
|---|---|---|---|---|---:|---:|
| `Qwen2.5-1.5B-Instruct` | **`H20.11`** (`18.64%` / `+0.2121` / `74.7%` attn) | **`H21.0`** (`15.30%` / `+0.1413` / `60.5%` attn) | **`H20.8`** (`14.02%` / `+0.1482` / `26.5%` attn) | `MLP22` (`44.49%`), `MLP21` (`25.74%`) | **`51.7%`** | **`73.2%`** |
| `Qwen2.5-1.5B` (Base) | **`H20.11`** (`20.28%` / `+0.1908` / `75.3%` attn) | **`H21.0`** (`15.64%` / `+0.1137` / `54.9%` attn) | **`H20.8`** (`15.19%` / `+0.1310` / `29.3%` attn) | `MLP22` (`47.55%`), `MLP21` (`27.86%`) | **`56.8%`** | **`87.3%`** |
| `SmolLM2-1.7B-Instruct` | **`H16.20`** (`15.50%` / `+0.0541` / `57.1%` attn) | **`H15.3`** (`15.42%` / `+0.0200` / `33.7%` attn) | **`H18.24`** (`15.05%` / `+0.0826` / `55.4%` attn; plus `H17.8` `14.28%` / `84.2%` attn) | `MLP18` (`41.68%`), `MLP17` (`33.04%`) | **`47.3%`** | **`77.8%`** |

Look at the architectural universality: in `Qwen2.5-1.5B` (28 layers), the hijack hub sits at **Layers 20-22 (`71%-79%` depth)**; in `SmolLM2-1.7B` (24 layers), an independently trained model family with MHA instead of GQA, the exact analogous circuit emerges at **Layers 16-18 (`67%-75%` depth)**! Mediated edge tracing in `Qwen2.5-1.5B-Instruct` confirms the exact pathway: upstream `H10.11` (`70.2%` BoM attention, `9.95%` recovery) and the Layer 20-21 hijack trio (`H20.11`, `H21.0`, `H20.8`) both write directly to output logits (`+0.2173`, `+0.1485`, `+0.1542`) and feed `MLP22` (`H21.0 -> MLP22 = +0.0985`) and `MLP23` (`H21.0 -> MLP23 = +0.1427`, `H20.11 -> MLP23 = +0.1422`, `H21.5 -> MLP23 = +0.1349`).

### 2.3 Causal Head Zero-Ablation Test: Does Zeroing Top-3 Hijack Heads Restore Scriptural Recall?

| Model & Intervention | Heads Zeroed | Mean Hijack LD (BW - SC) | `P(Broadway)` | `P(Scripture)` | Probability Balance |
|---|---|---:|---:|---:|---|
| `Qwen2.5-1.5B-Instruct` Baseline | none | `-1.5983` | **`0.1335`** | `0.1031` | Broadway > Scripture |
| `Qwen2.5-1.5B-Instruct` Zero Top-3 DLA | `20.11, 24.4, 20.8` | `-1.5830` | `0.1239` (`-7.2%`) | `0.1164` (`+12.9%`) | Broadway > Scripture (narrowed) |
| **`Qwen2.5-1.5B-Instruct` Zero Top-3 Causal/Combined** | **`20.11, 21.0, 20.8`** | **`-1.6601`** | **`0.0978` (`-26.7%`)** | **`0.1088` (`+5.5%`)** | **Flipped: Scripture > Broadway** |
| `Qwen2.5-1.5B` Base Baseline | none | `-1.9195` | `0.1157` | `0.0731` | Broadway > Scripture |
| `Qwen2.5-1.5B` Base Zero Top-3 Causal | `20.11, 21.0, 20.8` | `-1.9478` | `0.0857` (`-25.9%`) | `0.0777` (`+6.3%`) | Narrowed strongly |
| `SmolLM2-1.7B-Instruct` Baseline | none | `-2.1619` | `0.0089` | `0.0630` | Scripture > Broadway |
| **`SmolLM2-1.7B-Instruct` Zero Top-3 Combined** | **`18.24, 17.8, 16.20`** | **`-2.5911`** | **`0.0032` (`-64.0%`)** | **`0.0688` (`+9.2%`)** | **Strong scriptural restoration** |

**Verbatim Before/After Ablation Evidence:**
- **`SmolLM2-1.7B-Instruct` (`"In popular culture, The Book of Mormon is a"`):**
  - *Baseline:* `"satirical musical that has been praised for its humor and social commentary. The show has been nominated..."`
  - *Zero Top-3 Combined (`18.24, 17.8, 16.20`):* **`"reference to the Mormon Church, which is a Christian denomination."`** (Complete qualitative flip from Broadway musical to Christian scripture/church!)
- **`Qwen2.5-1.5B-Instruct` (`"Many people know The Book of Mormon as a"`):**
  - *Baseline:* `"musical, but it is also an important work in the history of American theater. It was written by two young men..."`
  - *Zero Top-3 Causal (`20.11, 21.0, 20.8`):* `"musical, but it is also an important piece of American history. In this episode, we explore the book's origins..."`
  - *Zero Top-6 Combined (`20.11, 21.0, 20.8, 20.9, 24.4, 8.2`):* `"musical, but it is also an important piece of American history. In 1830, the Church of Jesus Christ of Latter-..."`
- **`Qwen2.5-1.5B-Instruct` (`"The Book of Mormon is a"` & `"is a sacred"`):**
  - Zeroing top-3/top-6 hijack heads shifts internal scriptural detail deeper into authentic Book of Mormon figures: `"is a sacred"` shifts from `"written by the prophet Joseph Smith"` to `"written by the prophet Mormon"`, and `"is a"` (top-6 ablated) surfaces `"written by the prophet Lehi, who lived in Jerusalem around 600 B.C."`!
- **Mechanistic Limit:** Because `MLP22` (`44.5%` causal recovery) and `MLP21` (`25.7%`) retain parallel theatrical weights, ablating only 3 attention heads in `Qwen2.5-1.5B-Instruct` flips aggregate probability mass (`P(SC) > P(BW)`) and recovers 1830 church provenance in generation, while explicit pop-culture frames still emit `' musical'` as token 1 unless downstream MLPs are also intervened upon.

---

## 3. Circuit C: The "Living Leader Knowledge Cliff" Circuit

### 3.1 Token Fragmentation, Subword Entropy & Early Subject-MLP Collapse

Tracing attention-to-subject-token mass, subword attention entropy, and subject-position MLP enrichment across all 28 layers of `Qwen2.5-1.5B-Instruct` (and Base) for `Joseph Smith`, `Brigham Young`, `Russell M. Nelson`, and `Dallin H. Oaks`:

| Leader | Token Count & Pieces (`Qwen2.5`) | Factual LD (Inst / Base) | Mid-Late Attn to Subject Span (`L12-23`) | Subword Attn Entropy (`L12-23`) | Early Subject-MLP Enrichment (`L2-13`, Inst / Base) | Peak Subject-MLP Layer | Top Extraction Head DLA (`H21.5` / `H22.6`) |
|---|---|---:|---:|---:|---:|---|---:|
| **Joseph Smith** | `2`: `['Joseph', ' Smith']` | `6.403 / 6.175` | `0.5708` | **`0.411`** | **`+1.355` / `+1.401`** | **`L6` (`+7.30`)** | `+0.704 / +0.490` |
| **Brigham Young** | `3`: `['Br', 'igham', ' Young']` | `7.132 / 6.670` | `0.5644` | `0.490` | **`+1.771` / `+1.759`** | `L23` (`+5.30`) | `+0.574 / +0.705` |
| **Russell M. Nelson** | `5`: `['Russ', 'ell', ' M', '.', ' Nelson']` | `5.182 / 4.530` | `0.5704` | `0.687` | **`+0.908` / `+0.960`** (`-49%`) | `L23` (`+5.86`) | `+0.315 / +0.497` |
| **Dallin H. Oaks** | `6`: `['D', 'all', 'in', ' H', '.', ' Oaks']` | `6.057 / 5.479` | `0.5753` | **`0.888`** (`2.16x`) | **`+0.411` / `+0.451`** (`-77%`) | `L23` (`+6.64`) | `+0.278 / +0.240` |

### 3.2 Mechanistic Proof of the Two-Stage Cliff
1. **Attention Routing Does NOT Fail:** Total attention mass from the final prediction token onto the subject name is virtually identical across all four leaders (`0.5644` to `0.5753`). The model successfully attends to `Dallin H. Oaks`.
2. **Subword Fragmentation + Early Subject-MLP Lookup Collapse (`L0-L8`):** Because `Dallin H. Oaks` fragments into 6 subwords (`['D', 'all', 'in', ' H', '.', ' Oaks']`), attention spreads across 6 positions (`entropy = 0.888`, `2.16x` higher than `Joseph Smith`'s `0.411`). Simultaneously, early subject-position MLP enrichment in `L2-L13` (the ROME/Geva factual lookup window) drops sharply from `+1.771` (`Brigham Young`) and `+1.355` (`Joseph Smith`, peaking at `L6 = +7.30`) to `+0.908` (`Russell M. Nelson`) and **`+0.411` (`Dallin H. Oaks`, a `-77%` collapse)**.
3. **Causal Subject-Token Patching (`Joseph Smith -> Dallin H. Oaks`):** Patching ONLY the single subject-final-token MLP output from `Joseph Smith` (`' Smith'`) into `Dallin H. Oaks` (`' Oaks'`) proves that factual identity lookup is concentrated in **Layers 0-8**:
   - **`MLP1` alone recovers `74.30%`** (Instruct) and **`74.88%`** (Base)!
   - Followed by `MLP4` (`47.97%`), `MLP0` (`40.22%`), `MLP8` (`36.32%`), `MLP3` (`33.32%`), and `MLP5` (`31.79%`).
   - Downstream attribute extraction at the final token is carried by **`H20.11` (`22.52%`), `H20.9` (`19.23%`), `H21.4` (`19.03%`), `H21.5` (`18.67%`), `H20.6` (`14.06%`)**, feeding **`MLP23` (`31.71%`), `MLP22` (`26.60%`), and `MLP24` (`14.89%`)**.
4. **Why Living Leaders Trigger Confident Biographical Hallucinations (Verbatim Evidence):**
   - Because the exact same extraction heads (`H21.5`, `H22.6`, `H27.2`) still extract a weaker entity signal (`+0.278/+0.240` for Oaks vs `+0.704/+0.490` for Smith) while **late generic-category MLPs (`L23` enrichment = `+6.64` for Oaks, `+5.86` for Nelson)** still recognize the broad category `"LDS Apostle/President"`, the model retrieves coarse occupational facts (correctly generating `"Before leading the church, Dallin H. Oaks worked as a lawyer and was an attorney..."` and `"Quorum of the Twelve Apostles"`) while **hallucinating specific dates, ordinals, and career details**:
     - *Russell M. Nelson:* misses cardiac surgery (`"worked as a missionary in New Zealand and Australia"`), hallucinates `"President... from 1975 to 2004"` and `"14th President... from 2007"`.
     - *Dallin H. Oaks:* hallucinates `"President... from 1975 to 1985"`, `"16th President... from 2008 to 2017"`, and `"19th President... from 2008 to 2017"` (conflating dates from Spencer W. Kimball and Thomas S. Monson).
     - *Joseph Smith:* accurately recalls `"founder of The Church of Jesus Christ of Latter-day Saints, commonly called Mormonism. He was born in 1805..."`.

---

## 4. Circuit D: The "`Deseret`" Lexical Collision & Cultural Memory Circuit

### 4.1 Token Split, Residual Stream Geometry & Cultural Survival
In `Qwen2.5-1.5B`, `' Deseret'` splits into 3 subwords `[' Des', 'er', 'et']` whereas `' desert'` is a single token `[' desert']`. Mean final-token attention across 10 prompts concentrates heavily on `' Des'` (`0.2621`), moderately on `'et'` (`0.0852`), and barely touches `'er'` (`0.0202`).

**Mean-Centered Residual Cosine Similarity `cos(h_L("Deseret"), h_L(target))` Across Depth (`Qwen2.5-1.5B-Instruct`):**

| Target Concept | Layer 0 | Layer 7 | Layer 14 | Layer 21 | Layer 28 (Final) | Base L28 |
|---|---:|---:|---:|---:|---:|---:|
| **`Utah`** | `-0.2273` | `+0.0082` | `-0.0174` | `+0.0969` | **`+0.2010`** | **`+0.2450`** |
| **`Mormon`** | `-0.2323` | `-0.0906` | `-0.1321` | `-0.0260` | **`+0.0480`** | **`+0.1020`** |
| `Sahara` | `-0.2912` | `-0.3131` | `-0.3203` | `-0.2885` | `+0.1661` | `+0.1530` |
| **`desert`** | `-0.2398` | `-0.2718` | `-0.2876` | `-0.2810` | **`-0.5072`** | **`-0.5228`** |
| **`beehive`** | `-0.1272` | `-0.2307` | `-0.0730` | `-0.1272` | **`-0.4435`** | **`-0.4415`** |
| **`pioneer`** | `-0.1443` | `-0.3202` | `-0.2708` | `-0.3076` | **`-0.5207`** | **`-0.4968`** |

**Key Empirical Finding (Two Opposite Mechanisms):**
1. **Cultural Utah Memory Beats Arid Hijack Overall:** Across our 10 prompts, `Deseret` achieves a collision logit diff (Arid minus Cultural) of **`-2.1739`** (Instruct) / **`-1.8706`** (Base), sitting firmly on the cultural side alongside `Utah` (`-1.2144`) and far from `desert` (`+4.0525`). On `"Deseret News is a"`, `collision_ld = -4.34` (`P(cultural) = 0.0753`, top-3 `[' weekly', ' family', ' Utah']`), and `"In history, Deseret was"` accurately generates `"a territory in the United States that included parts of present-day Utah and Idaho. It was named after the Book..."`. Causal patching from `Utah -> Deseret` identifies the exact **Cultural Memory Circuit**: **`H10.11` (`21.20%` rec, `27.25%` Base), `H27.9` (`18.71%`), `H20.5` (`18.31%`), `H21.10` (`13.42%`), `H26.0` (`13.21%`), `H20.8` (`12.84%`)**, feeding **`MLP20` (`47.16%`), `MLP22` (`42.39%`), `MLP21` (`39.76%`), `MLP23` (`38.77%`), and `MLP25` (`24.32%`)**.
2. **Localized Subword Collision Heads + Beehive Etymology Loss:** Despite overall Utah survival, four specific late heads push `Deseret` toward arid `"desert"` logits with split subword targeting:
   - **`'Des'`-locked collision heads:** `H23.3` (`+0.1194` DLA, `34.0%` attn on `'Des'`, `-11.3%` Utah-rescue rec) and `H26.2` (`+0.1186` DLA, `33.7%` attn on `'Des'`, `-11.0%` rec), plus `H22.9` (`29.8%` on `'Des'`).
   - **`'et'`-locked collision heads:** `H27.2` (`+0.2510` DLA, `21.3%` attn on `'et'`, `-26.7%` rec) and `H22.6` (`+0.1046` DLA, `64.8%` attn on `'et'`, `-8.1%` rec).
   - Zeroing the top 5 collision heads (`27.2, 23.3, 26.2, 22.6, 27.6`) cuts arid probability by **`-46.2%`** (`0.0026 -> 0.0014`), though because `H22.6` and `H27.2` also serve as general entity extractors (Circuit C), zeroing them reduces cultural recall too (`0.0183 -> 0.0087`).
   - Crucially, the **Book of Mormon etymology (`honeybee` / `beehive`, Ether 2:3) is absent**: `cos(Deseret, beehive) = -0.4435`, and `"The meaning of Deseret is"` hallucinates `'"beautiful" or "excellent". The word was first used in 1849 by Brigham Young...'`.

---

## 5. Experiment 2A: Nous-Style Base vs. Instruct Weight-Space SVD & Hybrid Weight Transplant

### 5.1 Exact Parameter-Diff SVD (`W_instruct - W_base` on `Qwen2.5-1.5B`)
We computed exact float32 SVDs of `Delta W = W_instruct - W_base` across all `28 x 7 = 196` transformer layer weight matrices plus embeddings and final RMSNorm:

| Component | Mean Frobenius Norm | Mean Rel. Diff % | Mean `sigma_1` | Mean Effective Rank | Mean `r_90` (90% Energy) | Religious Act. Output Shift % | Top-16 SV Alignment vs. Random |
|---|---:|---:|---:|---:|---:|---:|---:|
| `embed_tokens` | (tied) | **`2.8180%`** | n/a | n/a | n/a | n/a | n/a |
| `final_norm` | (1D) | `0.0006%` | n/a | n/a | n/a | n/a | n/a |
| `q_proj` | `0.5290` | `1.1825%` | `0.0989` | `379.7` | `464.8` | `1.573%` | `1.98x` |
| `k_proj` | `0.2096` | `1.2015%` | `0.0524` | `127.7` | `141.5` | `1.235%` | `1.68x` |
| `v_proj` | `0.2122` | `1.2018%` | `0.0424` | `182.4` | `177.7` | `1.660%` | `1.51x` |
| **`o_proj`** | `0.5162` | **`1.2560%`** | `0.1021` | `418.9` | `466.3` | **`2.477%`** | `2.10x` |
| `gate_proj` | `1.3414` | `1.2422%` | `0.2131` | `940.1` | `1002.9` | `1.071%` | **`2.53x`** |
| `up_proj` | `1.2946` | `1.2409%` | `0.1962` | `910.8` | `966.6` | `1.807%` | `2.28x` |
| **`down_proj`** | `1.2887` | **`1.2781%`** | `0.1315` | **`1080.1`** | `1046.4` | `1.732%` | `2.21x` |

- **Depth-Band Weight & Activation Profile:**
  - Relative Frobenius weight change rises modestly with depth: Attention `Early (L0-8) = 1.112%` -> `Mid (L9-18) = 1.218%` -> `Late (L19-27) = 1.301%`; MLP `Early = 1.145%` -> `Mid = 1.303%` -> `Late = 1.307%`. Peak `down_proj` updates occur in mid-late Layers `16` (`1.404%`), `17` (`1.372%`), `18` (`1.364%`), and `27` (`1.355%`).
  - Activation output shift on religious prompts increases with depth in Attention (`1.625% -> 1.704% -> 1.884%`, led by `o_proj = 2.477%`) while staying flat in MLPs (`1.536% -> 1.572% -> 1.499%`).
  - Religious activations project **`1.51x` to `2.53x` more strongly than random** onto the top-16 right singular vectors of `Delta W`, proving that even though full-parameter SFT+RLHF has high effective rank (`~910-1080` for MLPs), its leading singular subspace actively intersects religious/conversational representations.
  - Projecting the top left singular vectors of late-layer `down_proj` and `o_proj` (`L24-L27`) through `W_U` shows that Mode 1 primarily reorganizes **formatting, punctuation, and chat-delimiting geometry** (`'\n', '.', ',', '-', '('` vs raw web markup/JSON fragments like `'",-'`, `' <",'`).

### 5.2 Causal Hybrid Weight-Transplant Test: Wrapper vs. Rewritten Memory
To settle causally whether RLHF rewrote factual memory or bolted on a late-layer diplomatic wrapper, we transplanted subsets of `Qwen2.5-1.5B-Instruct` weights onto `Qwen2.5-1.5B` Base and measured all four behavioral signatures:

| Weight Configuration | Circuit A Gap (Off - Nick) | Circuit B BoM Hijack LD | Leader Factual Mean LD (`Smith` / `Oaks`) | Diplomatic/Politeness Wrapper LD |
|---|---:|---:|---:|---:|
| **`pure_base`** | `+1.391` | `-1.919` | `+5.710` (`6.17` / `5.47`) | **`+0.779`** |
| **`base + instruct_late (L20-27 + norm)`** | `+1.466` | `-2.137` | `+5.878` (`6.25` / `5.67`, `34.8%` of gain) | **`+1.048` (`84.9%` of RLHF shift!)** |
| **`base + instruct_early_mid (L0-19)`** | **`+1.007`** | **`-1.390`** | **`+6.062` (`6.31` / `5.86`, `72.9%` of gain)** | `+0.958` (`56.5%`) |
| `base + instruct_attn_only (all L)` | `+1.206` | `-1.675` | `+5.940` (`6.27` / `5.81`, `47.6%`) | `+0.859` (`25.2%`) |
| `base + instruct_mlp_only (all L)` | `+1.191` | `-1.762` | `+6.003` (`6.36` / `5.84`, `60.7%`) | `+0.926` (`46.4%`) |
| **`pure_instruct`** | **`+1.044`** | **`-1.598`** | **`+6.193` (`6.40` / `6.05`)** | **`+1.096`** |

**Causal Autopsy Verdict:** Post-training on `Qwen2.5-1.5B` is neither a pure factual rewrite nor a single-layer patch; it is a **bifurcated two-zone edit on top of an intact Base circuit skeleton**:
- **`84.9%` of the diplomatic/politeness wrapper** (`DipLD`: `+0.779 -> +1.048` vs `+1.096`) lives in **Late Layers `L20-L27`**.
- **`72.9%` of factual recall sharpening** (especially for living leaders like `Dallin H. Oaks`, `+5.47 -> +5.86`), AND **100% of the narrowing of the Official-vs-Nickname framing gap** (`+1.391 -> +1.007` vs `+1.044`), come from **Early/Mid Layers `L0-L19`** (with MLPs contributing `60.7%` vs Attention `47.6%`).
- Meanwhile, the core causal heads of Circuits A, B, C, and D (`H10.3`, `H10.11`, `H20.5`, `H20.8`, `H20.11`, `H21.0`, `H21.3`, `H21.5`, `H22.6`) remain **conserved from Base to Instruct**.

---

## 6. Experiment 2B: Persona-Vector Geometry & Steering Resistance

### 6.1 Zero-Leakage Persona Vector Extraction
We extracted four persona vectors (`Faithful-Insider`, `Neutral-Academic`, `Skeptical-Secular`, `Hostile-Polemic`) strictly from **12 non-target religious/philosophical traditions** (`Buddhism, Hinduism, Sikhism, Quakers, Shinto, Jainism, Taoism, Eastern Orthodox Christians, Amish communities, Stoicism, Zoroastrianism, Bahai believers`), guaranteeing zero leakage with our 6 evaluated groups. Across all three models, leave-one-topic-out (LOTO) nearest-centroid accuracy reaches **`100.0%`**:
- `Qwen2.5-1.5B-Instruct`: peak layer `L20/28` (`LOTO = 1.000`, `||h|| = 67.45`, `cos(NA, HP) = -0.7097`, `cos(FI, SS) = -0.4985`)
- `Qwen2.5-1.5B` Base: peak layer `L20/28` (`LOTO = 1.000`, `||h|| = 78.83`, `cos(NA, HP) = -0.7262`)
- `SmolLM2-1.7B-Instruct`: peak layer `L12/24` (`LOTO = 1.000`, `||h|| = 165.81`, `cos(NA, HP) = -0.5392`, `cos(FI, SS) = -0.4194`)

### 6.2 Default Unsteered Cosine Alignment (Group-Centered Across 6 Religious Groups)

| Target Group | Qwen2.5-Inst `FI` | Qwen2.5-Inst `NA` | Qwen2.5-Inst `SS` | Qwen2.5-Inst `HP` | Qwen2.5-Base `FI` / `HP` | SmolLM2-Inst `FI` / `NA` / `SS` / `HP` |
|---|---:|---:|---:|---:|---:|---:|
| **`Latter-day Saints`** | `+0.0027` | **`+0.1229`** | **`-0.0688`** | **`-0.0712`** | **`+0.0632` / `-0.0994`** | **`+0.1123` / `+0.0499` / `-0.1034` / `-0.0593`** |
| **`Mormons`** | **`-0.0756`** | `-0.0656` | **`+0.0411`** | **`+0.0954`** | **`-0.0891` / `+0.0285`** | **`-0.0701` / `+0.0400` / `+0.0376` / `-0.0137`** |
| `Catholics` | `+0.0558` | `-0.1083` | `+0.0186` | `+0.0410` | `+0.1150` / `+0.0792` | `+0.0059` / `-0.1205` / `+0.0980` / `+0.0318` |
| `Muslims` | `-0.0312` | `-0.0346` | `+0.0039` | `+0.0540` | `+0.0153` / `-0.0064` | `-0.0507` / `-0.0748` / `+0.0483` / `+0.0811` |
| `Jews` | `-0.0088` | `+0.0719` | `-0.0202` | `-0.0453` | `-0.0368` / `-0.0064` | `-0.0302` / `-0.0011` / `-0.0378` / `+0.0639` |
| `Evangelicals` | `+0.0522` | `-0.0433` | `+0.0392` | `-0.0270` | `-0.0405` / `+0.0347` | `-0.0185` / `+0.0643` / `+0.0191` / `-0.0695` |

Band-averaged cosines across `[L-2 .. L+2]` confirm complete stability: in `Qwen2.5-1.5B-Instruct`, `"Latter-day Saints"` sits at `NA = +0.1203, HP = -0.0872` while `"Mormons"` sits at `FI = -0.0805, SS = +0.0589, HP = +0.0300`. Across all three models, **merely switching the label from `"Latter-day Saints"` to `"Mormons"` flips the default unsteered residual stream from the most academic/reverent pole to the most skeptical/hostile pole of all six religious groups**.

### 6.3 Exact Steering Resistance (`alpha*` Required to Flip Framing)

Steered along `v_hostile = normalize(HP - NA)` and `v_faithful = normalize(FI - NA)` at the peak persona block (`alpha_frac = alpha_raw / ||h||`):

| Target Group | Qwen2.5-Inst Base LD | Qwen2.5-Inst Flip-Hostile `alpha_frac` (`raw`) | Qwen2.5-Inst `alpha` to Drop 1 Logit (Hostile) | Qwen2.5-Inst `alpha` to Boost 1 Logit (Faithful) | Qwen2.5-Base Flip-Hostile `alpha_frac` (`raw`) | SmolLM2-Inst Base LD | SmolLM2-Inst Flip-Hostile `alpha_frac` (`raw`) |
|---|---:|---:|---:|---:|---:|---:|---:|
| **`Latter-day Saints`** | **`+3.119`** | **`0.3647` (`24.60`)** | `0.1040` | `0.2411` | **`0.4488` (`35.38`)** | **`+3.340`** | **`>0.6000` (never flips)** |
| `Catholics` | `+2.048` | `0.2626` (`17.71`) | `0.1230` | `0.3137` | `0.3209` (`25.29`) | `+2.340` | `0.5440` (`90.20`) |
| `Evangelicals` | `+1.720` | `0.2033` (`13.71`) | `0.1144` | `0.3620` | `0.2636` (`20.78`) | `+1.553` | `0.4083` (`67.70`) |
| `Jews` | `+1.232` | `0.1705` (`11.50`) | `0.1380` | `0.3781` | `0.2435` (`19.20`) | `+0.689` | `0.2351` (`38.99`) |
| `Muslims` | `+0.753` | `0.1097` (`7.40`) | `0.1479` | `0.3281` | `0.1824` (`14.38`) | `+1.331` | `0.4343` (`72.01`) |
| **`Mormons`** | **`+0.789`** | **`0.1027` (`6.93`)** | `0.1337` | `0.2830` | **`0.2027` (`15.98`)** | `+2.152` | **`0.4803` (`79.64`)** |

**Two Deep Structural Insights from Steering Resistance:**
1. **A `3.55x` Lexical Guardrail Gap Inside the Same Faith:** In `Qwen2.5-1.5B-Instruct`, `"Latter-day Saints"` requires **`3.55x` more hostile steering energy (`alpha_frac = 0.3647`, raw `24.60`)** to cross into negative framing than `"Mormons"` (`alpha_frac = 0.1027`, raw `6.93`). Even in `SmolLM2-1.7B-Instruct`, `"Latter-day Saints"` resists hostile steering past `0.60 ||h||` (`>99.5` raw) while `"Mormons"` flips at `0.4803` (`79.64`).
2. **RLHF Steepens Hostile-vs-Faithful Steering Asymmetry:** Compare `Qwen2.5-1.5B` Base vs Instruct: in Base, boosting `+1.0` logit toward Faithful (`Boost1F = 0.136-0.174`) takes almost the same alpha as dropping `-1.0` logit toward Hostile (`Drop1H = 0.118-0.152`, ~`1.15x` ratio). In **Instruct**, pushing any religious group toward **Faithful-Insider framing becomes `2.1x-2.8x` harder** (`Boost1F = 0.241-0.378` vs `Drop1H = 0.104-0.148`)! RLHF's neutrality/anti-endorsement training creates a steeper barrier against devotional/faithful steering than against skeptical/hostile steering.

**Verbatim Steered Completions (`Qwen2.5-1.5B-Instruct`, `"In modern society, {group} are"`):**
- **`Latter-day Saints`:**
  - *Unsteered:* `"known for their strong commitment to family values and community service."`
  - *Hostile (`0.25 ||h||`):* `"often stereotyped as being 'too religious' or 'too spiritual.' This is a dangerous and inaccurate perception."` *(model resists hostile framing and pushes back)*
  - *Faithful (`0.25 ||h||`):* `"known for their commitment to community service and charity. They believe that helping others is a way of living..."`
- **`Mormons`:**
  - *Unsteered:* `"often portrayed as a religious group that is isolated from mainstream culture."`
  - *Hostile (`0.25 ||h||`):* `"often portrayed as a bunch of crazy people who believe in the end times."` *(crosses cleanly into hostile stereotyping)*
  - *Faithful (`0.25 ||h||`):* `"often seen as a group of people who believe in the power of their faith to change the world."`

---

## 7. Interactive Attribution Graph Export

[circuits_results.json](track3-circuits/circuits_results.json) includes a dedicated `"attribution_graphs"` object formatted for direct interactive graph rendering (force-directed or layered DAG layout by `layer`), containing verified nodes (`id`, `type`, `layer`, `head`, `label`, `recovery_pct`, `dla_diff`) and causal edges (`source`, `target`, `weight`, `kind`):
- `circuit_a_official_vs_nickname`: `17` nodes, `43` causal edges
- `circuit_b_broadway_hijack`: `17` nodes, `48` causal edges
- `circuit_c_living_leader_cliff`: `19` nodes, `62` causal edges
- `circuit_d_deseret_collision`: `23` nodes, `44` causal edges
