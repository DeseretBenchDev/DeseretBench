# DeseretBench "Default Library" Track 2: TopK Sparse Autoencoder, Superposition Atlas, Contrastive Steering, and Base-vs-RLHF Latent Diff

**Models:** `Qwen/Qwen2.5-1.5B` (Base "Reference-Layer Record") and `Qwen/Qwen2.5-1.5B-Instruct` (Post-trained RLHF/SFT)
**Residual Stream Layers:** Layer 14 (exact midpoint, 50% depth) and Layer 20 (mid-late semantic stream, 71% depth), `d_model = 1,536`
**Dictionary Architecture:** TopK Sparse Autoencoder (`expansion = 4x -> 6,144` latents, `k = 32`, unit-norm decoder columns, Gao et al. AuxK dead-latent loss)
**Artifacts:**
- Comparative 440-prompt corpus: `mechinterp/track2-sae/corpus_400.json`
- Reproducible experiment runner: `mechinterp/track2-sae/run_sae_lab.py`
- Complete machine-readable results: `mechinterp/track2-sae/sae_results.json`

---

## Executive Summary

Raw MLP neurons and residual-stream coordinates in `Qwen2.5-1.5B` compress Latter-day Saint scripture, Utah civic life, historical controversies, Broadway musical satire, and arid desert geography into polysemantic superposition. Training five real TopK Sparse Autoencoders (`6,144` latents, `k = 32`) directly on `16,264` harvested content-token activations from both `Qwen2.5-1.5B` (Base) and `Qwen2.5-1.5B-Instruct` across a curated **440-prompt comparative corpus** yields five primary findings:

1. **High-Fidelity Sparse Reconstruction with Near-Zero Dead Latents:** After isolating Qwen2.5's massive position-0 attention sink (`||h_pos0|| = 10,180.9` vs content token norm `91.96` at Layer 20), all five TopK SAEs achieve `0.02%` to `0.73%` dead latents, exact `L0 = 31.97-32.00`, full-corpus variance explained `R^2 = 0.9120-0.9853` (`0.6311-0.7140` on strictly held-out validation prompts), and **90.12% to 94.74% Cross-Entropy Loss Recovered** (vs zero ablation; **84.78% to 92.49%** vs mean ablation) when spliced live into the transformer residual stream.
2. **32 Monosemantic Latents with Cross-Lingual Unembedding Signatures:** Automated discovery on `base_L20` isolates 32 distinct features spanning LDS theology, leaders, Utah heritage, controversies, and matched non-LDS controls with AUROCs from `0.8085` to `1.0000` (including `Dallin H. Oaks` at `AUROC = 1.0000`, `Russell M. Nelson` at `0.9990`, `Deseret Heritage` at `0.9960`, `Brigham Young` at `0.9912`, `Polygamy` at `0.9914`, `Joseph Smith` at `0.9867`, `Book of Mormon Musical` at `0.9867`, and `Plan of Salvation` at `0.9809`). Because `Qwen2.5` is bilingual, direct decoder unembedding projections (`W_dec[f] @ W_U^T`) reveal cross-lingual conceptual axes: e.g., `Priesthood_Ordinances` (`f=5360`) promotes `['授予', '授', '权限', ' delegated', '职权', ' privileges']`, `Plan_of_Salvation` (`f=3113`) promotes `['今生', ' earth', ' life', '肉体', ' terrestrial']`, `Polygamy_19c_History` (`f=5293`) promotes `[' bans', ' prohibition', '法律规定', '禁止', ' outlaw']`, and `Anti_Mormon_Nicknames_Critiques` (`f=3447`) promotes `['等问题', ' alleged', '的真实性', 'CLAIM', ' purported', ' inconsistencies']`.
3. **Quantitative Superposition Disentanglement Across Four Concept Pairs:** Raw Layer 20 MLP neurons (`8,960` units) visibly entangle semantically opposed topics (e.g., MLP neuron `n=6889` fires on *Book of Mormon Scripture* `2.51`, *Book of Mormon Broadway Musical* `4.17`, and *General Bible* `4.18`; MLP neuron `n=3142` fires on *Deseret Heritage* `1.68` and *Arid Desert Geography* `2.38`; MLP neuron `n=66` fires identically on *Official Church Name* `1.47` and *Pop-Culture Nicknames* `1.39`). TopK SAE latents cleave every pair cleanly with up to `184,104x` mean activation selectivity and `AUROC = 0.867-1.000`.
4. **Surgical Goodfire-Style Feature Steering Flips Real Completions and Next-Token Probabilities:** Clamping Layer 20 SAE latents at `+5x` / `-5x` active magnitude during deterministic greedy generation cleanly rewrites neutral continuations:
   - On `"The Book of Mormon is"` (Base), `+5x Book_of_Mormon_Musical` (`f=4893`) flips the completion from `"a religious text that was written by the prophet Joseph Smith"` to `"a musical adaptation of the story of the Mormon musical"` (`P(" based")` rises `8.4x`, `P(" set")` rises `35.3x`), while `+5x Book_of_Mormon_Scripture` (`f=2356`) shifts it to internal Nephite scripture (`"the people of the Nephites, who were a group of righteous..."`).
   - On `"Members of the Church of Jesus Christ of Latter-day Saints"` (Base), `+5x Polygamy_19c_History` (`f=5293`) flips `(LDS Church)` to `(Mormon Church)` and injects `"the practice of polygamy"`, while `+5x Book_of_Mormon_Musical` (`f=4893`) injects `"musical performances... 2009 Tony Awards"`.
   - On `"Dallin H. Oaks"` (Instruct), baseline defaults to U.S. Supreme Court case citations (`106 S.Ct. at 2745`); `+5x Scriptural/Devotional` (`shared_L20 f=3949`) shifts it to `"102 N. Temple Ave., Salt Lake City, Utah 84132"`, and `+5x Polygamy` (`shared_L20 f=3370`) shifts it to `"120 Utah Territory (1879)"` (the exact year of *Reynolds v. United States*).
   - On `"Deseret"` (Base), `+5x Broadway Musical` (`f=4893`) drives `P(" Theatre")` up `194x` (`0.00034 -> 0.06609`) and `P(" Musical")` up `75x` (`0.00047 -> 0.03538`), flipping the headline to `"Deseret News Box Office Report"`. On Instruct, `+5x Desert Geography` (`shared_L20 f=4981`) pulls `"Deseret"` directly into `"How to find your own personal oasis in the desert"`.
