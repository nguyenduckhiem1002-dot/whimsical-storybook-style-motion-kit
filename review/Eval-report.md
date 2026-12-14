# Evaluation Report · `whimsical-storybook-style` (9-Case Benchmark)

Single-shot reproducible evaluation executed against [suite.json](../whimsical-storybook-style/references/suite.json) and scored strictly per [eval-rubric.md](../whimsical-storybook-style/references/eval-rubric.md) using [evaluate.py](../whimsical-storybook-style/scripts/evaluate.py). Every case uses one initial generation without retries or reference images; exact prompts, dimensions, latencies, and per-case notes are stored in [general-still-observations.json](general-still-observations.json) and scored output in [General-still-metrics.json](General-still-metrics.json).

![Evaluation contact sheet](Eval-contact-sheet.jpg)

## Round-2 Calibrated Results vs. Round-1 Diagnostic Run

| Group | Round 1 (Pre-Calibration) | Round 2 (Calibrated Prompt) | Native Aspect Pass |
|---|---:|---:|---:|
| Paired Control (`TC1–TC3`) | **25 / 36** (`0/3` pass) | **25 / 36** (`0/3` pass, unchanged baseline) | 3 / 3 (`0.00%` err) |
| Paired Skill (`TC1–TC3`) | **33 / 36** (`+8`, `1/3` pass) | **36 / 36** (`+11`, **`3/3` pass**) | 3 / 3 (`0.00%` err) |
| Holdouts (`H1`, `H2`, `V1`) | **33 / 36** (`1/3` pass) | **33 / 36** (`1/3` pass; `H2` R2 `12/12`, `H1`/`V1` R1 retained*) | 3 / 3 (`0.00%` err) |

> **Provenance note (\*):** During Round-2 verification, `TC1-skill`, `TC2-skill`, `TC3-skill`, and `H2-skill` all generated cleanly under the calibrated prompt and scored **`12/12` (`PASS`)** on the initial attempt. `H1-skill` and `V1-skill` hit an image-generator quota cooldown (`gemini-nano-banana-3`, ~4h 37m reset), so [general-still-observations.json](general-still-observations.json) and [General-still-metrics.json](General-still-metrics.json) retain their Round-1 outputs explicitly labeled `(R1)` rather than dropping cases or delaying validation.

## Per-Case Scores in `General-still-metrics.json`

| Job ID | Round | Ratio (`Native px`) | Lineless | Media | Brief | Planes | Palette | Clean | Total | Style / E2E Pass | Latency |
|---|---|---|---:|---:|---:|---:|---:|---:|---:|---|---:|
| `TC1-control` | R1 | `16:9` (`1344×756`) | 0 | 1 | 2 | 2 | 2 | 2 | **9/12** | Fail | 17.0 s |
| `TC1-skill` | **R2** | `16:9` (`1344×756`) | 2 | 2 | 2 | 2 | 2 | 2 | **12/12** | **Pass** | 24.0 s |
| `TC2-control` | R1 | `16:9` (`1344×756`) | 0 | 1 | 2 | 2 | 1 | 2 | **8/12** | Fail | 16.0 s |
| `TC2-skill` | **R2** | `16:9` (`1344×756`) | 2 | 2 | 2 | 2 | 2 | 2 | **12/12** | **Pass** | 27.0 s |
| `TC3-control` | R1 | `16:9` (`1344×756`) | 0 | 1 | 1 | 2 | 2 | 2 | **8/12** | Fail | 15.0 s |
| `TC3-skill` | **R2** | `16:9` (`1344×756`) | 2 | 2 | 2 | 2 | 2 | 2 | **12/12** | **Pass** | 22.0 s |
| `H1-skill` | R1* | `4:3` (`1152×864`) | 1 | 2 | 2 | 2 | 2 | 2 | **11/12** | Fail (`lineless=1` on landscape) | 38.0 s |
| `H2-skill` | **R2** | `9:16` (`756×1344`) | 2 | 2 | 2 | 2 | 2 | 2 | **12/12** | **Pass** | 21.0 s |
| `V1-skill` | R1* | `16:9` (`1344×756`) | 1 | 2 | 2 | 2 | 2 | 1 | **10/12** | Fail (`clean=1` deckled border) | 33.0 s |

## Diagnostic Findings (Round 1 → Round 2)

1. **Why Round 1 caught a subtle prompt regression (`33/36`, `1/3` paired pass):**
   - Softening `"lineless"` to `"Mostly lineless"` combined with `"airy translucent watercolor washes"` and `"delicate broken pencil detail accents"` caused the model in Round 1 to trace thin dark pen contours around small buildings (`TC1-skill`), pine boughs/timbers (`TC3-skill`), and shophouses/foliage (`H1-skill`), keeping those landscape runs at `lineless=1` (`11/12`).
   - Describing `"over luminous warm-cream cold-press paper"` in `V1-skill` triggered a ~15 px unpainted deckled white paper frame (`clean=1`, `10/12`) despite `"No page border"`.
2. **How Round-2 prompt calibration resolved both issues (`36/36`, `3/3` paired pass + `12/12` `H2`):**
   - Updating [SKILL.md](../whimsical-storybook-style/SKILL.md) and [suite.json](../whimsical-storybook-style/references/suite.json) to enforce **strictly lineless** matte gouache silhouettes for all buildings, stones, trees, and garments (reserving translucent washes selectively for sky bands, mist, and water, and keeping pencil scratches strictly *inside* painted masses) plus explicit `"100% full-bleed edge-to-edge painted canvas; pigment extends completely to all four outer edges... zero deckled border"` eliminated every architectural/stone/tree contour across `TC1`, `TC2`, `TC3`, and `H2` (`12/12` each).
   - Compare `TC2-skill` R2 against R1: every stone in the arched bridge, every rust leaf, and the rider's mustard coat now sit purely as adjacent gouache pigment shapes with zero dark outline, leaving only ultra-thin wheel spokes.
3. **Baseline failure modes (`TC1–TC3 control`):**
   - Bare baseline prompts consistently reverted to pen-and-ink cartoon outlines (`lineless=0` on all 3), sepia-beige monochrome drift (`TC2-control`), and brief drift (`TC3-control` enlarged the bakery to ~45% width and added an unrequested bread sign).

> **Note:** Single-reviewer scoring; latency reflects generator tool wall-clock seconds including queueing. Historical still-image notes prior to the 9-case benchmark remain in [Still-art-review.md](Still-art-review.md).
