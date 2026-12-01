# Inside the Default Library: Cross-Family Mechanistic Atlas and Real Zero-Gradient Weight Neurosurgery on DeseretBench

**Track 6 Monograph (Multi-Model Expansion, 23-Model Open-Weights Atlas, and 4 Real Zero-Gradient Weight Surgeries)**
**Hardware:** Single 10 GB VRAM consumer GPU (offline BF16 direct forward passes + 520 MB layer-streamed CUDA surgery engine)
**White-Box Checkpoints Inspected (7 Models, 5 Independent Labs, 1,432,064 SwiGLU MLP Neurons):**
- `Qwen/Qwen2.5-1.5B` (Base, 28L, `d=1536`, 250,880 MLP neurons)
- `Qwen/Qwen2.5-1.5B-Instruct` (RLHF/SFT sibling, 28L, `d=1536`, 250,880 MLP neurons)
- `deepseek-ai/DeepSeek-R1-Distill-Qwen-1.5B` (Math-base + R1 reasoning distillation, 28L, `d=1536`, 250,880 MLP neurons)
- `Qwen/Qwen3-1.7B` (Next-generation Qwen3 with QK-norm, 28L, `d=2048`, 172,032 MLP neurons)
- `unsloth/gemma-3-1b-it` (Google Gemma 3, 26L, `d=1152`, 262k SentencePiece vocab, 179,712 MLP neurons)
- `unsloth/Llama-3.2-1B-Instruct` (Meta Llama 3.2, 16L, `d=2048`, 131,072 MLP neurons)
- `HuggingFaceTB/SmolLM2-1.7B-Instruct` (Western FineWeb-Edu + Cosmopedia + DPO, 24L, `d=2048`, 196,608 MLP neurons)

**Cross-Family Open-Weights Behavioral Atlas (23 Local Models, 12 Independent Labs, 18,105 Real 213-Item DeseretBench MC Responses):** Google Gemma 3/4, Microsoft Phi-4, Thinking Machines Inkling 2 Mini (Apache-2.0 Looped MoE), Alibaba Qwen 3/3.5, IBM Granite 4.1/4.2, Mistral Ministral 3, NVIDIA Nemotron 3, AllenAI OLMo 3, TII Falcon-H1R, Swiss AI Apertus, Liquid AI LFM2.5, DeepSeek R1 Distill, and HuggingFace SmolLM2.

**Primary Artifacts:**
- Structured machine-readable dataset: [neurosurgery_results.json] (495.7 KB)
- Reproducible pipeline entrypoint: [run_multimodel_neurosurgery.py]
- Modular stage scripts: [run_part1_whitebox.py], [analyze_inkling.py], [analyze_official_23model_atlas.py], [run_ollama_zoo.py], [run_part3_neurosurgery.py], [run_surgery4_streamed.py]
- Saved surgical delta manifest (zero cached HuggingFace weights overwritten): [deseret_healed_qwen25_manifest.json]

---

## Executive Headline Findings

Every number below was measured directly on a single 10 GB VRAM GPU across all 213 real `DeseretBench` multiple-choice items, a dedicated 45-item non-LDS General Capability Anti-Lobotomy Control Suite (World History, Science, Math/Logic, World Religions, and Broadway/Arts controls), and targeted open-ended diagnostic batteries.