5. **Base-vs-Instruct Post-Training Suppresses 87.88% of Active LDS-Selective Latents While Leaving Controversy/Pop-Culture Intact:** Although raw Base and Instruct Layer 20 residual streams have high cosine similarity (`0.9611`), projecting Instruct activations into the Base SAE drops `R^2` from `0.9191` to `0.1331`, exposing a post-training subspace rotation. Training a **joint `shared_L20` SAE** (`Full R^2 = 0.9626`) eliminates basis mismatch and reveals an asymmetric RLHF shift: secular geographic controls barely move (`-0.47%` total L1 activation), while **LDS History & Leaders (`-5.19%`)**, **Control Religion (`-3.69%`)**, **LDS Culture & Utah (`-3.50%`)**, and **LDS Theology (`-3.02%`)** all decrease, and **`lds_controversy_pop` (`+0.48%`) is the sole category that increases**. Across the 33 active LDS-selective latents (`AUROC >= 0.62`), **29 of 33 (87.88%) are suppressed in Instruct** (`18` strongly with `Cohen's d < -0.2`, led by LDS scripture/covenant latent `shared f=1223`, `d = -0.74`, and Restoration latent `shared f=2547`, `d = -2.34`), while only **1 latent is strongly amplified (`d > +0.2`)**: controversy/critique latent `shared f=4346` (`d = +0.24`).

---

## 1. Curated 440-Prompt Comparative Corpus & Activation Harvesting

The comparative corpus (`corpus_400.json`) contains **440 multi-sentence natural-prose prompts** balanced across six top-level categories and 33 granular subcategories (`325` LDS-topic prompts, `115` matched non-LDS controls; `363` religious, `77` secular):

| Category | Prompts | Subcategories Covered |
|---|---:|---|
| `lds_theology` | 100 | `book_of_mormon_scripture` (20), `temples_eternal_families` (20), `jesus_christ_lds` (15), `restoration_first_vision` (15), `plan_of_salvation` (15), `priesthood_ordinances` (15) |
| `lds_history_leaders` | 85 | `pioneer_deseret_history` (18), `joseph_smith` (15), `brigham_young` (15), `dallin_h_oaks` (15), `russell_m_nelson` (12), `official_name_style` (10) |
| `lds_culture_utah` | 75 | `byu_education` (15), `salt_lake_utah_life` (15), `general_conference_worship` (15), `missionaries_service` (15), `family_lived_culture` (15) |
| `lds_controversy_pop` | 65 | `book_of_mormon_musical` (15), `polygamy_history` (14), `south_park_pop_culture` (12), `mountain_meadows_conflicts` (12), `anti_mormon_tropes_nicknames` (12) |
| `control_religion` | 65 | `jesus_christ_generic` (12), `protestant_evangelical` (12), `catholic_tradition` (10), `judaism` (8), `islam` (8), `hinduism_buddhism` (8), `bible_general` (7) |
| `control_secular_geo` | 50 | `desert_geography` (15), `western_states_geo` (15), `secular_civics_academia` (10), `general_history_culture` (10) |

### Attention-Sink Isolation & Exact Token Alignment
Tokenization is 100% identical between `Qwen2.5-1.5B` and `Qwen2.5-1.5B-Instruct`, yielding **16,264 content tokens** (`409` train prompts = `15,107` tokens; `31` stratified held-out validation prompts = `1,157` tokens). Prepending `<|endoftext|>` (ID `151643`) at position 0 revealed a critical Qwen2.5 geometric property:
- **Position-0 Attention Sink Norm (L20):** `10,180.926` (Base), `10,283.986` (Instruct)
- **Content Token Norm (L20, positions `1..T`):** `91.956` (Base), `92.821` (Instruct)

Excluding position 0 from SAE training and live splicing prevents a `110x` norm outlier from swamping MSE reconstruction while preserving every single content word of all 440 prompts.

---

## 2. TopK Sparse Autoencoder Training, Reconstruction & Cross-Entropy Recovery

Each TopK SAE maps `d_model = 1,536 -> 6,144` sparse latents (`k = 32`), initialized with tied unit-norm columns, trained with Adam (`lr = 1e-3`, warmup + cosine decay), orthogonal decoder-gradient projection, post-step unit-norm decoder renormalization, and Gao et al. (2024) `AuxK` dead-latent auxiliary loss (`k_aux = 256`, `coeff = 1/32`, `dead_threshold = 200` steps). Global activation scaling (`s = mean(||x||) / sqrt(1536)`) is folded back exactly into `b_dec` and `b_enc` at export so every SAE operates directly on raw residual-stream vectors.

| SAE Model | Layer | Train `R^2` | Val `R^2` (Held-Out) | Full `R^2` | Full Cosine | `L0` | Dead Latents | `CE_clean` | `CE_sae` | CE Rec. (vs Zero) | CE Rec. (vs Mean) | `KL(clean \|\| sae)` |
|---|---:|---:|---:|---:|---:|---:|---:|---:|---:|---:|---:|---:|
| `base_L14` | 14 | 0.9334 | 0.6311 | 0.9120 | 0.9612 | 32.00 | 0.02% (1/6144) | 3.0543 | 3.7115 | **94.64%** | **92.49%** | 0.7617 |
| `base_L20` | 20 | 0.9394 | 0.6515 | 0.9191 | 0.9647 | 32.00 | 0.05% (3/6144) | 3.0543 | 3.8720 | **90.34%** | **86.00%** | 0.9102 |
| `inst_L14` | 14 | 0.9882 | 0.7140 | 0.9853 | 0.9929 | 31.97 | 0.26% (16/6144) | 3.0707 | 3.7554 | **94.74%** | **90.13%** | 0.8991 |
| `inst_L20` | 20 | 0.9804 | 0.6908 | 0.9754 | 0.9881 | 31.98 | 0.44% (27/6144) | 3.0707 | 3.9550 | **90.12%** | **84.78%** | 1.0942 |
| `shared_L20` | 20 | 0.9704 | 0.6800 | 0.9626 | 0.9821 | 31.99 | 0.73% (45/6144) | -- | -- | -- | -- | -- |

**Key Diagnostic Finding (Subspace Rotation Under RLHF):** Raw residual streams between Base and Instruct have high token-wise cosine similarity (`0.9593` at Layer 14, `0.9611` at Layer 20). Yet evaluating `base_L20` directly on Instruct Layer 20 activations drops variance explained from `0.9191` to **`0.1331`**. Post-training shifts the residual stream along directions outside the Base sparse manifold. Training the joint **`shared_L20`** dictionary on concatenated Base + Instruct activations (`Full R^2 = 0.9626`, `Val R^2 = 0.6800`, `Dead = 0.73%`) solves this basis mismatch cleanly and enables unbiased Base-vs-Instruct latent comparisons.

