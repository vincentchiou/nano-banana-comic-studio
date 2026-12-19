# Styles, Layouts & ImageGen Prompt Guide

## 1. Art Styles (`style`)

| Style Key | Visual Description for ImageGen Prompt | Best For |
| :--- | :--- | :--- |
| `classic` | Clean ink linework, balanced cel-shading, expressive comic book framing | General stories |
| `ohmsha` | Japanese educational manga style, clean monochrome/screentone or soft color, expressive chibi/guide characters, clear diagrams | Technical guides, tutorials |
| `dramatic` | High-contrast lighting, deep shadows, dynamic speed lines, bold foreshortening | Action, breakthroughs, climax |
| `warm` | Soft watercolor/gouache texture, warm pastel palette, gentle linework | Biographies, slice-of-life |
| `sepia` | Vintage ink & sepia wash, cross-hatching, retro paper grain | Historical narratives |
| `vibrant` | Saturated pop colors, energetic thick-and-thin outlines, modern webtoon polish | Youth, comedy, SNS |
| `wuxia` | Chinese ink-wash (shuimo) brushwork blended with sharp martial-arts comic lines | Martial arts, fantasy |
| `shoujo` | Delicate fine-line Japanese manga, expressive eyes, floral/sparkle screen effects | Romance, emotional drama |

---

## 2. Panel Layouts (`layout`)

| Layout Key | Grid / Structure | Default Aspect |
| :--- | :--- | :--- |
| `standard` | 2×2 or 2×3 balanced comic page grid with clean gutters | `3:4` |
| `yonkoma` | Vertical 4-panel strip (起承轉合) with uniform panel heights | `3:4` or `9:16` |
| `webtoon` | Vertical continuous scroll, tall breathing room between panels | `9:16` |
| `cinematic` | 3-row widescreen letterbox panels (16:9 per row) | `4:3` or `16:9` |
| `dense` | 6–8 information-rich panels per page with callout zones | `3:4` |
| `splash` | 1–2 dominant feature panels occupying 60–100% of page | `3:4` |
| `mixed` | Asymmetric dynamic grid mixing large focal panels and reaction insets | `3:4` |

---

## 3. ImageGen Prompt Templates

### A. Character 4-View Sheet Prompt
```text
Character design reference sheet for [CHARACTER_NAME], [ART_STYLE] style.
Clean white background, 4 views side-by-side: front view, 3/4 view, side profile, back view, plus 3 small facial expression portraits (happy, surprised, focused).
Consistent details: [HAIR], [EYES], [OUTFIT], [ACCESSORIES], [COLOR_PALETTE].
No text labels, no watermarks, crisp model sheet.
```

### B. Panel Prompt (Decoupled Lettering Mode — Recommended for CJK)
```text
Single comic panel in [ART_STYLE] style.
Composition: [SHOT_TYPE], [CAMERA_ANGLE].
Scene & Action: [VISUAL_DESCRIPTION].
Characters: Match the exact appearance, face, hair, and outfit of the attached character reference image(s).
Framing constraint: Leave clean negative space in the [TOP_LEFT / TOP_RIGHT] corner for a speech bubble.
STRICTLY NO text, NO speech bubbles, NO captions, NO watermarks in the image.
```

---

## 4. `storyboard.json` Schema Example

```json
{
  "project": "my-comic",
  "style": "ohmsha",
  "layout": "yonkoma",
  "aspect_ratio": "3:4",
  "language": "zh-TW",
  "lettering_mode": "decoupled",
  "characters": [
    {
      "id": "hero",
      "name": "小嵐",
      "visual_traits": "short dark-blue bob hair, round glasses, bright eyes",
      "outfit": "yellow hoodie over white t-shirt, denim jeans",
      "reference_image": "characters/hero.png"
    }
  ],
  "pages": [
    {
      "page_number": 1,
      "panels": [
        {
          "panel_id": "p01_panel01",
          "shot_type": "medium shot",
          "camera_angle": "eye-level",
          "characters_in_frame": ["hero"],
          "visual_prompt": "小嵐 sitting at a desk staring at a glowing laptop with a curious expression, cozy studio room",
          "dialogue": [
            {
              "speaker": "小嵐",
              "text": "用 ImageGen 來畫漫畫試試看！",
              "bubble_type": "speech",
              "position": "top-right"
            }
          ]
        }
      ]
    }
  ]
}
```
