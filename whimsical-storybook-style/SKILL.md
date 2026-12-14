---
name: whimsical-storybook-style
description: Create images or runnable image prompts in a vintage folk-art picture-book style with lineless matte gouache, airy watercolor and colored-pencil texture. Use on explicit requests for this look, including Vietnamese "minh họa sách thiếu nhi" with cổ tích/gouache cues, matching picture-book scenes, or a storybook parallax keyframe. Do not apply just because a request mentions children, a bicycle, or a landscape.
---

# Whimsical storybook illustration

Use matte opaque gouache for land, figures and architecture; use transparent watercolor selectively in sky, mist and water. Define shapes through adjacent color values, not brown or black contours. Use small directional pencil scratches and dry brush inside the painted shapes. Painted paper should feel tactile without making the image look stained or uniformly beige. Build depth from flat overlapping planes and a readable focal silhouette, with restrained cool shadows and warm accents. Allow small functional or expressive marks (e.g. spokes, eyes, expressive mouths, a kite string, comic sound ticks, floating notes, or white night breath trails). These are not an excuse for tracing silhouettes.

## Video-opening reference preset

When the user asks to match the supplied storybook video, use [the opening reference](references/video-opening.md) for the full `0:00–0:29` 2D storybook opening (daytime wide vista, panning expressive close-up, bustling character/crowd tableau, and nocturnal lullaby—including caricatured human proportions, day/night palettes, and sound emanata). Treat the `0:30–0:40` pivot to moody 3D CGI as an explicit style boundary and exclude 3D CGI rendering unless the user explicitly asks for that two-act 2D→3D contrast. Prefer flat, cut-paper-like silhouettes and small scenery over a softly realistic landscape. Treat the motion notes as an optional extension, not a requirement for still images. The video does not replace the general style for other requests.

## Choose the requested output

- **Single image (default):** Preserve the user's setting, objects, mood and canvas. If unspecified, use a book spread or video framing appropriate to the delivery; target 4:3 for a standalone spread or 16:9 for a video shot. Don't turn a Vietnamese market into a European village; the style is a medium and shape language, not a geography requirement.
- **Prompt only:** Return a finished English prompt with the same subject and constraints. Do not call the generator.
- **Series:** Generate an anchor first. Record 3–5 identity traits, using specific shapes/colors for wardrobe, character and props, and preserve 1–2 recurring landmarks or motif rhymes (e.g. day sun ↔ night moon, bridging creature/prop) across multi-shot storybook sequences. Pass the approved anchor image when the tool supports references. Specify what changes in the next shot and what must stay fixed. Check continuity against the anchor at normal size and zoomed in; if reference input isn't available, be explicit that text alone is weaker.
- **2.5D:** A keyframe is one composite with clearly separated foreground, midground and background planes; leave separation around the focal silhouette and avoid tangent overlaps. For editable layers or motion, follow [the motion handoff and checks](references/motion-production.md). Deliver real independent plates and alpha assets, their placement/timing, and a verified render when the user asks for video. Do not count a keyframe or an image of a layer sheet as editable layers.

## Prompt and inspect

1. Preserve the brief and only add style instructions that serve it. Start the style block with lineless gouache then watercolor and pencil. Name what belongs on each plane and where cool/warm separation helps. Keep one or two storytelling motifs, and add none if the brief is already busy.
2. Close with full-bleed artwork only and explicit exclusions (ink/sepia outlines, lettering, border, watermark, glossy CGI), except where the user has asked for a particular element. For nocturnal scenes, use deep twilight painted washes with warm window/moon accents and delicate white drawn motifs rather than dark ink marks or flat digital black. Don't encode color names as hex tokens in generation prompts.
3. Generate via the available image tool. Visually verify key subject constraints, no unintended contours/text, a readable silhouette, actual canvas dimensions, and any safe area/placement. For a requested exact ratio, verify the file; if native outputs differ, propose or make a centered crop only when its content loss is acceptable. Recheck the cropped frame's focal items and safe space. Never distort to force a match. Keep the original when a crop is made.
4. If a requirement fails, name the cause and change only the relevant instruction (or fix the export crop); don't rerun in a loop. State what remains unverified.

For regression or evaluation, use [the test protocol](references/eval-rubric.md) and [the scene fixtures](references/suite.json). The optional [runner](scripts/evaluate.py) emits the versioned benchmark prompts and validates score records; it never calls a paid generator.