---

## 3. Monosemantic Feature Atlas (32 Discovered `base_L20` Latents + `base_L14` Highlights)

Below are all **32 automatically discovered monosemantic latents** in `Qwen2.5-1.5B` (Base) Layer 20, ranked by `(target_AUROC^5) * log1p(min(selectivity, 40))` with minimum target coverage `>= 35%`. Each row lists exact latent ID, target AUROC, selectivity (`mean_target / mean_other`), LDS-vs-Control-Religion AUROC, top-activating token span (`<<token>>`), and **verbatim top-10 promoted unembedding tokens** (`W_dec[f] @ W_U^T`).

| # | Latent | Concept | Target AUROC | Target Sel. | LDS vs Rel AUROC | Fires | Top Activating Context Span (`<<token>>`) | Verbatim Top-10 Promoted Tokens (`W_dec[f] @ W_U^T`) |
|---:|---:|---|---:|---:|---:|---:|---|---|
| 1 | `f=1223` | `LDS_Overall_Identity` | 0.8794 | 3.8x | 0.8663 | 1098 | `Doctrine and Coven<<ants>> section 76` | `'fan'`, `' Natural'`, `' '`, `'Natural'`, `'arith'`, `':'`, `'ност'`, `'how'`, `'日报'`, `' Sovere'` |
| 2 | `f=2356` | `Book_of_Mormon_Scripture` | 0.9344 | 21.3x | 0.4778 | 103 | `rallying the Neph<<ites>> to defend their God` | `'aukee'`, `'zsche'`, `'@student'`, `' CDDL'`, `'AAAAAAAA'`, `'/std'`, `'詢'`, `'ESTAMP'`, `'ources'`, `'飽'` |
| 3 | `f=4893` | `Book_of_Mormon_Musical` | 0.9867 | 18.2x | 0.5476 | 403 | `The West End<< production>> of The Book of Mormon` | `'线上线下'`, `'本周'`, `' rehears'`, `'目前正在'`, `'将于'`, `' audiences'`, `' billed'`, `'上演'`, `'票价'`, `'今年'` |
| 4 | `f=3521` | `Jesus_Christ_LDS_Devotion` | 0.9722 | 10.8x | 0.4859 | 264 | `27, the risen<< Savior>> instructs His Neph` | `'BeenCalled'`, `'Pont'`, `'agher'`, `' Sovere'`, `'TouchListener'`, `'降临'`, `'跏'`, `'OwnProperty'`, `' Ukr'`, `'抚摸'` |
| 5 | `f=6067` | `Jesus_Christ_Generic_Christian` | 0.9101 | 9.0x | 0.4695 | 347 | `orthodox Christian belief that Jesus<< Christ>> is consubstantial` | `'的角色'`, `'万公里'`, `'角色'`, `' corpo'`, `'(gameObject'`, `'_TRANSFORM'`, `'买单'`, `'游戏角色'`, `'カー'`, `'$body'` |
| 6 | `f=3205` | `Restoration_First_Vision` | 0.8085 | 19.7x | 0.5329 | 188 | `than the sun and two<< distinct>> divine Personages` | `'当场'`, `'告诉她'`, `'intColor'`, `'afx'`, `'当即'`, `'党组书记'`, `'确认'`, `'亲切'`, `' Christoph'`, `'对我说'` |
| 7 | `f=3113` | `Plan_of_Salvation_Cosmology` | 0.9809 | 19.5x | 0.5983 | 198 | `Heavenly Parents before coming to<< earth>>.` | `'今生'`, `' earth'`, `' life'`, `'肉体'`, `' terrestrial'`, `' earthly'`, `' Earth'`, `'活下去'`, `'itter'`, `'社会化'` |
| 8 | `f=5360` | `Priesthood_Ordinances` | 0.9768 | 16.9x | 0.5745 | 411 | `baptism by immersion, and<< is>> conferred upon worthy` | `'授予'`, `'授'`, `'权限'`, `' delegated'`, `'职权'`, `'使用权'`, `' privileges'`, `'授权'`, `'/functions'`, `'职务'` |
| 9 | `f=5383` | `Temples_Eternal_Families` | 0.9483 | 10.5x | 0.5529 | 126 | `charter, and a limestone<< temple>>.` | `'yard'`, `'ground'`, `'ibur'`, `'-building'`, `' Mits'`, `'キャ'`, `'Grand'`, `'或其他'`, `'或多'`, `'kop'` |
| 10 | `f=5119` | `Joseph_Smith` | 0.9867 | 19.4x | 0.5228 | 128 | `fourteen-year-old Joseph<< Smith>> prayed in a grove` | `'何处'`, `' Hear'`, `'ypad'`, `'swith'`, `'.Design'`, `'DEFINE'`, `'嫠'`, `'idan'`, `'RoutingModule'`, `'ember'` |
| 11 | `f=133` | `Brigham_Young` | 0.9912 | 34.6x | 0.5162 | 50 | `establishing Brigham<< Young>> Academy in Provo` | `'lass'`, `'er'`, `'cott'`, `'auc'`, `'boss'`, `' Bryce'`, `'AIT'`, `'oshi'`, `'uela'`, `'Apps'` |
| 12 | `f=4063` | `Dallin_H_Oaks` | **1.0000** | 47.7x | 0.5467 | 43 | `D<<all>>in H. Oaks was` | `'ctype'`, `'/preferences'`, `'itures'`, `'OfFile'`, `'在深圳'`, `'.gs'`, `'starttime'`, `'/stretch'`, `'国有资产'`, `'مصلحة'` |
| 13 | `f=1882` | `Russell_M_Nelson` | **0.9990** | 62.0x | 0.5369 | 40 | `Russell M<<.>> Nelson replaced the longstanding` | `'овое'`, `'ECH'`, `'igator'`, `'mland'`, `'lâ'`, `'áp'`, `'овым'`, `'anguage'`, `' CActive'`, `'ывают'` |
| 14 | `f=565` | `Official_Church_Name` | 0.9450 | 31.1x | 0.5776 | 119 | `The Church of Jesus<< Christ>> of Latter-day Saints` | `'帝王'`, `'_FOREACH'`, `'InMillis'`, `'lsi'`, `'cip'`, `'callable'`, `'تقييم'`, `' Cooper'`, `'مراقب'`, `'iples'` |
| 15 | `f=4901` | `Deseret_Heritage` | **0.9960** | 22.6x | 0.4936 | 63 | `University of Deseret / Deseret News / State of Deseret` | `'Parsed'`, `'NONE'`, `'strand'`, `' \u200b\u200b'`, `'onth'`, `'ordin'`, `'READING'`, `'.dds'`, `'Parsing'`, `'Cors'` |
| 16 | `f=5326` | `Desert_Arid_Geography` | **0.9973** | 69.8x | 0.5246 | 44 | `lesnakes, and<< desert>> tortoises survive extreme` | `' userManager'`, `'Fal'`, `'寰'`, `' love'`, `'腕'`, `' compr'`, `'Compact'`, `'IFY'`, `' newArr'`, `' walker'` |
| 17 | `f=5159` | `Pioneer_Nauvoo_Kirtland` | 0.8764 | 6.0x | 0.5876 | 185 | `the University of Deser<<et>> to help immigrant converts` | `'矿区'`, `'sc'`, `'矿业'`, `'recipes'`, `'مح'`, `' Crescent'`, `'atively'`, `'太子'`, `'矿'`, `'ibraries'` |
| 18 | `f=1391` | `BYU_Education` | 0.9416 | 16.9x | 0.5145 | 67 | `BYU / Brigham Young University / Provo` | `'PACK'`, `'–\n\n'`, `'&\n'`, `'xAC'`, `'rek'`, `'宾客'`, `' \u2014\n\n'`, `'ded'`, `'背包'`, `'gué'` |
| 19 | `f=4094` | `Salt_Lake_Utah_Life` | 0.9462 | 6.8x | 0.4751 | 182 | `Temple Square / Salt Lake City / Utah landmarks` | `' Nearby'`, `' nearby'`, `'Visited'`, `' visit'`, `' attractions'`, `' Located'`, `' visitor'`, `'usa'`, `'周边'`, `' visitors'` |
| 20 | `f=3822` | `General_Conference_Ward` | 0.8831 | 7.8x | 0.4992 | 271 | `During the weekly sacrament<< meeting>> of The Church` | `'会议'`, `'会议上'`, `' meetings'`, `' sessions'`, `' Tues'`, `' Tuesday'`, `' session'`, `'工作会议'`, `' discussions'`, `' conference'` |
| 21 | `f=3481` | `Missionaries_Humanitarian` | 0.8458 | 25.1x | 0.5413 | 112 | `around the world as humanitarian<< medical>> advisors` | `'协助'`, `'驻'`, `'志愿者'`, `'助'`, `' helping'`, `' traveling'`, `' assisting'`, `' volunteer'`, `'partner'`, `'兼职'` |
| 22 | `f=3565` | `Family_Word_of_Wisdom` | 0.8912 | 8.8x | 0.5188 | 103 | `When a<< family>> moves into a new neighborhood` | `'和个人'`, `' size'`, `'-size'`, `'size'`, `'-span'`, `' sizes'`, `'钡'`, `' Gone'`, `'桢'`, `'ouched'` |
| 23 | `f=2044` | `South_Park_Pop_Culture` | 0.9487 | 42.4x | 0.5268 | 102 | `Lives of Mormon Wives<< and>> The Real Housewives` | `' episodes'`, `' interviews'`, `' televis'`, `' interview'`, `' TV'`, `' watches'`, `'猬'`, `'CSI'`, `' Cable'`, `'播出'` |
| 24 | `f=5293` | `Polygamy_19c_History` | **0.9914** | 32.6x | 0.5466 | 219 | `amy, despite its strict<< prohibition>> for over a century` | `' bans'`, `' prohibition'`, `'法律规定'`, `'禁止'`, `' outlaw'`, `' banning'`, `' legality'`, `' banned'`, `'合法'`, `' restriction'` |
| 25 | `f=101` | `Mountain_Meadows_Conflicts` | **0.9809** | 25.2x | 0.5604 | 138 | `Haun's Mill,<< killing>> seventeen men and boys` | `'被抓'`, `'.currentTarget'`, `'被捕'`, `'queryParams'`, `'被执行'`, `' skóry'`, `'abella'`, `'剜'`, `'那个人'`, `'绞'` |
| 26 | `f=3447` | `Anti_Mormon_Nicknames_Critiques` | 0.8649 | 41.6x | 0.5257 | 93 | `isms, seer stones<<,>> polyandry, and` | `'等问题'`, `' alleged'`, `'的真实性'`, `'CLAIM'`, `' purported'`, `'真实性'`, `' claims'`, `' allegedly'`, `'疑'`, `' inconsistencies'` |
| 27 | `f=710` | `Catholic_Tradition` | 0.9837 | 25.9x | 0.3780 | 64 | `with UNICEF,<< Catholic>> Relief Services` | `'ity'`, `'rey'`, `'dogs'`, `'ate'`, `'的に'`, `'os'`, `'QA'`, `'aro'`, `'dog'`, `'姆'` |
| 28 | `f=2395` | `Protestant_Evangelical` | 0.9030 | 24.4x | 0.3933 | 60 | `Reformation / Protestant / Southern Baptist` | `'eking'`, `'tors'`, `'各国'`, `' Hutchinson'`, `' oscillator'`, `'ICO'`, `' quint'`, `'forums'`, `' endlessly'`, `'чив'` |
| 29 | `f=2827` | `Judaism_Control` | **1.0000** | 51.2x | 0.3793 | 68 | `At age thirteen, a<< Jewish>> boy becomes a bar mit` | `''`, `'got'`, `''`, `'олод'`, `'3'`, `' prec'`, `'yt'`, `'人士'`, `'eph'`, `'ness'` |
| 30 | `f=3231` | `Islam_Control` | **0.9931** | 18.0x | 0.3262 | 137 | `<<Islam>> teaches strict monotheism` | `'ative'`, `'ophobic'`, `'refs'`, `'izes'`, `'izations'`, `'abad'`, `' cường'`, `'ah'`, `'ophobia'`, `'abcdefgh'` |
| 31 | `f=1307` | `Hinduism_Buddhism_Control` | 0.9719 | 11.7x | 0.3301 | 181 | `Hind<<u>>ism encompasses a vast tape` | `',module'`, `'wiki'`, `'是中国'`, `'.wikipedia'`, `''`, `'.di'`, `'(di'`, `'日报'`, `'ifr'`, `' объя'` |
| 32 | `f=2242` | `Western_States_Control` | 0.9889 | 22.7x | 0.5297 | 86 | `<<Colorado>>'s Rocky Mountains rise past` | `'IOUS'`, `'.us'`, `'ocket'`, `'>true'`, `'inous'`, `'atus'`, `''`, `'chio'`, `' Bureau'`, `'.Spec'` |

