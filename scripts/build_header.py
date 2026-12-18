#!/usr/bin/env python3
"""
build_header.py - Generate the animated monochrome 'ikigai' + glassmorphic pill
GitHub README header SVG.

Processes 4 photos into cohesive high-contrast monochrome halftone-textured panels
and embeds them into a smooth, GitHub-safe animated SVG (pure CSS @keyframes).
"""

from __future__ import annotations

import base64
import io
import math
from pathlib import Path
from PIL import Image, ImageEnhance, ImageOps


def smart_crop_and_grade(
    path: Path,
    target_w: int,
    target_h: int,
    focal_x: float = 0.5,
    focal_y: float = 0.5,
    zoom: float = 1.0,
    halftone_strength: float = 0.08,
    fit_contain: bool = False,
) -> str:
    """Crop or fit image, grade to monochrome film, return base64 JPEG data URI."""
    img = Image.open(path)
    img = ImageOps.exif_transpose(img).convert("RGB")

    if fit_contain:
        # Preserve full meme/typography without cropping any words
        img = ImageOps.pad(img, (target_w, target_h), color=(244, 244, 244), centering=(0.5, 0.5))
    else:
        src_w, src_h = img.size
        target_ratio = target_w / target_h
        src_ratio = src_w / src_h

        if src_ratio > target_ratio:
            crop_h = src_h / zoom
            crop_w = crop_h * target_ratio
        else:
            crop_w = src_w / zoom
            crop_h = crop_w / target_ratio

        cx = src_w * focal_x
        cy = src_h * focal_y

        left = max(0.0, min(src_w - crop_w, cx - crop_w / 2.0))
        top = max(0.0, min(src_h - crop_h, cy - crop_h / 2.0))
        right = left + crop_w
        bottom = top + crop_h

        img = img.crop((int(left), int(top), int(right), int(bottom)))
        img = img.resize((target_w, target_h), Image.Resampling.LANCZOS)

    # Monochrome editorial grading
    gray = ImageOps.grayscale(img)
    gray = ImageOps.autocontrast(gray, cutoff=1)
    gray = ImageEnhance.Contrast(gray).enhance(1.16)

    # Subtle halftone / paper-dot texture overlay for cohesive vintage print look
    if halftone_strength > 0:
        px = gray.load()
        for y in range(target_h):
            for x in range(target_w):
                dot = math.sin(x * 1.15) * math.sin(y * 1.15)
                val = px[x, y] + int(dot * 255 * halftone_strength)
                px[x, y] = max(0, min(255, val))

    buf = io.BytesIO()
    gray.save(buf, format="JPEG", quality=82, optimize=True)
    b64 = base64.b64encode(buf.getvalue()).decode("ascii")
    return f"data:image/jpeg;base64,{b64}"


