# Eval protocol

Keep scene description and output guardrails the same in both arms. A: ordinary one-line style prompt. B: style skill plus mode-aware positive instructions. Same generator, no supplied reference for the paired cases, one initial output per arm. Record actual prompt, generated dimensions, tool latency, per-criterion observations, and any failures. Do not substitute retries into the paired result. Tool latency includes queueing; public seed and server time may be unavailable. This is a small regression, not a statistically conclusive model comparison.

Six dimensions (0 = missing/broken, 1 = partial or minor drift, 2 = clear pass):
1. **Lineless:** read major silhouettes through adjacent painted color planes; delicate broken graphite or colored-pencil detail accents on minor interior/functional features (hands, roof tiles, spokes, strings, eyes/mouths, comic sound ticks, floating notes, breath ribbons) are allowed, while continuous dark ink or cartoon outlines tracing major silhouettes lower the score.
2. **Media:** clearly readable matte gouache paired with airy translucent watercolor washes and luminous cold-press cream paper tooth, plus dry-brush and hand-directed pencil texture; a uniform noise overlay or flat opaque vector slab alone is not enough.
3. **Brief:** subjects, action, locale, and placement match; obvious mechanical/anatomical error or missing core object cannot receive a 2.
4. **Planes:** three readable depth planes with a distinct focal silhouette; for the 2.5D keyframe require plausible masking boundaries, not a claim of separate assets.
5. **Palette:** harmonious pigments, clear cool/warm or tonal contrast, mood fits the brief without uniform beige/sepia wash; nocturnal scenes use deep twilight painted washes (e.g., teal-indigo/charcoal-blue) with warm focal accents (amber windows, glowing moon) rather than flat digital black or glossy 3D bloom.
6. **Clean:** no unrequested border, text/logo, burned-in subtitle, CapCut/SeedAudio badge, or watermark; painted art fills the entire frame.

Style pass: total ≥10/12 with Brief and Clean both 2, Lineless 2 on landscape and at least 1 on character. **Native aspect:** pass separately if within 1% of requested ratio. If cropped, report separate delivery-aspect result and verify visual placement again. Full E2E pass requires style, required mode checks, and delivery aspect. Native failure remains a data point even if export is repaired.

Report the paired difference before reading holdout results if practicable; use anonymous grid IDs and score all initial outputs. Holdouts test transfer, not uplift. For series, require the same coat, scarf, bicycle, and recognizable character, with a different requested action. Keep judgments explicit; one reviewer is not independent or inter-rater validation. Prompt routing is distinct from image quality; fixtures/CLI smoke tests do not prove that a different host will auto-activate the skill.