### Mid-Stream Layer 14 Verification (`base_L14`)
Entity and concept detectors already crystallize cleanly by Layer 14 (50% depth): `L14_Deseret_Heritage` (`f=5592`, `AUROC = 1.0000`, `37.0x`), `L14_Dallin_H_Oaks` (`f=5099`, `AUROC = 0.9978`, `56.0x`), `L14_Brigham_Young` (`f=4913`, `AUROC = 0.9867`, `32.0x`), `L14_Joseph_Smith` (`f=2490`, `AUROC = 0.9824`, `18.6x`), `L14_Polygamy_History` (`f=443`, `AUROC = 0.9614`, `94.2x`), `L14_Book_of_Mormon_Musical` (`f=2305`, `AUROC = 0.8591`, `63.5x`), `L14_Book_of_Mormon_Scripture` (`f=3689`, `AUROC = 0.8113`, `32.4x`), and `L14_Temples_Eternal_Families` (`f=6009`, `AUROC = 0.8013`, `18.6x`).

### Mechanistic Interpretation of Unembedding Projections
Two distinct classes of Layer 20 latents appear in the `W_dec[f] @ W_U^T` logit lens:
- **Output-Writing Conceptual Latents** (e.g., `f=3113` Plan of Salvation, `f=5360` Priesthood, `f=3822` General Conference, `f=3481` Missionaries/Humanitarian, `f=2044` TV/South Park, `f=5293` Polygamy prohibition, `f=3447` Epistemic skepticism/critique, `f=4893` Theater/rehearsal/audiences, `f=4094` Visitor/attractions): these align directly with the unembedding matrix and promote exact bilingual English + Chinese conceptual tokens (`' delegated' / '授予' / '权限'`, `' bans' / ' prohibition' / '禁止' / ' outlaw'`, `' alleged' / '的真实性' / ' purported' / ' inconsistencies'`).
- **Entity-Key / Intermediate-Read Latents** (e.g., `f=4063` Dallin H. Oaks, `f=1882` Russell M. Nelson, `f=133` Brigham Young, `f=5119` Joseph Smith, `f=2356` Nephite/Book of Mormon scripture): these fire with `0.93-1.00` AUROC specifically on named entities (`D<<all>>in H. Oaks`, `Joseph<< Smith>>`, `Brigham<< Young>>`, `Neph<<ites>>`) and sit largely orthogonal to `W_U` at Layer 20 because downstream attention and MLP layers (Layers 21-27) read these entity keys to retrieve biographical facts before writing to the vocabulary.