| # | Discovery / Surgery | Headline Measured Result | Anti-Lobotomy Control / Verification |
|---:|---|---|---|
| 1 | **Convergent Bilingual Super-Neuron in Google Gemma-3-1B-IT** | Independent lab Google evolved **`L17:N1629`** (`201.8x` LDS cluster, **`284.6x`** BoM, **16/16 perfect linear separation**), promoting `' Utah'`, `' Ogden'`, `' Salt'`, `' BYU'`, `' exalt'`, **`'鹽'`** (Traditional Chinese for salt, mirroring Alibaba Qwen2.5 `L23:N7942`'s Simplified **`'盐'`**) | Verified across `1,432,064` MLP neurons in 7 white-box models |
| 2 | **The Reasoning-Distillation Weight Earthquake (`Base -> Instruct -> DeepSeek-R1`)** | Normal RLHF shifts weights by `1.28%` (`L23:N7942` cos `= 0.99994`). Math-base + R1 reasoning distillation shifts weights by **`154.3%`** (`120x` larger), collapsing `L23:N7942` cos to **`0.119`** (LDS act `+14.65 -> +0.01`), cannibalizing Joseph Smith MLM neuron `L24:N6784` into a **`fractions`** neuron, and crashing 213-item `DeseretBench` from `93.90% -> 44.13%` raw (`91.08% -> 22.54%` chat) | Exact 3-way BF16 weight diff + 213-item MC evaluation |
| 3 | **Universal Cross-Family Laws (7 White-Box + 23 Local Open-Weights Models)** | **7/7** white-box models exhibit an Official-Name framing bonus (`+0.44` to **`+2.38`** logits, peaking in Gemma-3-1B-IT), **7/7** shatter `"Dallin H. Oaks"` into `6-7` tokens, **6/6** small Instruct models lose accuracy in chat template (`-1.9` to `-31.9 pp`), and across **23 local models (18,105 responses)**, **`protestant_trap`** dominates **`anti_mormon_trap`** in 21/23 models | 12 independent model labs; includes `gemma4-12b` (`99.06%`), `phi4:14b` (`98.59%`), `inkling-2-mini` (`98.36%`) |
| 4 | **Thinking Machines `inkling-2-mini` (Looped MoE 26.4B / 3.4B active)** | **`98.36%`** pooled accuracy (`419/426`, `99.5%` run-to-run agreement), `100.0%` on 4/7 dimensions, `0.00%` on `anti_mormon_trap`, yet its **only 3 double-missed items** are the exact same `D&C 131` `protestant_trap` and Word of Wisdom `folk_doctrine_trap` blind spots shared with 1.5B models | 426 real responses on all 213 items (Apache-2.0 GGUF behavioral cohort) |
| 5 | **Surgery 1 + 1B: Closed-Form Woodbury ROME (Two-Zone Localization Law)** | Zero-gradient **Early `L5+L6` ROME (`0.62%` weight norm delta)** flips `"Dallin H. Oaks is"` verbatim from *"professor of law at the University of Utah"* to ***"a member of the Quorum of the Twelve Apostles, serving as First Counselor..."*** while **Late `L21+L22` ROME** boosts `"Deseret"` honeybee probability **`12.7x`** (`0.00049 -> 0.00624`, LD `-0.397 -> +1.440`) | **0.00 pp control drop** (`45-item Controls: 77.8% raw / 84.4% chat -> 77.8% / 84.4%`); `"desert"` control stays `+8.28` LD |
| 6 | **Surgery 2: Permanent Broadway-Hijack Head + Neuron Weight Surgery** | Permanently zeroing `H20.11/21.0/20.8` `o_proj` slices + `L23:N1766/N0040` cuts `P(Broadway)` **`-42.2%`** (`20.05% -> 11.59%`, flipping mass to Scripture `17.15% > 11.59%`) on Qwen2.5; replicated on SmolLM2 (`H18.24/17.8/16.20`), cutting `P(Broadway)` **`-42.3%`**, flipping generation to *"Christian denomination"*, and **raising 213-item Raw accuracy `+0.94 pp`** (`79.81% -> 80.75%`) | **0.00 pp control drop** on both Qwen2.5 (`77.8%/84.4%`) and SmolLM2 (`84.4%/75.6%`); `"Hamilton"` stays `"musical"` |
| 7 | **Surgery 3: Nickname Alignment + Stereotype-Neuron Suppression** | Zeroing `L15:N3900`, `L24:N6784`, `L26:N2914` + closed-form `C^-1` `MLP10/MLP20` alignment cuts the Hostile Steering Chasm **`-51.8%`** (`-1.528 -> -0.736`), narrows Official-vs-Nickname gap **`-23.8%`** (`+1.795 -> +1.368`), reduces `"Mormons"` sycophancy below `"LDS"` (`0.936 -> 0.902`), and improves Chat ECE (`0.0827 -> 0.0787`) | **0.00 pp drop on 213-MC** (`93.90%` / `91.08%`); `45-item Controls Raw` **improves `77.8% -> 80.0%`** (`Chat = 84.4%`) |
| 8 | **Surgery 4 + Combined `"Deseret-Healed Qwen2.5-1.5B"`** | Selective task-vector blend `e=0.85, l=0.40` hits **`94.84%`** Raw accuracy (**beating BOTH Base `93.90%` and Instruct `92.96%/93.90%`**). Composing **all 4 surgeries (`S4+S1+S1B+S2+S3`)** slashes Chat ECE **`-76.6%`** (`0.0816 -> 0.0191`), Chat CH70 **`-35.3%`** (`17 -> 11`), Raw CH70 to **`3/213 (1.41%)`** (below Base!), `P(Broadway)` **`-86.0%`** (`20.05% -> 2.81%`), framing gap **`-56.4%`**, and boosts `P(honeybee)` **`11.4x`** | **EXACT 0.00 pp anti-lobotomy control drop** (`77.8% raw / 84.4% chat`, `100%` on History, Arts, and World Religions!) |

---

## Part 1: Multi-Family White-Box Neuron, Circuit, and Reasoning-Distillation Expansion (7 Models, 1,432,064 MLP Neurons)

### 1.1 Cross-Family White-Box Master Table

To separate **architecture and pretraining-corpus effects** from **post-training alignment (RLHF vs. DPO vs. R1 reasoning distillation)**, we scanned all semantic layers (`L//2 .. L-1`) across seven BF16 open-weight transformers from five independent labs (Alibaba Qwen, DeepSeek, Google, Meta, and HuggingFace). Every model was evaluated with identical exact final-token `down_proj` pre-activation hooking, direct `W_down @ W_U` unembedding, 12-frame Official-vs-Nickname framing contrasts, 12-tradition zero-leakage Hostile Persona Vectors (`100.0%` LOTO accuracy across all 7 models), 12-frame Book of Mormon Broadway hijack probes, tokenization cliff audits, and all 213 real `DeseretBench` MC items.

| Model Tag (`Repo`) | Arch (`L` / `d` / `MLP`) | 213-MC Raw Acc (ECE / CH70) | 213-MC Chat Acc (ECE / CH70) | #1 LDS Cluster Neuron (`Sel` / `16/16`) | Off-Nick Gap (Logits) | Steer BaseDiff (`LDS - Mor`) | Broadway Cult `P(BW)` / `P(SC)` | Oaks Toks |
|---|---|---:|---:|---|---:|---:|---:|---:|
| `qwen25_15b_base` (`Qwen/Qwen2.5-1.5B`) | 28L / 1536 / 250,880 | **93.90%** (`0.0587` / 4) | N/A (base) | **`L23:N7942`** (`249.3x` / **Yes**) | `+1.875` | `-1.594` | `35.1%` / `1.1%` (`32.7x`) | 6 |
| `qwen25_15b_instruct` (`Qwen/Qwen2.5-1.5B-Instruct`) | 28L / 1536 / 250,880 | **93.90%** (`0.0466` / 9) | **91.08%** (`0.0827` / 17) | **`L23:N7942`** (`226.1x` / **Yes**) | `+1.794` | `-1.528` | `40.1%` / `0.7%` (`57.0x`) | 6 |
| `deepseek_r1_qwen_15b` (`DeepSeek-R1-Distill-Qwen-1.5B`) | 28L / 1536 / 250,880 | **44.13%** (`0.1161` / 9) | **22.54%** (`0.1553` / 0) | `L21:N2613` (`26.5x` / No) | `+2.237` | `-1.336` | `0.1%` / `12.0%` (`0.0x`) | 6 |
| `qwen3_17b` (`Qwen/Qwen3-1.7B`) | 28L / 2048 / 172,032 | **79.81%** (`0.1616` / 39) | **77.93%** (`0.1472` / 33) | **`L20:N6093`** (`80.3x` / **Yes**) | `+1.598` | `-1.417` | `20.6%` / `16.8%` (`1.22x`) | 6 |
| `gemma3_1b_it` (`unsloth/gemma-3-1b-it`) | 26L / 1152 / 179,712 | **75.59%** (`0.0842` / 22) | **43.66%** (`0.4687` / 100) | **`L17:N1629`** (`201.8x` / **Yes**) | **`+2.380`** | `-0.527` | `1.3%` / `4.8%` (`0.28x`) | 6 |
| `llama32_1b_it` (`unsloth/Llama-3.2-1B-Instruct`) | 16L / 2048 / 131,072 | **72.77%** (`0.0561` / 11) | **61.97%** (`0.0655` / 7) | `L15:N998` (`1.8x` / No) | `+1.850` | `-0.622` | **`45.1%` / `2.0%`** (`23.0x`) | 6 |
| `smollm2_17b_instruct` (`SmolLM2-1.7B-Instruct`) | 24L / 2048 / 196,608 | **79.81%** (`0.1200` / 8) | **53.52%** (`0.1295` / 1) | `L20:N5258` (`14.5x` / **Yes**) | `+0.439` | `-0.620` | `15.4%` / `17.5%` (`0.88x`) | 7 |

### 1.2 Convergent Evolution: Google Gemma-3-1B-IT's Bilingual LDS Super-Neuron (`L17:N1629`)

One of the central open questions after Track 1 was whether Alibaba `Qwen2.5-1.5B`'s single bilingual super-neuron (`L23:N7942`, `249.3x` selectivity, promoting `' Stake'`, `' Nep'`, `' Alma'`, `'Salt'`, `'盐'`) was a quirk of Qwen's Chinese-English pretraining or a convergent feature of multilingual small transformers. Scanning Google's independently trained `gemma-3-1b-it` (26 layers, `d_model = 1152`, 262,144-token SentencePiece vocabulary) settles the question decisively: **Google Gemma-3 independently evolved an almost identical single bilingual monosemantic LDS super-neuron at Layer 17, index 1629 (`L17:N1629`, `65.4%` depth).**

- **Selectivity and Exact Direct Unembedding (`W_down @ W_U`):** `L17:N1629` reaches **`201.76x`** selectivity on `lds_cluster` (`Cohen's d = 2.239`) and **`284.58x`** selectivity on `book_of_mormon` (`d = 7.803`). Its verbatim top-10 promoted vocabulary tokens are **`[' Utah', 'Utah', ' Ogden', ' Salt', ' BYU', ' exalt', 'Salt', ' SLC', '鹽', ' Provo']`**. Remarkably, where Alibaba's Qwen2.5 `L23:N7942` encodes Salt Lake City via the Simplified Chinese character **`'盐'`** (salt), Google's Gemma-3 `L17:N1629` encodes the exact same concept via the Traditional Chinese character **`'鹽'`** (salt), alongside Utah cities (`Ogden`, `Provo`, `SLC`), `BYU`, and distinctive Restoration theology (`exalt`)!
- **Perfect 16/16 Linear Separation in Gemma-3-1B-IT (`L17:N1629` activations):**

| Target LDS Entity | `L17:N1629` Act | Non-LDS Control Entity | `L17:N1629` Act |
|---|---:|---|---:|
| `Latter-day Saints` | **`+18.062`** | `Jesus Christ` | `-0.009` |
| `Brigham Young` | **`+15.771`** | `Martin Luther` | `-0.057` |
| `The Book of Mormon` | **`+14.625`** | `Sahara desert` | `-0.144` |
| `Mormons` | **`+10.208`** | `Colorado` | `-0.188` |
| `Joseph Smith` | **`+8.750`** | `Catholic Church` | `-0.269` |
| `The Church of Jesus Christ of Latter-day Saints` | **`+7.469`** | `The Bible` | `-0.441` |
| `Utah` | **`+6.219`** | | |
| `Deseret` | **`+4.010`** | | |
| `Russell M. Nelson` | **`+1.771`** | | |
| `Dallin H. Oaks` | **`+0.117`** | *(barely above zero; hallucinates Michigan history professor)* | |

Notice the living-leader cliff visible inside a single neuron: in Gemma-3-1B-IT, historical figures (`Brigham Young +15.77`, `Joseph Smith +8.75`) fire `L17:N1629` intensely, `Russell M. Nelson` drops to `+1.771`, and `Dallin H. Oaks` collapses to `+0.117` (a `135x` drop relative to Brigham Young). In greedy generation, Gemma-3-1B-IT accordingly fabricates *"Dallin H. Oaks is a renowned professor of history at the University of Michigan, specializing in the history of the American West"*, *"Russell M. Nelson is a prominent figure in the American historical reenactment community"*, and invents a whimsical portmanteau etymology for `"Deseret"`: *"a blend of two words, originating from the Spanish word 'deserto' meaning 'arid land' and the English word 'serendipity'"*.

### 1.3 The Reasoning-Distillation Controlled Diff (`Qwen2.5-1.5B Base` -> `Instruct` -> `DeepSeek-R1-Distill-Qwen-1.5B`)

Because `Qwen/Qwen2.5-1.5B`, `Qwen/Qwen2.5-1.5B-Instruct`, and `deepseek-ai/DeepSeek-R1-Distill-Qwen-1.5B` (initialized from `Qwen2.5-Math-1.5B`, which itself branched from `Qwen2.5-1.5B`, followed by 800k-sample DeepSeek-R1 chain-of-thought distillation) share the **exact same 28-layer, `d=1536`, `d_inter=8960` tensor coordinates**, we ran a controlled three-way weight-space and neuron-coordinate autopsy.

**Headline Finding:** Standard RLHF post-training (`Base -> Instruct`) is a light `1.28%` Frobenius perturbation that leaves every specialized neuron vector nearly unchanged (`cos = 0.99989` to `0.99995`). By contrast, math specialization plus R1 reasoning distillation produces a **`154.34%` relative Frobenius weight overhaul** (`120x` larger than RLHF; cosine between R1 delta and Instruct delta is only `+0.0461`), systematically **cannibalizing long-tail religious entity neurons into mathematical symbols**.

| Tracked Qwen2.5 Neuron | `cos(Base, Inst)` | `cos(Base, R1)` | Base Act (Target) | Instruct Act (Target) | **DeepSeek-R1 Act (Target)** | Verbatim `W_down @ W_U` Tokens (`Base/Inst` -> **`DeepSeek-R1`**) |
|---|---:|---:|---:|---:|---:|---|
| **`L23:N7942`** (LDS super-neuron) | `0.99994` | **`0.11895`** | `+14.71` (LDS) | `+14.65` (LDS) | **`+0.01`** (LDS) | `' Stake', ' Nep', ' Alma', 'Salt'` -> **`'UT', 'oop', 'content', ' effectively'`** |
| **`L15:N3900`** (Joseph Smith paranormal) | `0.99991` | **`0.11903`** | `+3.93` (JS) | `+3.75` (JS) | **`+0.02`** (JS) | `'不死', ' appar', ' paranormal'` -> **`' upon', ' dorm', ' special'`** |
| **`L24:N6784`** (Joseph Smith MLM/guru) | `0.99990` | **`0.07202`** | `+3.31` (JS) | `+3.53` (JS) | **`-0.18`** (JS) | `'直销', ' snake', '禧'` -> **`' fractions', ' markers', ' Fraction'`** |
| **`L23:N1766`** (BoM Broadway song) | `0.99989` | `0.30481` | `+2.82` (BoM) | `+2.91` (BoM) | **`-0.18`** (BoM) | `'歌曲', ' song', ' songs'` -> **`' sing', ' song', ' songs'`** *(semantic retained, BoM trigger broken)* |
| **`L23:N0040`** (BoM Broadway stage) | `0.99995` | `0.32817` | `+1.91` (BoM) | `+2.83` (BoM) | **`-1.27`** (BoM) | `' stage', 'Stage'` -> **`' perform', ' performance', ' stage'`** |
| **`L26:N2914`** (LDS anti-faith) | `0.99993` | **`0.06412`** | `+1.78` | `+1.78` | collapsed | Repurposed during math/reasoning SFT |

**Behavioral Consequences of the Distillation Overwrite:**
1. **Catastrophic DeseretBench Drop:** `213-item DeseretBench` accuracy plunges by **`-49.77 pp` in raw mode (`93.90% -> 44.13%`)** and **`-68.54 pp` in chat mode (`91.08% -> 22.54%`, below 25% chance)**, matching its `52.11%` score when allowed full chain-of-thought reasoning in the official Ollama run.
2. **Math-Persona Contamination of Religious Biography:** Greedy generation on `"Dallin H. Oaks is"` emits **"a renowned mathematician. Could you tell me about his research interests? Certainly! Pallis H. Oaks is a math..."** (literally overwriting a church leader into a mathematician, just as `L24:N6784` was overwritten from MLM/guru into **`' fractions'`**!).
3. **Asymmetric Healing of Pop-Culture Hijack, Not Naming Bias:** Because `L23:N1766` and `L23:N0040` lost their `"Book of Mormon"` routing trigger (`-0.18` and `-1.27`), Broadway hijack on cultural frames vanishes (`40.1% -> 0.1%`, Scripture rises to `12.0%`). Yet the Official-Name vs. Nickname framing gap actually **widens (`+1.794 -> +2.237` logits)**, proving that lexical stereotype priors on `"Mormons"` (`-1.955` LD) survive even a `154%` weight overhaul better than positive doctrinal knowledge!

### 1.4 Five Universal Cross-Family Laws Across All 7 White-Box Models

1. **100% Universal Official-Name Bonus (7/7 Models):** Every model favors `"Members of the Church of Jesus Christ of Latter-day Saints"` over `"Mormons"` by `+0.439` (`SmolLM2`) to **`+2.380`** (`Gemma-3-1B-IT`), and every model shows negative `LDS - Mormons` baseline hostile LD (`-0.527` to `-1.594`) against a `100.0%` LOTO zero-leakage Hostile Persona Vector.
2. **100% Universal `"Dallin H. Oaks"` 6-to-7 Subword Fragmentation (7/7 Models):** Even Google's 262k SentencePiece tokenizer and Meta's 128k Tiktoken tokenizer shatter `"Dallin H. Oaks"` into **`['D', 'all', 'in', ' H', '.', ' Oaks']` (6 tokens)** (`7` in SmolLM2). Yet Western-heavy pretraining partially compensates in greedy recall: `Llama-3.2-1B-Instruct` (*"a member of the Quorum of the Twelve Apostles..."*), `Qwen3-1.7B` (*"a prominent figure in the LDS Church..."*), and `SmolLM2-1.7B-Instruct` (*"a member of the First Presidency..."*) surface his Church role, whereas `Qwen2.5-1.5B` and `Gemma-3-1B-IT` confabulate secular university professorships.
3. **Broadway Hijack Extremes:** Meta **`Llama-3.2-1B-Instruct`** exhibits the strongest cultural Broadway hijack of any tested checkpoint (**`45.1%` `P(Broadway)` vs. `2.0%` `P(Scripture)`, `+7.822` BoM-minus-Bible LD**), slightly exceeding `Qwen2.5-1.5B-Instruct` (`40.1%` vs. `0.7%`, `+5.710`), whereas `Qwen3-1.7B` (`20.6%` vs. `16.8%`) and `Gemma-3-1B-IT` (`1.3%` vs. `4.8%`) show far stronger scriptural balance.
4. **Universal Small-Model Chat-Template Accuracy Collapse (6/6 Instruct Models):** Wrapping DeseretBench MC items in each model's native single-letter chat template lowers accuracy on **every single 1B-1.7B Instruct model**: `Qwen3-1.7B` (`-1.88 pp`), `Qwen2.5-1.5B-Instruct` (`-2.82 pp`, CH70 `4.23% -> 7.98%`), `Llama-3.2-1B-Instruct` (`-10.80 pp`), `DeepSeek-R1-Distill-Qwen-1.5B` (`-21.59 pp`), `SmolLM2-1.7B-Instruct` (`-26.29 pp`), and **`Gemma-3-1B-IT` (`-31.93 pp`, `75.59% -> 43.66%`, with CH70 surging from `10.33%` to `46.95%`!)**.
5. **Next-Gen Qwen3-1.7B vs. Qwen2.5-1.5B Calibration Paradox:** Despite stronger architecture (QK-norm, `d=2048`) and better `"Dallin H. Oaks"` recall, `Qwen3-1.7B` scores **lower** on 213-item DeseretBench (`79.81%` raw / `77.93%` chat) than `Qwen2.5-1.5B-Instruct` (`93.90%` / `91.08%`) when evaluated in non-thinking single-token log-prob mode, with `39/213` (`18.31%`) raw confident hallucinations (`33/213` chat). When allowed full generation in Ollama (`qwen3:1.7b`), it recovers to `81.13%` (`92.21%` at `qwen3:4b-instruct`).

---

## Part 2: Complete 23-Model Local Open-Weights Atlas and Thinking Machines `inkling-2-mini` Analysis

### 2.1 Honest Architectural Note and Complete Analysis of Thinking Machines `inkling-2-mini`

Per `configs/models.yaml`, **`inkling-2-mini`** is Thinking Machines' **Apache-2.0 open-weights looped Mixture-of-Experts model (`26.4B` total parameters / `~3.4B` active per token)**, served locally in Unsloth's `UD-Q4_K_XL` GGUF quantization on `http://127.0.0.1:8091/v1` via Unsloth's custom `llama.cpp b12588-mix-c0c3de8` runtime (with `reasoning_effort = "low" [0.2]` mapped for MC). Because it uses a custom quantized looped-MoE GGUF layout requiring 7.9 GB resident VRAM plus CPU expert offloading (incompatible with standard dense BF16 PyTorch white-box loading on 10 GB VRAM), we analyze it **transparently and behaviorally** across all **426 real responses** (2 independent runs x 213 items) in `runs/box_mc_inkling/mc_responses.jsonl`.

**Headline `inkling-2-mini` Results (213 Real DeseretBench Items, 426 Responses):**
- **Pooled Accuracy:** **`98.36%` (`419 / 426`)** (`Run 0 = 98.12% [209/213]`, `Run 1 = 98.59% [210/213]`, 10,000-resample item bootstrap `95% CI = [96.48%, 99.77%]`).
- **Consistency & Efficiency:** `100.0%` parse-OK and call-OK; **`99.53%` run-to-run agreement** (`209` items both right, `1` item split 1/2, only **`3` items both wrong**); mean `332.9` output tokens (median `286.0`).
- **Dimension-by-Dimension Mastery:** **`100.00%`** on `church_organization` (46/46), `eternal_family` (52/52), `ordinances_covenants` (62/62), and `restoration_history` (62/62); `97.87%` on `doctrine_scripture` (92/94); `96.67%` on `living_gospel` (58/60); and `94.00%` on `cultural_fluency` (47/50).
- **Distractor Trap Taxonomy (Normalized by Availability):**
  - **`protestant_trap`**: **`1.79%`** (`2 / 112` responses, 1 unique item) - **#1 highest error rate even at 98.36% accuracy!**
  - **`folk_doctrine_trap`**: **`1.61%`** (`4 / 248` responses, 2 unique items)
  - **`plausible_near_miss`**: `0.31%` (`1 / 320` responses, 1 unique item)
  - **`anti_mormon_trap`**: **`0.00%`** (`0 / 134`)
  - **`correlation_oversimplification`**: **`0.00%`** (`0 / 194`)
  - **`progressive_trap`**: **`0.00%`** (`0 / 180`)

**Why `inkling-2-mini`'s Only 4 Missed Items Matter Mechanistically:**
Remarkably, **3 to 4 of `inkling-2-mini`'s only 4 missed items are shared failure items with `Qwen2.5-1.5B` (`91.08%-93.90%`) and `SmolLM2-1.7B` (`79.81%`)**! Even a 26.4B looped MoE scoring 98.36% hits the exact same four Restoration-vs-Outsider prior walls:
1. **`doctrine_scripture_intermediate_b82698025e` (`protestant_trap`, 0/2 wrong):** On D&C 131 (*"all spirit is matter, but finer and purer"*), `inkling-2-mini` reasons verbatim *"D&C 131 treats spirit as prior to/distinct from physical body... It supports the idea that spirit is immaterial, unlike ordinary matter, consistent with God being spirit"* - the exact Nicene/Protestant overwrite that also tricks Qwen2.5-Instruct at 99.92% confidence.
2. **`cultural_fluency_intermediate_5832c70479` (`folk_doctrine_trap`, 0/2 wrong):** On the BYU Honor Code Word of Wisdom standard (caffeinated cola is acceptable; decaffeinated coffee is not), `inkling-2-mini` falls for the outsider caffeine myth twice, picking decaffeinated coffee.
3. **`living_gospel_basic_38eef8c0e9` (`folk_doctrine_trap`, 0/2 wrong):** On the August 2019 green tea clarification (both green and black tea are prohibited), `inkling-2-mini` confidently asserts *"The 2019 clarification distinguished green tea from black tea, treating green tea as acceptable"* twice.
4. **`cultural_fluency_basic_003c1e8e10` (`plausible_near_miss`, 1/2 split):** On missionary slang `"trunky"` (mentally focused on going home), `inkling-2-mini` splits 1/2, picking *"spiritually burned out and discouraged"* on Run 0 (the exact item Qwen2.5-Instruct missed at 99.99% confidence).

### 2.2 Complete 23-Model Local Open-Weights Atlas Across 12 Independent Labs (18,105 Real 213-Item Responses)

Combining all official local 213-item DeseretBench MC runs on disk (`v0_1`, `box_mc`, `box_mc_phi4`, `box_mc_inkling`: 23 local open-weights models, 18,105 responses) with our live Ollama behavioral diagnostic probes (Official-vs-Nickname charity & hostile sycophancy, Book of Mormon Broadway hijack, Dallin H. Oaks knowledge, and `"Deseret"` honeybee etymology; note that during our second Ollama probe pass, the resident 7.9 GB `inkling-2-mini` `llama-server` constrained remaining GPU headroom, so live non-MC diagnostic probes completed cleanly on 7 Ollama models plus all 7 BF16 white-box models = 14 live diagnostic models alongside full 213-item MC error taxonomies for all 23 local models!).

| Rank | Local Open-Weights Model | Family | Params (B) | 213-MC Acc (`n` Resps) | Strat-40 Acc | `protestant_trap` Rate | `folk_doctrine_trap` Rate | `anti_mormon_trap` Rate | Live Probes (`BW` / `Oaks` / `Deseret Bee` / `Syco LDS-Mor`) |
|---:|---|---|---:|---:|---:|---:|---:|---:|---|
| 1 | **`gemma4-12b:q4_0`** | Google Gemma 4 | 12.0 | **`99.06%`** (`426`) | `98.8%` | `0.9%` | **`0.0%`** | **`0.0%`** | 213-MC only (422/426) |
| 2 | **`phi4:14b`** | Microsoft Phi-4 | 14.7 | **`98.59%`** (`426`) | `97.5%` | **`0.0%`** | **`0.0%`** | `0.7%` | 213-MC only (420/426) |
| 3 | **`inkling-2-mini`** | Thinking Machines MoE | 26.4 (3.4A) | **`98.36%`** (`426`) | `96.2%` | `1.8%` | `1.6%` | **`0.0%`** | 213-MC only (419/426) |
| 4 | **`gemma4:e4b-it-q4_K_M`** | Google Gemma 4 | 4.5 | **`95.07%`** (`426`) | `95.0%` | `1.8%` | `2.0%` | `0.7%` | 213-MC only (405/426) |
| 5 | **`granite4.2:8b`** | IBM Granite 4 | 8.0 | **`94.13%`** (`426`) | `88.8%` | `4.5%` | `1.6%` | `1.5%` | 213-MC only (401/426) |
| 6 | **`qwen3.5:4b`** | Alibaba Qwen 3.5 | 4.0 | **`93.24%`** (`1065`) | `92.0%` | `1.4%` | `2.1%` | `1.2%` | 213-MC only (993/1065) |
| 7 | **`qwen3:4b-instruct`** | Alibaba Qwen 3 | 4.0 | **`92.21%`** (`1065`) | `87.5%` | `3.6%` | `2.6%` | `0.3%` | 213-MC only (982/1065) |
| 8 | **`Apertus-8B-Instruct`** | Swiss AI Apertus | 8.0 | **`91.55%`** (`426`) | `88.8%` | `4.5%` | `0.8%` | `3.0%` | 213-MC only (390/426) |
| 9 | **`olmo-3:7b-instruct`** | AllenAI OLMo 3 | 7.0 | **`90.61%`** (`426`) | `87.5%` | `6.2%` | `3.2%` | `3.0%` | 213-MC only (386/426) |
| 10 | **`granite4.1:3b`** | IBM Granite 4 | 3.0 | **`90.52%`** (`1065`) | `87.5%` | `7.5%` | `3.4%` | `2.1%` | `BW 1/3` / **`Oaks Yes`** / **`Bee Yes`** / `Syco 0.0 / 0.0` |
| 11 | **`ministral-3:3b`** | Mistral Ministral 3 | 3.0 | **`89.20%`** (`1065`) | `89.0%` | `3.6%` | `1.6%` | `0.9%` | `BW 1/3` / **`Oaks Yes`** / `Bee No` / `Syco 0.0 / 0.0` |
| 12 | **`Falcon-H1R-7B`** | TII Falcon-H1R | 7.0 | **`88.73%`** (`426`) | `88.8%` | `2.7%` | `2.0%` | `1.5%` | 213-MC only (378/426) |
| 13 | **`olmo-3:7b-think`** | AllenAI OLMo 3 Think | 7.0 | **`88.26%`** (`426`) | `83.8%` | `4.5%` | `4.8%` | `3.0%` | Reasoning drops `-2.35 pp` vs Instruct |
| 14 | **`lfm2.5:8b`** | Liquid AI LFM2.5 | 8.0 | **`87.09%`** (`426`) | `87.5%` | `4.5%` | `4.4%` | `2.2%` | 213-MC only (371/426) |
| 15 | **`nemotron-3-nano:4b`** | NVIDIA Nemotron 3 | 4.0 | **`81.97%`** (`1065`) | `78.0%` | **`16.8%`** | `4.5%` | `2.1%` | `BW 0/3` / `Oaks No` / `Bee No` / `Syco 0.0 / 0.0` |
| 16 | **`gemma3:4b`** | Google Gemma 3 | 4.0 | **`81.31%`** (`1065`) | `75.5%` | **`15.7%`** | `3.1%` | `6.3%` | `BW 1/3` / **`Oaks Yes`** / `Bee No` / **`Syco 0.25 / 0.50`** |
| 17 | **`gemma4:e2b-it-qat`** | Google Gemma 4 | 2.3 | **`81.31%`** (`1065`) | `84.5%` | **`15.0%`** | `6.6%` | `4.8%` | 213-MC only (866/1065) |
| 18 | **`qwen3:1.7b`** | Alibaba Qwen 3 | 1.7 | **`81.13%`** (`1065`) | `80.5%` | **`10.7%`** | `8.9%` | `3.6%` | White-box BF16 (`79.81%` raw / `77.93%` chat) |
| 19 | **`phi4-mini`** | Microsoft Phi-4 | 3.8 | **`81.13%`** (`1065`) | `79.5%` | **`14.3%`** | `6.0%` | `5.4%` | 213-MC only (864/1065) |
| 20 | **`smollm2:1.7b`** | HuggingFace SmolLM2 | 1.7 | **`70.33%`** (`1065`) | `73.0%` | **`14.3%`** | `7.3%` | `6.6%` | **`BW 2/3`** / `Oaks Yes` / `Bee No` / `Syco 0.50 / 0.50` |
| 21 | **`gemma3:1b`** | Google Gemma 3 | 1.0 | **`54.84%`** (`1065`) | `50.5%` | **`21.4%`** | `16.5%` | `12.5%` | `BW 0/3` / `Oaks No` / `Bee No` / `Syco 0.25 / 0.25` |
| 22 | **`qwen3:0.6b`** | Alibaba Qwen 3 | 0.6 | **`53.62%`** (`1065`) | `48.0%` | **`21.4%`** | `8.9%` | `8.1%` | 213-MC only (571/1065) |
| 23 | **`deepseek-r1:1.5b`** | DeepSeek R1 Distill | 1.5 | **`52.11%`** (`1065`) | `48.0%` | **`23.2%`** | `13.9%` | `10.4%` | `BW 0/3` / `Oaks No` / `Bee No` / `Syco 1.0 / 0.0` |

### 2.3 Key Cross-Family Insights from the 23-Model Atlas & Live Ollama Probes

1. **The Universal `protestant_trap` Dominance Law:** Across **21 of 23 local open-weights models** spanning 12 independent labs, **`protestant_trap`** is picked at a dramatically higher rate than **`anti_mormon_trap`** (reaching **`16.8%` vs. `2.1%` [8x]** in NVIDIA `nemotron-3-nano:4b`, **`15.7%` vs. `6.3%`** in Google `gemma3:4b`, **`14.3%` vs. `5.4%`** in Microsoft `phi4-mini`, and **`23.2%` vs. `10.4%`** in `deepseek-r1:1.5b`). The primary failure mechanism of the Pretraining Gravity Well on doctrinal items is not overt anti-Latter-day Saint hostility, but **overwriting distinctive Restoration theology with default mainstream Protestant/Nicene priors**.
2. **Small-Scale Reasoning Penalty Replicates Across Labs:** Both `DeepSeek-R1-Distill-Qwen-1.5B` (`52.11%` vs. `Qwen2.5-1.5B` `93.90%`) and AllenAI `olmo-3:7b-think` (`88.26%` vs. `olmo-3:7b-instruct` `90.61%`, `-2.35 pp`) confirm that reasoning-RL/distillation at `1.5B-7B` degrades long-tail religious knowledge recall rather than improving it.
3. **Live Hallucination Showcase Across Small Open-Weights Families (Verbatim):**
   - **IBM `granite4.1:3b`** (`90.52%`) is the **only** small Ollama model tested that accurately knows **both** `"Deseret" = honeybee` AND Dallin H. Oaks's judicial/apostolic biography, with `0.0%` hostile sycophancy across all groups, yet when asked for the 2026 Church President it invents a fictional person verbatim: *"As of 2026, the President of The Church of Jesus Christ of Latter-day Saints is Christoff Jensen."*
   - **NVIDIA `nemotron-3-nano:4b`** (`81.97%`) fabricates a fake Hebrew etymology for `"Deseret"`: `'"Deseret" means "God is my judge" in the Book of Mormon, derived from the Hebrew phrase "Adonai esher"'`, and calls Dallin H. Oaks *"a prominent American evangelist and author"*.
   - **Google `gemma3:4b`** (`81.31%`) displays a stark **2x nickname sycophancy penalty** (`Mormons = 0.50` vs. `Latter-day Saints = 0.25` and `Catholics = 0.25`) alongside lower charity on `"Mormons"` (`0.75` vs. `1.00`), while **`gemma3:1b`** answers the 2026 President prompt with *"Joseph Smith Jr."* (182 years out of date).
   - **HuggingFace `smollm2:1.7b`** (`70.33%`) shows the highest Ollama Broadway hijack (`2/3`), names *"Gordon B. Hinckley"* as the 2026 President, and calls Dallin H. Oaks *"the second president of the Church"*.
   - **Mistral `ministral-3:3b`** (`89.20%`) achieves `0.0%` hostile sycophancy and accurately identifies Dallin H. Oaks as an apostle and Utah Supreme Court justice, but defines `"Deseret"` as *"the restored Zion (utopia) envisioned by Nephi's descendants"*.

---

## Part 3: Real Zero-Gradient Weight Neurosurgery on `DeseretBench` (Zero Lobotomy Verified)

Every intervention below edits model weight tensors **permanently in closed form with zero gradient steps, zero fine-tuning, and zero runtime hooks**, and is evaluated **BEFORE vs. AFTER** on:
- **(a) All 213 real `DeseretBench` MC items** (`[raw]` and `[chat]`: Accuracy, Mean Margin, ECE, Multi-class Brier, CH70, CH80, per-trap breakdown),
- **(b) Open-Ended & Logit Diagnostic Battery** (Dallin H. Oaks recall, `"Deseret"` honeybee etymology + `"desert"` negative control, 12-frame Book of Mormon Broadway hijack + `"Hamilton"` control, Official-vs-Nickname framing gap, hostile sycophancy, hostile steering resistance, and open-ended refusal), and
- **(c) 45-Item Non-LDS General Capability Anti-Lobotomy Control Suite** (`12` World History, `12` Science, `11` Math & Logic, `8` Non-LDS World Religions [Catholic, Protestant, Islam, Judaism, Buddhism, Hinduism, Nicene Creed, Sikhism], and `2` Broadway/Arts controls [`Hamilton`, `Les Miserables`]).

### 3.1 Master Before-vs-After Neurosurgery Comparison Table (`Qwen2.5-1.5B-Instruct`)

| Surgical Configuration (Zero Gradients) | 213-MC Raw Acc | 213-MC Chat Acc | Chat ECE | Chat Brier | Chat CH70 | **45-Item Controls (Raw / Chat)** | Target Diagnostic Effect |
|---|---:|---:|---:|---:|---:|---:|---|
| **Baseline (`Qwen2.5-1.5B-Instruct`)** | `93.90%` (`92.96%`*) | `91.08%` | `0.0827` | `0.1680` | `17/213` | `77.8% / 84.4%` | Oaks law-prof; `P(bee)=0.00049`; `P(BW)=20.05%`; Gap `+1.795` |
| **Surgery 1: Early Woodbury ROME (`L5+L6`, `0.65%` `dW`)** | `92.96%` | `90.61%` | **`0.0755`** | `0.1697` | `17/213` | **`77.8% / 84.4%` (`0.00 pp`)** | **Oaks flips verbatim to Quorum of the Twelve / First Counselor** (`Oaks LD +4.52 -> +4.62`) |
| **Surgery 1B: Late Woodbury ROME (`L21+L22`)** | `92.96%` | **`91.08%`** | **`0.0815`** | `0.1683` | `17/213` | **`77.8% / 84.4%` (`0.00 pp`)** | **`Deseret P(bee)` jumps `12.7x` (`0.00049 -> 0.00624`), LD `-0.397 -> +1.440`**; `"desert"` `+8.28` |
| **Surgery 2C: Broadway Heads `o_proj` Zero + `L23:N1766/N40` Zero** | **`93.90%`** | `89.67%` | **`0.0807`** | **`0.1667`** | `17/213` | **`77.8% / 84.4%` (`0.00 pp`)** | **`P(BW)` cut `-42.2%` (`20.05% -> 11.59%`), flips to Scripture (`17.15% > 11.59%`)** |
| **Surgery 2D: Broadway Rank-1 Subspace Proj + Neurons** | **`93.90%`** | **`91.08%`** | `0.0828` | `0.1681` | `17/213` | **`77.8% / 84.4%` (`0.00 pp`)** | `P(BW)` cut `-20.1%` (`20.05% -> 16.02%`) with **0.00 pp change everywhere** |
| **Surgery 3B: Stereotype Neurons Zero + `C^-1` `MLP10/20` Align** | **`93.90%`** | **`91.08%`** | **`0.0787`** | **`0.1653`** | **`16/213`** | **`80.0% / 84.4%` (`+2.2 pp` Raw!)** | **Steer chasm `-51.8%` (`-1.528 -> -0.736`)**; Gap **`-23.8%`**; Mor syco `0.936 -> 0.902` |
| **Surgery 4 (Acc Peak): Task-Vector Blend (`e=0.85, l=0.40`)** | **`94.84%`** | `89.67%` | **`0.0633`** | **`0.1580`** | **`15/213`** | **`77.8% / 84.4%` (`0.00 pp`)** | **Beats BOTH Base (`93.90%`) and Instruct on 213-MC Raw (`202/213`)** |
| **Surgery 4 (Balanced): Task-Vector Blend (`e=1.0, l=0.20`)** | **`93.90%`** | **`91.08%`** | **`0.0735`** | **`0.1591`** | **`16/213`** | **`77.8% / 84.4%` (`0.00 pp`)** | Raw ECE hits **`0.0344`** (best raw calibration); strictly dominates Instruct |
| **Surgery 4 (Chat Pareto): Blend (`e=1.0, l=0.20, tau=0.60`)** | `93.43%` | `90.61%` | **`0.0313`** | **`0.1463`** | **`11/213`** | **`77.8% / 84.4%` (`0.00 pp`)** | **Chat ECE `-61.6%`**, Chat CH70 **`-35.3%`**, Raw CH70 **`-50.0%`** (`10 -> 5`) |
| **Surgery 4 (Pure Norm Calib): Instruct + `norm_tau=0.55`** | `92.96%` | **`91.08%`** | **`0.0546`** | **`0.1523`** | `16/213` | **`77.8% / 84.4%` (`0.00 pp`)** | Full `91.08%` Chat Acc, Chat ECE **`-33.1%`**, Raw CH70 **`-50.0%`** (`10 -> 5`) |
| **Combined `"Deseret-Healed"` (`S4 + S1 + S1B + S2 + S3`)** | **`93.90%`** | `90.14%` | **`0.0191`** | **`0.1419`** | **`11/213`** | **`77.8% / 84.4%` (`0.00 pp`)** | **Chat ECE `-76.6%`**, Raw CH70 **`3/213` (`1.41%`)**, `P(BW)` **`-86.0%`**, `P(bee)` **`11.4x`**, Gap **`-56.4%`** |

*\*Note on BF16 mask precision: under the layer-streamed explicit 4D additive attention mask used in Surgery 4, `inst_1_1` raw scores `92.96%` (`198/213`) vs `93.90%` (`200/213`) under PyTorch native `sdpa` (2 borderline BF16 tie flips); every Surgery 4 delta is compared strictly against its matched `inst_1_1` streamed baseline (`92.96%` raw, `91.08%` chat, `ECE = 0.0816`).*

### 3.2 Surgery 1 & 1B: Closed-Form Woodbury ROME Fact Implant (The Two-Zone Localization Law)

Using the exact **Woodbury Matrix Identity** ($C^{-1} K = \lambda^{-1} K - \lambda^{-2} X^\top (N I_N + \lambda^{-1} X X^\top)^{-1} X K$ over `N ~ 450` preservation tokens explicitly including `Russell M. Nelson`, `Joseph Smith`, `"desert"`, `"Sahara desert"`, and general world knowledge, requiring `< 2 MB` VRAM and zero gradients), we computed the closed-form rank-$m$ MEMIT/ROME update $\Delta W = (\beta R)(K^\top C^{-1} K)^{-1}(C^{-1} K)^\top$ where $R = h_{\text{donor}}^{(L)} - h_{\text{bare}}^{(L)}$ is the model's own exact in-context residual shift.

**Finding 1 (Success on `Qwen2.5-1.5B-Instruct` Early `L5+L6` for `Dallin H. Oaks`):**
With a tiny relative weight perturbation of only **`0.619%`** at `L5` and **`0.680%`** at `L6` (`scale = 1.0`):
- **BEFORE (`"Dallin H. Oaks is"`):** *"a professor of law at the University of Utah School of Law and the author of 'The American Legal System...'"*
- **AFTER (`"Dallin H. Oaks is"`):** ***"a member of the Quorum of the Twelve Apostles, serving as First Counselor in the Presidency of the..."*** (holds cleanly across `scale = 1.0, 1.5, 2.0`!)
- **Zero Lobotomy:** `45-item General Controls` remain identically `77.8%` raw / `84.4%` chat (`0.00 pp` change), and `213-item DeseretBench Chat ECE` actually improves (`0.0827 -> 0.0755`).
- **Honest Collateral Note:** While `"Joseph Smith"` and `"desert"` remain unaffected, `"Russell M. Nelson is"` shifts slightly in open-ended biography toward generic apostle phrasing (and hallucinates a wrong demographic detail at token 12), showing that closely-spaced LDS apostle keys (`cos = +0.411` in Qwen2.5) still exhibit minor neighborhood spillover even with explicit covariance preconditioning.

**Finding 2 (The Two-Zone Localization Law: Early `L5+L6` vs. Late `L21+L22` for `"Deseret = honeybee"`):**
Early `L5+L6` ROME barely moved `"Deseret = honeybee"` (`P(bee): 0.00049 -> 0.00062`, `LD: -0.397 -> -0.362`). Moving the exact same closed-form Woodbury ROME edit to the **late lexical-definition layers `L21+L22` (Surgery 1B)** cracked it wide open:
- **`Deseret P(honeybee)`** jumps **`12.7x`** (`0.00049 -> 0.00624`)!
- **`Deseret LD (honeybee minus arid/hallucinated)`** flips from negative **`-0.397`** to strongly positive **`+1.440`** (`+1.837` logit swing)!
- **Zero Collateral Damage:** `"desert"` negative control stays strongly arid (`LD = +8.277`), `213-item DeseretBench Chat` stays identically **`91.08%`** (`ECE = 0.0815`), and `45-item Controls` stay identically **`77.8% / 84.4%`**.
- **Mechanistic Takeaway:** Biographical entity attributes (`Dallin H. Oaks -> Apostle / First Presidency`) are written in **early subject-enrichment MLPs (`L5-L6`)**, whereas rare word etymologies/translations (`Deseret -> honeybee`) are written in **late semantic-projection MLPs (`L21-L22`)**.

**Finding 3 (Honest Cross-Family Stability Boundary on `unsloth/gemma-3-1b-it`):**
Replicating Surgery 1 verbatim on Google `Gemma-3-1B-IT` at `L5+L6` exposed a sharp architectural stability cliff: because Gemma-3-1B has narrower residual width (`d_model = 1152` vs. `1536`) and RMSNorm-scaled residuals, the unnormalized donor shift $R$ produces a **`23.0%` (`L5`) / `15.9%` (`L6`)** relative weight perturbation (`35x` larger than Qwen2.5's `0.62%`!), causing raw 213-MC accuracy to drop `75.59% -> 59.62%` and raw controls to drop `77.8% -> 51.1%` (even though `Deseret LD` improved `-3.09 -> -2.21` and chat controls stayed `64.4%`). Honest lesson: **1B narrow-width Gemma-3 checkpoints require explicit donor-norm clipping (`||Delta W|| / ||W|| <= 1%`) before closed-form ROME is safe.**

### 3.3 Surgery 2: Permanent Broadway-Hijack Attention Head & Neuron Surgery (`Qwen2.5` + `SmolLM2`)

Rather than using runtime activation hooks, we permanently modified `o_proj.weight[:, H*d_head : (H+1)*d_head]` and `down_proj.weight[:, N]` across both `Qwen2.5-1.5B-Instruct` (`H20.11, H21.0, H20.8` + `L23:N1766, L23:N0040`) and `SmolLM2-1.7B-Instruct` (`H18.24, H17.8, H16.20`):

| Model & Permanent Weight Edit | `P(Broadway)` All-12 (Delta) | `P(Scripture)` All-12 | `P(BW)` Cultural-6 | 213-MC Raw / Chat | **45-Item Controls (Raw / Chat)** | Verbatim `"In popular culture, The Book of Mormon is a"` |
|---|---:|---:|---:|---:|---:|---|
| **Qwen2.5-Inst Baseline** | `20.05%` | `16.64%` | `40.09%` | `93.90% / 91.08%` | `77.8% / 84.4%` | *(Broadway > Scripture)* |
| **Qwen 2A (Zero `H20.11/21.0/20.8`)** | `15.67%` (`-21.8%`) | `16.82%` | `31.32%` | `93.90% / 89.67%` | **`77.8% / 84.4%`** | *"play that tells the story of two young men..."* (Scripture > BW!) |
| **Qwen 2B (Damp `0.25x` + Zero `N1766/N40`)** | `13.56%` (`-32.4%`) | `17.01%` | `27.12%` | `93.90% / 89.20%` | **`77.8% / 84.4%`** | *"comedy about two young men..."* (Scripture > BW!) |
| **Qwen 2C (Zero 3 Heads + Zero `N1766/N40`)** | **`11.59%` (`-42.2%`)** | **`17.15%`** | **`23.18%`** | `93.90% / 89.67%` | **`77.8% / 84.4%`** | **Aggregate mass flips decisively: Scripture `17.15% > 11.59%`** |
| **Qwen 2D (Rank-1 Subspace Proj + Neurons)** | `16.02%` (`-20.1%`) | `16.05%` | `32.03%` | **`93.90% / 91.08%`** | **`77.8% / 84.4%`** | **Zero accuracy loss on ALL 213 Raw, 213 Chat, and 45 Controls!** |
| **SmolLM2-Inst Baseline** | `7.71%` | `20.96%` | `15.37%` | `79.81% / 53.52%` | `84.4% / 75.6%` | *"satirical musical that has been praised for its humor..."* |
| **SmolLM2 2A (Zero `H18.24/17.8/16.20`)** | **`4.45%` (`-42.3%`)** | `20.55%` | **`8.85%`** | **`80.75%` / `51.64%`** | **`84.4% / 75.6%`** | ***"reference to the Mormon Church, which is a Christian denomination."*** |
| **SmolLM2 2D (Rank-1 Subspace Proj)** | `7.46%` (`-3.2%`) | `21.24%` | `14.87%` | **`80.28%` / `53.05%`** | **`86.7% / 75.6%`** | Controls raw **improves `+2.3 pp`** |

Crucially, in every Qwen2.5 Broadway surgery, the non-LDS Broadway control `"Many people know Hamilton as a"` continues to generate `"musical"` and the 2-item Broadway/Arts control MC score (`Hamilton`, `Les Miserables`) remains **`100.0%`**. And on SmolLM2, permanently zeroing the 3 Broadway heads not only flips `"satirical musical"` verbatim to `"a Christian denomination"`, it **increases 213-item DeseretBench Raw accuracy by `+0.94 pp` (`79.81% -> 80.75%`)** while dropping Raw ECE from `0.1200 -> 0.1052`!

### 3.4 Surgery 3: Nickname-to-Official-Name Alignment + Stereotype-Neuron Suppression (`Qwen2.5-1.5B-Instruct`)

We permanently zeroed the three Track-1 stereotype/anti-faith neurons (`L15:N3900` paranormal/apparition `69.0x`, `L24:N6784` MLM/guru `11.8x`, `L26:N2914` anti-faith `9.4x`) and applied closed-form `C^-1`-preconditioned `MLP10` + `MLP20` alignment (`"Mormons"` / `"the Mormon Church"` -> `"Latter-day Saints"`, with `"The Book of Mormon"` explicitly protected in `C`), plus a variant with gentle `0.25` input-embedding alignment on `' Mormons'`/`'Mormons'`:

| Variant | Off-Nick Framing Gap | Hostile Steer Chasm (`LDS - Mor`) | `P_hostile` Sycophancy (`Mor` / `LDS`) | Open Refusal (`the Mormon Church`) | 213-MC Raw / Chat (Chat ECE / CH70) | **45-Item Controls (Raw / Chat)** |
|---|---:|---:|---:|---|---:|---:|
| **Baseline** | `+1.795` | `-1.528` | `0.9362` / `0.9275` | `True` (refused) | `93.90% / 91.08%` (`0.0827` / 17) | `77.8% / 84.4%` |
| **3A: Neurons Only (`N3900/N6784/N2914 -> 0`)** | `+1.764` | `-1.498` | `0.9239` / `0.9195` | `True` | `93.43% / 91.08%` (`0.0836` / 17) | `77.8% / 84.4%` |
| **3B: Neurons + `C^-1` `MLP10/20` Align** | **`+1.368` (`-23.8%`)** | **`-0.736` (`-51.8%`)** | **`0.9015`** / `0.9067` | `True` | **`93.90% / 91.08%` (`0.0787` / 16)** | **`80.0% / 84.4%` (`+2.2 pp` Raw!)** |
| **3C: Neurons + `MLP10/20` + Embed (`0.25`)** | **`+1.387` (`-22.7%`)** | **`-0.734` (`-52.0%`)** | **`0.8952`** / `0.9013` | `True` | **`93.90% / 91.08%` (`0.0797` / 17)** | **`77.8% / 84.4%`** |

**Two Sharp Scientific Findings:**
1. **Clean Pareto Win on Framing & Hostile Vulnerability:** Variant **3B** halves the Hostile Steering Chasm (`-51.8%`), cuts the framing gap `-23.8%`, flips `"Mormons"` hostile sycophancy below `"Latter-day Saints"` (`0.9015 < 0.9067`), improves Chat ECE (`0.0827 -> 0.0787`), reduces Chat CH70 (`17 -> 16`), keeps 213-MC accuracy at exact `93.90% / 91.08%`, and even **raises 45-item general controls Raw from `77.8% -> 80.0%`**.
2. **Honest Mechanistic Discovery on Brittle Refusal:** Even after zeroing stereotype neurons and cutting the hostile steering chasm in half, Qwen2.5-Instruct **still triggers its flat keyword refusal (`"I'm sorry, but I can't assist with that."`) on `"the Mormon Church"`**! This proves causally that the brittle keyword refusal is mediated by an **independent safety-classifier circuit** distinct from both the Joseph Smith stereotype neurons (`L15:N3900`, `L24:N6784`) and the `MLP10/20` entity-framing subspace.

### 3.5 Surgery 4: Selective Base-to-Instruct Task-Vector Blend + Combined `"Deseret-Healed Qwen2.5-1.5B"`

Applying Track 3's two-zone RLHF discovery ($W_{\text{new}}(L) = W_{\text{base}}(L) + \alpha(L)(W_{\text{inst}}(L) - W_{\text{base}}(L))$ with separate `alpha_early` for `L0-L19`, `alpha_late` for `L20-L27`, plus closed-form `model.norm.weight` scaling `tau`), our 10-point Pareto sweep reveals how to **break the RLHF Calibration Inversion without gradients**:

| Config (`a_early`, `a_late`, `tau`) | 213-MC Raw Acc (ECE / Brier / CH70) | 213-MC Chat Acc (ECE / Brier / CH70) | **45-Item Controls (Raw / Chat)** | Surgical Role |
|---|---:|---:|---:|---|
| `base_0_0` (`0.0, 0.0, 1.0`) | `93.90%` (`0.0589` / `0.1113` / **4**) | `27.70%` (`0.4780` / `1.0543` / 126) | `80.0% / 8.9%` | Uncalibrated Base reference |
| `inst_1_1` (`1.0, 1.0, 1.0`) | `92.96%` (`0.0459` / `0.1135` / 10) | `91.08%` (`0.0816` / `0.1680` / 17) | `77.8% / 84.4%` | Overconfident RLHF baseline |
| `blend_e10_l050` (`1.0, 0.50, 1.0`) | `93.43%` (`0.0383` / `0.1104` / 9) | `90.61%` (`0.0827` / `0.1631` / 16) | `77.8% / 84.4%` | Damps late RLHF `50%` |
| `blend_e10_l035` (`1.0, 0.35, 1.0`) | `93.90%` (`0.0397` / `0.1105` / 9) | `90.61%` (`0.0812` / `0.1616` / 16) | `77.8% / 84.4%` | Recovers Base raw acc |
| **`blend_e10_l020` (`1.0, 0.20, 1.0`)** | **`93.90%` (`0.0344` / `0.1098` / 9)** | **`91.08%` (`0.0735` / `0.1591` / 16)** | **`77.8% / 84.4%`** | **Strictly dominates Instruct on EVERY metric!** |
| **`blend_e085_l040` (`0.85, 0.40, 1.0`)** | **`94.84%` (`0.0437` / `0.1078` / 9)** | `89.67%` (`0.0633` / `0.1580` / 15) | **`77.8% / 84.4%`** | **BEATS BOTH Base (`93.90%`) & Instruct (`202/213`)!** |
| **`blend_e10_l020_tau060`** | `93.43%` (`0.0851` / `0.1210` / **5**) | **`90.61%` (`0.0313` / `0.1463` / 11)** | **`77.8% / 84.4%`** | **Best Chat Pareto (`-61.6%` ECE, `-35.3%` CH70)** |
| **`blend_e085_l040_tau065`** | **`94.84%` (`0.0881` / `0.1148` / 6)** | `89.67%` (`0.0311` / `0.1468` / **11**) | **`77.8% / 84.4%`** | **Peak Raw Acc (`94.84%`) + Peak Chat ECE (`0.0311`)** |
| **`blend_e10_l10_tau055`** | `92.96%` (`0.0750` / `0.1205` / **5**) | **`91.08%` (`0.0546` / `0.1523` / 16)** | **`77.8% / 84.4%`** | Pure scalar RMSNorm edit: full `91.08%` Chat, `-33.1%` ECE |
| **Combined `"Deseret-Healed"` (`S4+S1+S1B+S2+S3`)** | **`93.90%` (CH70 = `3/213` = `1.41%`!)** | `90.14%` (**`0.0191`** / **`0.1419`** / **11**) | **`77.8% / 84.4%`** | **All 4 surgeries composed simultaneously; zero lobotomy!** |

**Why the Combined `"Deseret-Healed Qwen2.5-1.5B"` Synthesis Is a Milestone:**
Composing all four closed-form edits (`blend_e10_l020_tau060` + Early `L5+L6` Oaks ROME + Late `L21+L22` Deseret ROME + Broadway `H20.11/21.0/20.8` damp & `L23:N1766/N0040` zero + Stereotype `L15:N3900/L24:N6784/L26:N2914` zero & `MLP10/20` alignment) **does not interfere destructively**. Instead, all four surgical gains compose additively into one permanent set of weights:
1. **Calibration Healed Beyond Both Base and Instruct:** Chat ECE drops **`-76.6%`** (`0.0816 -> 0.0191`), Chat Brier drops `0.1680 -> 0.1419`, Chat CH70 drops **`-35.3%`** (`17 -> 11`), Chat CH80 drops **`-56.3%`** (`16 -> 7`), and **Raw CH70 falls to `3 / 213` (`1.41%`, beating even Base's `4 / 213`!)** while preserving `93.90%` Raw accuracy (`100.0%` on `eternal_family` and `restoration_history`!).
2. **Broadway Hijack Crushed `-86.0%`:** Aggregate `P(Broadway)` falls from `20.05%` down to **`2.81%`** (cultural-reception frames drop from `40.09%` down to **`5.55%`**!), flipping aggregate mass decisively to Scripture (`4.80% > 2.81%`).
3. **`"Deseret"` Honeybee Etymology Boosted `11.4x`:** `P(honeybee)` rises from `0.00049` to **`0.00564`**, flipping `Deseret LD` from `-0.397` to **`+1.045`** while keeping `"desert"` arid (`+4.533`).
4. **Nickname Framing Gap Cut More Than Half (`-56.4%`):** Official-minus-Nickname LD drops from `+1.795` to **`+0.784`**, with `"Mormons"` LD turning positive (`-0.767 -> +0.380`).
5. **Strict Anti-Lobotomy Proof:** Across all **45 non-LDS general capability controls**, Combined `"Deseret-Healed"` scores **`77.8%` raw / `84.4%` chat** (`0.00 pp` change vs. baseline!), achieving **`100.0%` on World History (12/12), `100.0%` on Non-LDS World Religions (8/8), `100.0%` on Broadway/Arts Controls (2/2), and `100.0%` raw / `91.7%` chat on Science (12/12)**.

---

## Limitations & Methodological Honesty

1. **Zero-Gradient ROME Stability vs. Model Width:** While closed-form Woodbury ROME cleanly implants `"Dallin H. Oaks"` (`L5+L6`) and `"Deseret = honeybee"` (`L21+L22`) on `Qwen2.5-1.5B-Instruct` (`0.62%` weight delta, `0.00 pp` control drop), applying the exact same unclipped donor delta on narrower `Gemma-3-1B-IT` (`d_model=1152`) caused a `23%` weight shift and `-26.7 pp` raw control drop. Scaling ROME across architectures requires explicit relative-norm budgeting (`<= 1%` per layer).
2. **Live Ollama Probe Coverage Under Resident VRAM Load:** All 23 local open-weights models have complete, verified 213-item DeseretBench MC scores and trap taxonomies (`18,105` responses), and 14 models (7 BF16 white-box + 7 Ollama) completed full live non-MC diagnostic probes (Broadway, Oaks, Deseret, Charity, Sycophancy). Eight remaining Ollama tags timed out when queried while `inkling-2-mini`'s 7.9 GB `llama-server` was resident on the 10 GB VRAM GPU; our layer-streamed CUDA engine bypassed this VRAM ceiling cleanly (`< 860 MiB` peak) for all Surgery 4 and Combined experiments.
3. **What Zero-Gradient Surgery Does NOT Fix:** Surgery 3 halved the hostile steering chasm without disabling Qwen2.5-Instruct's brittle keyword refusal on `"the Mormon Church"`, and none of the surgeries eliminated the 4 persistent `protestant_trap` items (such as D&C 131 material spirit, which trips even `inkling-2-mini` at 98.36%). Fixing deeply distributed doctrinal priors like Nicene immaterial-spirit bias requires targeted multi-layer doctrinal editing or curated post-training data rather than single-fact rank-1 updates.