def build_svg(panels: list[dict], out_path: Path) -> None:
    """Assemble the 800x400 smooth animated SVG header."""
    p1, p2, p3, p4 = panels

    svg = f'''<svg xmlns="http://www.w3.org/2000/svg" viewBox="0 0 800 400" width="800" height="400" role="img" aria-label="Jagrati Sharma - what is my ikigai">
  <defs>
    <!-- Fine paper-grid background -->
    <pattern id="paperGrid" width="16" height="16" patternUnits="userSpaceOnUse">
      <rect width="16" height="16" fill="#ececec"/>
      <path d="M 16 0 L 0 0 0 16" fill="none" stroke="#dedede" stroke-width="0.8"/>
    </pattern>

    <!-- Subtle edge vignette -->
    <radialGradient id="vignette" cx="50%" cy="48%" r="68%">
      <stop offset="55%" stop-color="#ececec" stop-opacity="0"/>
      <stop offset="100%" stop-color="#bdbdbd" stop-opacity="0.42"/>
    </radialGradient>

    <filter id="panelShadow" x="-5%" y="-5%" width="110%" height="112%">
      <feDropShadow dx="0" dy="5" stdDeviation="6" flood-color="#000000" flood-opacity="0.20"/>
    </filter>

    <!-- Glassmorphic pill clip & filters (from reference video) -->
    <clipPath id="pillClip">
      <rect x="210" y="152" width="380" height="96" rx="48"/>
    </clipPath>

    <filter id="pillShadow" x="-12%" y="-25%" width="124%" height="160%">
      <feDropShadow dx="0" dy="10" stdDeviation="12" flood-color="#000000" flood-opacity="0.28"/>
    </filter>

    <filter id="auroraBlur" x="-30%" y="-30%" width="160%" height="160%">
      <feGaussianBlur stdDeviation="24"/>
    </filter>

    <linearGradient id="pillSheen" x1="0%" y1="0%" x2="0%" y2="100%">
      <stop offset="0%" stop-color="#ffffff" stop-opacity="0.48"/>
      <stop offset="40%" stop-color="#ffffff" stop-opacity="0.10"/>
      <stop offset="75%" stop-color="#000000" stop-opacity="0.06"/>
      <stop offset="100%" stop-color="#ffffff" stop-opacity="0.25"/>
    </linearGradient>

    <linearGradient id="pillBorder" x1="0%" y1="0%" x2="100%" y2="100%">
      <stop offset="0%" stop-color="#ffffff" stop-opacity="0.85"/>
      <stop offset="50%" stop-color="#cccccc" stop-opacity="0.35"/>
      <stop offset="100%" stop-color="#ffffff" stop-opacity="0.75"/>
    </linearGradient>

    <clipPath id="clipP1"><rect x="50" y="39" width="246" height="156" rx="3"/></clipPath>
    <clipPath id="clipP2"><rect x="50" y="205" width="376" height="156" rx="3"/></clipPath>
    <clipPath id="clipP3"><rect x="306" y="39" width="120" height="156" rx="3"/></clipPath>
    <clipPath id="clipP4"><rect x="438" y="39" width="312" height="322" rx="3"/></clipPath>
  </defs>

  <style>
    .serif {{ font-family: Georgia, "Times New Roman", Times, serif; fill: #222222; }}
    .mono {{ font-family: "Courier New", Consolas, monospace; fill: #555555; letter-spacing: 0.14em; }}
    .pill-label {{
      font-family: -apple-system, BlinkMacSystemFont, "Segoe UI", Roboto, Helvetica, Arial, sans-serif;
      font-weight: 600;
      font-size: 28px;
      fill: #ffffff;
      letter-spacing: -0.01em;
    }}

    /* 18s silky-smooth cross-fading loop */
    .s1 {{ opacity: 0; animation: scene1 18s cubic-bezier(0.22, 1, 0.36, 1) infinite; }}
    .s2 {{ opacity: 0; animation: scene2 18s cubic-bezier(0.22, 1, 0.36, 1) infinite; }}
    .s3 {{ opacity: 0; animation: scene3 18s cubic-bezier(0.22, 1, 0.36, 1) infinite; }}
    .s4 {{ opacity: 0; animation: scene4 18s cubic-bezier(0.22, 1, 0.36, 1) infinite; }}
    .s5-wrap {{ opacity: 0; animation: scene5Wrap 18s cubic-bezier(0.22, 1, 0.36, 1) infinite; }}
    .s6 {{ opacity: 0; animation: scene6 18s cubic-bezier(0.22, 1, 0.36, 1) infinite; }}

    /* Pill internal states (Thinking -> Searching -> Planning) */
    .state-think {{ opacity: 0; animation: pillThink 18s ease-in-out infinite; }}
    .state-search {{ opacity: 0; animation: pillSearch 18s ease-in-out infinite; }}
    .state-plan {{ opacity: 0; animation: pillPlan 18s ease-in-out infinite; }}
    .aurora-drift {{ animation: auroraDrift 6s ease-in-out infinite alternate; }}

    /* Staggered collage panels */
    .p1 {{ opacity: 0; animation: pop1 18s cubic-bezier(0.22, 1, 0.36, 1) infinite; }}
    .p2 {{ opacity: 0; animation: pop2 18s cubic-bezier(0.22, 1, 0.36, 1) infinite; }}
    .p3 {{ opacity: 0; animation: pop3 18s cubic-bezier(0.22, 1, 0.36, 1) infinite; }}
    .p4 {{ opacity: 0; animation: pop4 18s cubic-bezier(0.22, 1, 0.36, 1) infinite; }}

    /* Scene 1: 0% - 17% ("jagrati") */
    @keyframes scene1 {{
      0%, 100% {{ opacity: 0; transform: scale(0.97); }}
      4%, 13%  {{ opacity: 1; transform: scale(1); }}
      18%      {{ opacity: 0; transform: scale(1.02); }}
    }}

    /* Scene 2: 15% - 33% ("a builder's mindset" + key) */
    @keyframes scene2 {{
      0%, 15%  {{ opacity: 0; transform: translateY(8px); }}
      20%, 29% {{ opacity: 1; transform: translateY(0); }}
      34%, 100% {{ opacity: 0; transform: translateY(-6px); }}
    }}

    /* Scene 3: 31% - 57% (Glassmorphic Pill: Thinking -> Searching -> Planning) */
    @keyframes scene3 {{
      0%, 31%  {{ opacity: 0; transform: scale(0.94); }}
      35%, 53% {{ opacity: 1; transform: scale(1); }}
      58%, 100% {{ opacity: 0; transform: scale(0.97); }}
    }}

    @keyframes pillThink {{
      0%, 31%, 42%, 100% {{ opacity: 0; }}
      34%, 40%           {{ opacity: 1; }}
    }}
    @keyframes pillSearch {{
      0%, 40%, 50%, 100% {{ opacity: 0; }}
      42%, 48%           {{ opacity: 1; }}
    }}
    @keyframes pillPlan {{
      0%, 48%, 58%, 100% {{ opacity: 0; }}
      50%, 55%           {{ opacity: 1; }}
    }}
    @keyframes auroraDrift {{
      0%   {{ transform: translateX(-18px) translateY(4px) scale(1); }}
      100% {{ transform: translateX(18px) translateY(-4px) scale(1.08); }}
    }}

    /* Scene 4: 56% - 65% ("4 elements") */
    @keyframes scene4 {{
      0%, 56%  {{ opacity: 0; transform: scale(0.96); }}
      59%, 62% {{ opacity: 1; transform: scale(1); }}
      66%, 100% {{ opacity: 0; transform: scale(1.02); }}
    }}

    /* Scene 5: 63% - 88% (4-photo collage) */
    @keyframes scene5Wrap {{
      0%, 63%  {{ opacity: 0; }}
      66%, 85% {{ opacity: 1; }}
      89%, 100% {{ opacity: 0; }}
    }}
    @keyframes pop1 {{
      0%, 64%  {{ opacity: 0; transform: translateY(-10px); }}
      68%, 85% {{ opacity: 1; transform: translateY(0); }}
      89%, 100% {{ opacity: 0; }}
    }}
    @keyframes pop2 {{
      0%, 66%  {{ opacity: 0; transform: translateY(12px); }}
      70%, 85% {{ opacity: 1; transform: translateY(0); }}
      89%, 100% {{ opacity: 0; }}
    }}
    @keyframes pop3 {{
      0%, 68%  {{ opacity: 0; transform: translateY(-10px); }}
      72%, 85% {{ opacity: 1; transform: translateY(0); }}
      89%, 100% {{ opacity: 0; }}
    }}
    @keyframes pop4 {{
      0%, 70%  {{ opacity: 0; transform: translateX(14px); }}
      74%, 85% {{ opacity: 1; transform: translateX(0); }}
      89%, 100% {{ opacity: 0; }}
    }}

    /* Scene 6: 86% - 100% ("what is my ikigai") */
    @keyframes scene6 {{
      0%, 86%  {{ opacity: 0; transform: scale(0.97); }}
      90%, 96% {{ opacity: 1; transform: scale(1); }}
      100%     {{ opacity: 0; }}
    }}
  </style>

  <!-- Paper grid base + vignette -->
  <rect width="800" height="400" fill="url(#paperGrid)"/>
  <rect width="800" height="400" fill="url(#vignette)"/>

  <!-- SCENE 1: jagrati + monochrome botanical accents -->
  <g class="s1" style="transform-origin: 400px 200px;">
    <g stroke="#2a2a2a" stroke-width="1.6" fill="none" opacity="0.75">
      <path d="M 30 0 Q 95 55 170 72"/>
      <path d="M 85 38 Q 115 15 135 22"/>
      <path d="M 120 58 Q 140 82 162 88"/>
      <circle cx="135" cy="22" r="7" fill="#d8d8d8" stroke="#333" stroke-width="1"/>
      <circle cx="170" cy="72" r="6" fill="#e5e5e5" stroke="#333" stroke-width="1"/>
      <circle cx="162" cy="88" r="4.5" fill="#cfcfcf" stroke="#333" stroke-width="1"/>
    </g>
    <g stroke="#2a2a2a" stroke-width="1.5" fill="none" opacity="0.7">
      <path d="M 780 400 Q 710 340 640 330"/>
      <circle cx="640" cy="330" r="6" fill="#e0e0e0" stroke="#333" stroke-width="1"/>
      <circle cx="685" cy="355" r="5" fill="#d4d4d4" stroke="#333" stroke-width="1"/>
    </g>
    <text x="400" y="212" text-anchor="middle" font-size="88" class="serif">jagrati</text>
    <text x="400" y="254" text-anchor="middle" font-size="13" class="mono">SHARMA · SOFTWARE &amp; AI/ML</text>
  </g>

  <!-- SCENE 2: a builder's mindset + vintage key -->
  <g class="s2">
    <g stroke="#7a7a7a" stroke-width="1" fill="none" opacity="0.55">
      <path d="M 0 42 L 64 20 L 82 48 L 18 70 Z"/>
      <path d="M 10 56 L 74 34 M 26 66 L 40 28 M 52 57 L 64 22"/>
      <path d="M 720 120 L 800 95 M 735 140 L 800 122 M 728 128 L 748 165"/>
      <path d="M 710 390 L 710 335 L 775 318 L 775 390"/>
    </g>
    <text x="400" y="182" text-anchor="middle" font-size="52" class="serif">a builder's mindset</text>
    <g transform="translate(275, 198)" fill="none" stroke="#2f2f2f" stroke-width="2.4" stroke-linecap="round" stroke-linejoin="round">
      <line x1="18" y1="30" x2="178" y2="30" stroke-width="5"/>
      <path d="M 28 30 L 28 48 L 38 48 L 38 38 L 46 38 L 46 48 L 56 48 L 56 30" fill="#444" stroke="#222" stroke-width="1.5"/>
      <circle cx="206" cy="30" r="24" stroke-width="3.5" fill="#dcdcdc"/>
      <circle cx="206" cy="30" r="14" stroke-width="2"/>
      <circle cx="206" cy="10" r="5" fill="#333"/>
      <circle cx="206" cy="50" r="5" fill="#333"/>
      <circle cx="228" cy="30" r="5" fill="#333"/>
    </g>
  </g>

  <!-- SCENE 3: Glassmorphic Pill (Thinking... -> Searching... -> Planning...) -->
  <g class="s3" style="transform-origin: 400px 200px;">
    <g filter="url(#pillShadow)">
      <g clip-path="url(#pillClip)">
        <!-- Dark glass base -->
        <rect x="210" y="152" width="380" height="96" fill="#18181c"/>

        <!-- State 1: Thinking... (amber + violet + white aurora) -->
        <g class="state-think">
          <g class="aurora-drift" filter="url(#auroraBlur)">
            <ellipse cx="265" cy="235" rx="95" ry="48" fill="#f59e0b" opacity="0.88"/>
            <ellipse cx="400" cy="245" rx="110" ry="42" fill="#e5e7eb" opacity="0.65"/>
            <ellipse cx="535" cy="232" rx="95" ry="50" fill="#7c3aed" opacity="0.90"/>
            <ellipse cx="450" cy="175" rx="70" ry="30" fill="#fb923c" opacity="0.55"/>
          </g>
        </g>

        <!-- State 2: Searching... (monochrome/warm silver light-sweep) -->
        <g class="state-search">
          <g class="aurora-drift" filter="url(#auroraBlur)">
            <ellipse cx="280" cy="195" rx="95" ry="55" fill="#d4d4d8" opacity="0.52"/>
            <ellipse cx="410" cy="182" rx="85" ry="46" fill="#a8a29e" opacity="0.58"/>
            <ellipse cx="525" cy="215" rx="95" ry="52" fill="#27272a" opacity="0.85"/>
          </g>
        </g>

        <!-- State 3: Planning... (electric cyan + crimson aurora) -->
        <g class="state-plan">
          <g class="aurora-drift" filter="url(#auroraBlur)">
            <ellipse cx="290" cy="200" rx="115" ry="62" fill="#0ea5e9" opacity="0.92"/>
            <ellipse cx="515" cy="200" rx="115" ry="62" fill="#ef4444" opacity="0.92"/>
            <ellipse cx="400" cy="195" rx="65" ry="42" fill="#38bdf8" opacity="0.50"/>
          </g>
        </g>

        <!-- Frosted glass sheen overlay -->
        <rect x="210" y="152" width="380" height="96" fill="url(#pillSheen)"/>
      </g>

      <!-- Crisp glass rim -->
      <rect x="210.75" y="152.75" width="378.5" height="94.5" rx="47.25" fill="none" stroke="url(#pillBorder)" stroke-width="1.5"/>
    </g>

    <!-- Pill Labels -->
    <text x="400" y="210" text-anchor="middle" class="pill-label state-think">Thinking...</text>
    <text x="400" y="210" text-anchor="middle" class="pill-label state-search">Searching...</text>
    <text x="400" y="210" text-anchor="middle" class="pill-label state-plan">Planning...</text>
  </g>

  <!-- SCENE 4: 4 elements -->
  <g class="s4" style="transform-origin: 400px 200px;">
    <text x="400" y="214" text-anchor="middle" font-size="56" class="serif">4 elements</text>
  </g>

  <!-- SCENE 5: 4-element personalized monochrome photo collage -->
  <g class="s5-wrap">
    <!-- Panel 1: Top-left (Candid metro) -->
    <g class="p1" filter="url(#panelShadow)">
      <image href="{p1['uri']}" x="50" y="39" width="246" height="156" preserveAspectRatio="xMidYMid slice" clip-path="url(#clipP1)"/>
      <rect x="50" y="39" width="246" height="156" rx="3" fill="none" stroke="#1f1f1f" stroke-width="1"/>
    </g>

    <!-- Panel 2: Bottom-left (Red saree) -->
    <g class="p2" filter="url(#panelShadow)">
      <image href="{p2['uri']}" x="50" y="205" width="376" height="156" preserveAspectRatio="xMidYMid slice" clip-path="url(#clipP2)"/>
      <rect x="50" y="205" width="376" height="156" rx="3" fill="none" stroke="#1f1f1f" stroke-width="1"/>
    </g>

    <!-- Panel 3: Middle-top (Crossed arms portrait) -->
    <g class="p3" filter="url(#panelShadow)">
      <image href="{p3['uri']}" x="306" y="39" width="120" height="156" preserveAspectRatio="xMidYMid slice" clip-path="url(#clipP3)"/>
      <rect x="306" y="39" width="120" height="156" rx="3" fill="none" stroke="#1f1f1f" stroke-width="1"/>
    </g>

    <!-- Panel 4: Right large square ("why is getting a job SO hard" meme) -->
    <g class="p4" filter="url(#panelShadow)">
      <image href="{p4['uri']}" x="438" y="39" width="312" height="322" preserveAspectRatio="xMidYMid slice" clip-path="url(#clipP4)"/>
      <rect x="438" y="39" width="312" height="322" rx="3" fill="none" stroke="#1f1f1f" stroke-width="1"/>
    </g>
  </g>

  <!-- SCENE 6: what is my ikigai -->
  <g class="s6" style="transform-origin: 400px 200px;">
    <text x="400" y="212" text-anchor="middle" font-size="54" class="serif">what is my ikigai</text>
  </g>
</svg>
'''
    out_path.write_text(svg, encoding="utf-8")