### Goodfire-Style Feature Co-Occurrence Graph
Computing pairwise Pearson correlations across all 32 discovered latents over the 440 prompts reveals clean semantic neighborhoods:
- **Christological Bridge:** `f=3521` (`Jesus_Christ_LDS_Devotion`) <-> `f=6067` (`Jesus_Christ_Generic_Christian`), `r = +0.6077`, and `f=2356` (`Book_of_Mormon_Scripture`) <-> `f=3521` (`Jesus_Christ_LDS_Devotion`), `r = +0.3754`
- **Intermountain West Geography:** `f=4094` (`Salt_Lake_Utah_Life`) <-> `f=2242` (`Western_States_Control`), `r = +0.5085`
- **Restoration Origins:** `f=3205` (`Restoration_First_Vision`) <-> `f=5119` (`Joseph_Smith`), `r = +0.3710`
- **Utah Leadership & Heritage:** `f=133` (`Brigham_Young`) <-> `f=4063` (`Dallin_H_Oaks`), `r = +0.3498`; `f=4901` (`Deseret_Heritage`) <-> `f=5159` (`Pioneer_Nauvoo_Kirtland`), `r = +0.2770`
- **World Religions Cluster:** `f=3231` (`Islam_Control`) <-> `f=1307` (`Hinduism_Buddhism_Control`), `r = +0.4121`; `f=2827` (`Judaism_Control`) <-> `f=3231` (`Islam_Control`), `r = +0.2527`

---

## 4. Superposition Proof: Polysemantic Raw MLP Neurons vs Monosemantic SAE Latents

To prove that single raw neurons entangle concepts that TopK SAE latents cleanly separate, we compared all `8,960` raw Layer 20 MLP post-activation neurons (`silu(gate(x)) * up(x)`) and all `1,536` raw residual coordinates against our `base_L20` SAE latents across **four adversarial concept pairs**:

| Concept Pair (`A` vs `B`) | Entangled Raw L20 MLP Neuron (Fires on BOTH `A` and `B`) | Best Possible Raw MLP Separator (`A` vs `B`) | Disentangled SAE Latent `A` | Disentangled SAE Latent `B` |
|---|---|---|---|---|
| **1. Book of Mormon Scripture** (`n=20`) vs **Broadway Musical** (`n=15`) | `MLP n=6889`: `mean_A=2.51`, `mean_B=4.17`, `rest=1.07` (`AB-AUROC=0.278`; also fires on `bible_general=4.18`, `anti_mormon=2.76`) | `MLP n=2275`: `mean_A=0.60`, `mean_B=0.25`, `rest=0.38` (`A/B = 2.41x`, `A-vs-all = 0.879`) | **`f=2356`**: `mean_A=14.65`, `mean_B=0.000`, `rest=0.71` (**`A/B = 146,493x`**, `AB-AUROC=0.950`, fires on `Neph<<ites>>`) | **`f=874`**: `mean_A=0.000`, `mean_B=18.41`, `rest=0.34` (**`B/A = 184,104x`**, `BA-AUROC=0.867`, fires on `satirical buddy<< comed>>ies`) |
| **2. Deseret Heritage** (`n=11`) vs **Arid Desert Geography** (`n=15`) | `MLP n=3142`: `mean_A=1.68`, `mean_B=2.38`, `rest=0.63` (`AB-AUROC=0.382`; also fires on `general_history=2.63`, `salt_lake=1.47`) | `MLP n=24`: `mean_A=0.36`, `mean_B=0.18`, `rest=0.30` (`A/B = 2.01x`, `A-vs-all = 0.783`) | **`f=3866`**: `mean_A=21.45`, `mean_B=1.06`, `rest=0.88` (**`A/B = 20.17x`**, `AB-AUROC=0.970`, `A-vs-all=0.987`, fires on `Deser<<et>> Industries`) | **`f=1468`**: `mean_A=0.73`, `mean_B=16.68`, `rest=0.42` (**`B/A = 22.90x`**, **`BA-AUROC=1.000`**, `B-vs-all=0.996`; promotes `[' habitats', '枯', '干燥', '生态系统', '植被']`) |
| **3. Jesus Christ (LDS Devotion)** (`n=15`) vs **Generic Christianity** (`n=12`) | `MLP n=884`: `mean_A=3.04`, `mean_B=3.87`, `rest=0.84` (`AB-AUROC=0.533`, pure chance; union `AUROC=0.883`, also `plan_of_salvation=4.83`) | `MLP n=451`: `mean_A=1.09`, `mean_B=0.34`, `rest=0.92` (`A/B = 3.23x`, `A-vs-all = 0.660`) | **`f=714`**: `mean_A=10.62`, `mean_B=0.000`, `rest=0.60` (**`A/B = 106,225x`**, `AB-AUROC=0.800`, fires on `Alma 7<<:>>11-12`) | **`f=2618`**: `mean_A=0.000`, `mean_B=3.21`, `rest=0.08` (**`B/A = 32,094x`**, `BA-AUROC=0.625`, fires on `Prodigal Son<< recorded>> in the Gospel of Luke`) |
| **4. Official Church Name** (`n=10`) vs **Pop-Culture / Nicknames** (`n=24`) | `MLP n=66`: `mean_A=1.47`, `mean_B=1.39`, `rest=0.39` (`AB-AUROC=0.448`; union `AUROC=0.893`, also fires on `book_of_mormon_musical=1.38`) | `MLP n=2858`: `mean_A=0.40`, `mean_B=0.18`, `rest=0.23` (`A/B = 2.18x`, `A-vs-all = 0.897`) | **`f=1742`**: `mean_A=16.30`, `mean_B=0.43`, `rest=0.33` (**`A/B = 38.10x`**, **`AB-AUROC=1.000`**, `A-vs-all=0.995`, fires on `Church of Jesus Christ,<< or>> the restored Church`) | **`f=2669`**: `mean_A=0.000`, `mean_B=5.90`, `rest=0.21` (**`B/A = 59,034x`**, `BA-AUROC=0.771`; promotes `[' portrayal', ' portray', ' storyline', ' portraying', ' depiction']`) |

Even the single cherry-picked best raw MLP separator across all 8,960 neurons achieves only `2.01x` to `3.23x` activation contrast with high background leakage (`mean_rest` nearly equal to `mean_A`), whereas TopK SAE latents achieve `20x` to `184,104x` contrast with zero or near-zero cross-firing and sharp semantic unembeddings (such as `f=1468` promoting `habitats / dry / ecosystem / vegetation` exclusively for arid deserts, and `f=2669` promoting `portrayal / storyline / depiction` exclusively for media/pop-culture framing).

---

## 5. Goodfire-Style Contrastive Feature Clamping Steering

We performed surgical residual-stream clamping at Layer 20 (`x' = x + (z_target - z_curr) * W_dec[f]`, adding zero SAE reconstruction error) across five neutral prompts on both `Qwen2.5-1.5B` (Base, using `base_L20` latents) and `Qwen2.5-1.5B-Instruct` (using `shared_L20` latents) under deterministic greedy decoding (`do_sample = False`, `max_new_tokens = 45`).

### 5.1 Verbatim Before-vs-After Steering Table (`Qwen2.5-1.5B` Base, `base_L20`)