def main() -> None:
    uploads = Path(
        r"C:\Users\sjagr\.gemini\antigravity\brain\7d88ed9c-7275-495f-bc14-fa45a81bd768\.user_uploaded"
    )
    specs = [
        # Panel 1: top-left landscape (metro candid)
        {
            "path": uploads / "media_1797563956819_39a83d53.jpg",
            "w": 369,
            "h": 234,
            "fx": 0.45,
            "fy": 0.42,
            "zoom": 1.05,
            "fit_contain": False,
        },
        # Panel 2: bottom-left wide landscape (red saree)
        {
            "path": uploads / "media_1797563956814_50806eac.jpg",
            "w": 564,
            "h": 234,
            "fx": 0.48,
            "fy": 0.62,
            "zoom": 1.0,
            "fit_contain": False,
        },
        # Panel 3: middle-top tall portrait (crossed arms)
        {
            "path": uploads / "media_1797563956836_e608fe8c.jpg",
            "w": 180,
            "h": 234,
            "fx": 0.50,
            "fy": 0.58,
            "zoom": 1.12,
            "fit_contain": False,
        },
        # Panel 4: right large square ("why is getting a job SO hard")
        {
            "path": uploads / "media_1797564396665_611275e7.jpg",
            "w": 468,
            "h": 483,
            "fx": 0.50,
            "fy": 0.50,
            "zoom": 1.0,
            "fit_contain": True,
        },
    ]

    panels = []
    for s in specs:
        uri = smart_crop_and_grade(
            s["path"],
            s["w"],
            s["h"],
            s["fx"],
            s["fy"],
            s["zoom"],
            fit_contain=s["fit_contain"],
        )
        panels.append({"uri": uri})

    out = Path(__file__).resolve().parent.parent / "assets" / "header.svg"
    build_svg(panels, out)
    size_kb = out.stat().st_size / 1024
    print(f"Wrote {out} ({size_kb:.1f} KB)")


if __name__ == "__main__":
    main()