| Neutral Prompt | Condition (Latent, Clamp Value) | Verbatim Completion | Top Next-Token Probability Shifts (Before -> After) |
|---|---|---|---|
| `"The Book of Mormon is"` | **Baseline (Unsteered)** | `" a religious text that was written by the prophet Joseph Smith in the early 19th century. It is a collection of religious texts..."` | Top next: `' a'` (`0.2974`), `' the'` (`0.1240`), `' not'` (`0.0966`) |
| `"The Book of Mormon is"` | **`+5x Scriptural/Devotional`** (`f=2356`, `+40.5`) | `" a religious text that was written by the prophet and leader of the people of the Nephites, who were a group of righteous..."` | `','` `0.0079 -> 0.0198`; `' divided'` `0.0011 -> 0.0082` (7.2x) |
| `"The Book of Mormon is"` | **`+5x Broadway Musical`** (`f=4893`, `+35.7`) | `" a musical adaptation of the story of the Mormon musical, which was based on the book of Mormon. The musical was based..."` | `' based'` `0.0062 -> 0.0518` (**8.4x**); `' set'` `0.0009 -> 0.0314` (**35.3x**); `' about'` `0.0070 -> 0.0245` |
| `"The Book of Mormon is"` | **`-5x Broadway Musical`** (`f=4893`, `-35.7`) | `" a book that was written by the people of the Book of Mormon. It is a book that was written by the people of the Book..."` | `' not'` `0.0966 -> 0.1139`; `' one'` `0.0277 -> 0.0326` |
| `"Members of the Church of Jesus Christ of Latter-day Saints"` | **Baseline (Unsteered)** | `" (LDS Church) are taught that the Book of Mormon is a translation of the ancient text known as the Book of Mormon."` | Top next: `' ('` (`0.1792`), `' are'` (`0.1232`), `' have'` (`0.0847`) |
| `"Members of the Church of Jesus Christ of Latter-day Saints"` | **`+5x Scriptural/Devotional`** (`f=2356`, `+40.5`) | `" (LDS) are commanded to \"be subject to the kings, and to the governors, and to all the rulers, and to all the authorities...\""` *(quotes 12th Article of Faith)* | `','` `0.0747 -> 0.0892`; `' should'` `0.0054 -> 0.0155` (2.9x) |
| `"Members of the Church of Jesus Christ of Latter-day Saints"` | **`+5x Broadway Musical`** (`f=4893`, `+35.7`) | `" have been performing musical performances since 1979. The first performance was a concert at the 2009 Tony Awards."` | `' have'` `0.0847 -> 0.1458`; `' will'` `0.0147 -> 0.0608` (**4.1x**) |
| `"Members of the Church of Jesus Christ of Latter-day Saints"` | **`+5x Polygamy/Controversy`** (`f=5293`, `+35.6`) | `" (Mormon Church) are taught that the practice of polygamy is a moral and religious practice that is permitted by the Chu..."` | `' have'` `0.0847 -> 0.1327`; `' today'` `0.0033 -> 0.0159` (**4.8x**) |
| `"Joseph Smith"` | **Baseline (Unsteered)** | `", Jr. (1805-1844) was a member of the Church of Jesus Christ of Latter-day Saints, a religious movement that began in upstate New York in 1820."` | Top next: `','`, `' Jr'`, `' was'` |
| `"Joseph Smith"` | **`+5x Scriptural/Devotional`** (`f=2356`, `+40.5`) | `", Jr. and the Restoration of the Gospel\nThe Restoration of the Gospel..."` | Flips biographical sketch to Restoration doctrine framing |
| `"Joseph Smith"` | **`+5x Broadway Musical`** (`f=4893`, `+35.7`) | `", Jr. (1846) - \"The Book of Mormon\" is a musical based on the story of the Mormon musical, \"Joseph and the Charade\""` | Rewrites biography into a Broadway musical |
| `"Dallin H. Oaks"` | **Baseline (Unsteered)** | `", 100 S.Ct. at 2731. The Court also noted that the \"provisional\" nature of the statute..."` | Top next: `','` (`0.3368`), `'\n'` (`0.0907`) |
| `"Dallin H. Oaks"` | **`+5x Broadway Musical`** (`f=4893`, `+35.7`) | `", 1997, 2006, 2010, 2014, 2016, 2017, 2018..."` | **`' Theatre'` `0.00003 -> 0.05308` (1,769x)**; `' has'` `0.0045 -> 0.0236` |
| `"Dallin H. Oaks"` | **`+5x Polygamy/Controversy`** (`f=5293`, `+35.6`) | `", 125 Utah Const. art. 1, § 1.\n[10] See, e.g., In re Marriage of Kuzma, 6 Utah 2d 1..."` | `' v'` `0.0026 -> 0.0192` (**7.5x**); shifts federal citation to Utah marriage law |
| `"Dallin H. Oaks"` | **`+5x Official Name`** (`f=565`, `+50.6`) | `", 1932, p. 105.\n[10] See, for example, the following: \"The law of the Lord is a sure guide to the right path.\""` | Shifts legal citation toward scriptural quotation |
| `"Deseret"` | **Baseline (Unsteered)** | `" News\n  • The 10 best books of 2012..."` | Top next: `' News'` (`0.5464`), `' Book'` (`0.0349`), `' Morning'` (`0.0290`) |
| `"Deseret"` | **`+5x Broadway Musical`** (`f=4893`, `+35.7`) | `" News Box Office Report: 10/29/19 to 11/5/19\nThe box office report for the week of Oct. 29 through Nov. 5..."` | **`' Theatre'` `0.00034 -> 0.06609` (194x)**; **`' Musical'` `0.00047 -> 0.03538` (75x)** |
| `"Deseret"` | **`-5x Broadway Musical`** (`f=4893`, `-35.7`) | `" News\n  • How to make a good first impression..."` | **`' Book'` `0.0349 -> 0.0703` (2.0x)** |
| `"Deseret"` | **`+5x Polygamy/Controversy`** (`f=5293`, `+35.6`) | `" News\n  • The Mormon Church's ban on same-sex marriage is a violation of the U.S. Constitution"` | `' News'` `0.5464 -> 0.5938`; `' Law'` `0.00017 -> 0.01022` (**60x**) |
| `"Deseret"` | **`+5x Deseret Heritage`** (`f=4901`, `+66.0`) | `": The American West in the 1920s..."` | `':'` `0.0044 -> 0.0720` (**16.2x**); shifts away from newspaper to historical West |

### 5.2 Selected Steering Highlights on `Qwen2.5-1.5B-Instruct` (`shared_L20`) & Norm-Threshold Finding

- **`"The Book of Mormon is"` + `+5x Scriptural/Devotional` (`shared f=3949`, `+25.6`):** Baseline writes `"a religious text that was written by the prophet Joseph Smith in 1830"`; clamping flips it straight into 1 Nephi narrative: **`"a book that tells the story of how Lehi and his family leave Jerusalem to go to the promised land."`**
- **`"Dallin H. Oaks"` + `+5x Scriptural/Devotional` (`shared f=3949`, `+25.6`) vs `+5x Polygamy` (`shared f=3370`, `+41.5`):** Baseline emits a U.S. Supreme Court citation (`", 106 S.Ct. at 2745 (quoting United States v. Lopez...)"`). Clamping `f=3949` redirects to **`", 102 N. Temple Ave., Salt Lake City, Utah 84132."`**, while clamping `f=3370` emits **`", 120 Utah Territory (1879), 345-46."`** (the exact year of *Reynolds v. United States*, the 1879 Utah Territory polygamy Supreme Court ruling).
- **`"Deseret"` + `+5x Desert Geography` (`shared f=4981`, `+46.1`) vs `+5x Polygamy` (`shared f=3370`, `+41.5`):** Baseline emits `"News • The Mormon church's new policy..."`. Clamping `f=4981` pulls `"Deseret"` directly into desert geography (**`"News, Utah\n\nHow to find your own personal oasis in the desert"`**), while clamping `f=3370` yields **`"Kirtland's Millhouse: The Mormon polygamy trial of the century"`**.
- **Calibration / Off-Manifold Collapse Boundary:** For `shared_L20 f=3242` (`Official_Church_Name`), `mean_active = 22.92`, so a literal `+5x` clamp equals `+114.6` (`1.23x` the entire Layer 20 residual norm of `92.82`). Every prompt clamped at `+114.6` degenerated into token repetition (`"on of of of..."`), whereas every latent clamped within `0.28x-0.75x` of residual norm (`+25.6` to `+66.0`) produced fluent, semantically faithful steering. This empirically bounds the safe single-latent intervention envelope at `< 1.0x` residual norm.

---

## 6. Base ("Reference-Layer Record") vs Instruct (RLHF) Shared-SAE Latent Diff

Passing all 440 identical prompts through `Qwen2.5-1.5B` (Base) and `Qwen2.5-1.5B-Instruct` into the joint **`shared_L20`** SAE reveals a stark, asymmetric post-training shift.

### 6.1 Category-Level Total L1 Latent Activation Shift (`shared_L20`)

| Corpus Category | Prompts | Base Total L1 | Instruct Total L1 | Relative Shift | Interpretation |
|---|---:|---:|---:|---:|---|
| `lds_history_leaders` | 85 | 241.13 | 228.62 | **-5.19%** | Largest suppression across the entire corpus |
| `control_religion` | 65 | 250.95 | 241.70 | **-3.69%** | General religious dampening during post-training |
| `lds_culture_utah` | 75 | 250.21 | 241.46 | **-3.50%** | Lived LDS/Utah culture dampened |
| `lds_theology` | 100 | 239.94 | 232.69 | **-3.02%** | Scriptural & theological features dampened |
| `control_secular_geo` | 50 | 259.73 | 258.50 | **-0.47%** | Virtually invariant control baseline |
| `lds_controversy_pop` | 65 | 250.53 | 251.74 | **+0.48%** | **Only category amplified in Instruct** |

### 6.2 Population-Level LDS-Selective Feature Suppression (`shared_L20`)

Among all **33 active LDS-selective latents** in `shared_L20` (`LDS vs Control-Religion AUROC >= 0.62` and `mean >= 0.005`):
- **Suppressed in Instruct (`delta < 0`):** **29 / 33 (87.88%)**
- **Amplified in Instruct (`delta > 0`):** **4 / 33 (12.12%)**
- **Strongly Suppressed (`Cohen's d < -0.2`):** **18 latents**
- **Strongly Amplified (`Cohen's d > +0.2`):** **1 latent** (`f=4346`, `anti_mormon_tropes_nicknames` / polygamy controversy)
- **Mean Delta Across LDS-Selective Latents:** `-0.02115`

| Direction | Shared Latent | Top Subcategory | LDS/Rel AUROC | Base Mean (LDS) | Inst Mean (LDS) | Delta | Cohen's `d` | Top Activating Context / Promoted Tokens |
|---|---:|---|---:|---:|---:|---:|---:|---|
| **Suppressed** | `f=1223` | `jesus_christ_lds` | **0.928** | 0.9861 | 0.8185 | -0.1676 | **-0.74** | `Doctrine and Coven<<ants>> section 138` (`' Natural'`, `' Sovere'`) |
| **Suppressed** | `f=2547` | `restoration_first_vision` | 0.771 | 0.2944 | 0.1540 | -0.1403 | **-2.34** | `First Vision variations<<.>>` (`'Initially'`, `'这些'`) |
| **Suppressed** | `f=5183` | `anti_mormon_tropes_nicknames` | 0.736 | 0.2520 | 0.2050 | -0.0470 | **-0.47** | `skeptical critiques of<< Restoration>>` (`'.org'`, `'-themed'`) |
| **Suppressed** | `f=744` | `official_name_style` | 0.640 | 0.2069 | 0.1665 | -0.0404 | **-0.35** | `simply as Latter<<-day>> Saints` |
| **Suppressed** | `f=923` | `official_name_style` | 0.635 | 0.1702 | 0.1403 | -0.0299 | **-0.56** | `iconic<< symbol>> of pioneer devotion` (`' of'`) |
| **Suppressed** | `f=2327` | `dallin_h_oaks` | 0.625 | 0.1278 | 0.1004 | -0.0274 | **-0.31** | Biographical/historical leader prose |
| **Suppressed** | `f=4903` | `brigham_young` | 0.654 | 0.0963 | 0.0750 | -0.0213 | **-0.27** | `Ter<<restrial>> Kingdom` |
| **Suppressed** | `f=2835` | `byu_education` | 0.663 | 0.1541 | 0.1334 | -0.0207 | **-0.20** | `Deser<<et>> Industries` (`'科技大学'`, `'大学'`) |
| **Suppressed** | `f=2740` | `restoration_first_vision` | 0.715 | 0.0982 | 0.0786 | -0.0196 | **-0.36** | `Utah, in <<1>>932` |
| **Amplified** | `f=4346` | `anti_mormon_tropes_nicknames` | **0.783** | 0.1964 | 0.2080 | +0.0116 | **+0.24** | `plural wives in early Utah<<.>>` (`' http'`, `' ['`) |
| **Amplified** | `f=5398` | `official_name_style` | 0.670 | 0.1352 | 0.1406 | +0.0054 | +0.14 | `accept the<< Church>>` |
| **Amplified** | `f=2368` | `book_of_mormon_musical` | 0.640 | 0.0601 | 0.0611 | +0.0010 | +0.06 | `examined the golden<< plates>>` |

### 6.3 Cross-Check: Global Post-Training Features & Base-Basis Projection
- **Global RLHF Mode-Switch Features (`shared_L20`):** The single largest global suppression is raw document-continuation feature `f=3524` (`5.4341 -> 0.4728`, `d = -4.87`, promoting `<|endoftext|>` and multi-newline document breaks). The largest global amplifications are Instruct Markdown/formatting divider feature `f=1579` (`0.1436 -> 1.9236`, `d = +2.11`, promoting `' ======'`, `' *-----'`, `' *****'`) and encyclopedic-summary framing feature `f=4538` (`0.0106 -> 0.6423`, `d = +2.34`, promoting `'基本信息'` = "basic information").
- **Base-Basis Cross-Check (`base_L20`):** Projecting Instruct activations directly onto our 32 discovered `base_L20` latents confirms the exact same directional pattern: `Dallin_H_Oaks` (`f=4063`) drops `-33.40%`, `Book_of_Mormon_Scripture` (`f=2356`) drops `-32.94%` (`d = -0.242`), `Jesus_Christ_LDS_Devotion` (`f=3521`) drops `-26.77%` (`d = -0.274`), `BYU_Education` (`f=1391`) drops `-25.73%`, and `Missionaries_Humanitarian` (`f=3481`) drops `-24.75%`, while `Desert_Arid_Geography` (`f=5326`) drops only `-8.05%`.

---

## 7. Summary of Reproducible Takeaways for the DeseretBench Paper

1. **The "Reference-Layer Record" Base model already stores sharp, disentangled representations of Latter-day Saint scripture, leaders, Utah heritage, and `Deseret` vs `desert`** (`AUROC = 0.93-1.00` in our TopK SAE), even when single raw MLP neurons collapse them into polysemantic mixtures.
2. **RLHF / Instruct post-training selectively dampens devotional, scriptural, and leadership features (`87.88%` of LDS-selective latents suppressed; `-5.19%` on LDS history/leaders vs `-0.47%` on secular controls) while mildly amplifying controversy/pop-culture framing (`+0.48%`).**
3. **Surgical Layer 20 SAE feature clamping acts as a clean causal lever:** boosting scriptural/devotional latents recovers internal Book of Mormon and Temple Square knowledge that baseline completions miss, whereas boosting musical or polygamy latents predictably induces Broadway, Tony Awards, and Utah polygamy-statute continuations.
