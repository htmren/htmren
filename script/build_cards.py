import base64
import html
import json
import math
import os
import random
import textwrap
import urllib.request
from pathlib import Path

ROOT = Path(__file__).resolve().parent.parent
ASSETS = ROOT / "assets"
CONFIG_PATH = ROOT / "profile.json"

FONT_SANS = "'Segoe UI', -apple-system, BlinkMacSystemFont, sans-serif"
FONT_MONO = "'Cascadia Code', 'Fira Code', Consolas, monospace"


def esc(text: str) -> str:
    return html.escape(str(text), quote=True)


def b64_file(rel_path: str) -> str:
    return base64.b64encode((ROOT / rel_path).read_bytes()).decode("ascii")


def build_banner(cfg: dict) -> str:
    gif_b64 = b64_file(cfg["banner"]["gif"])
    return f"""<svg xmlns="http://www.w3.org/2000/svg" width="840" height="400" viewBox="0 0 840 400" fill="none">
  <defs>
    <clipPath id="outerClip"><rect x="1" y="1" width="838" height="398" rx="20" /></clipPath>
    <clipPath id="gifClip"><rect x="18" y="18" width="804" height="364" rx="14" /></clipPath>
    <linearGradient id="bgBase" x1="0" y1="0" x2="840" y2="400" gradientUnits="userSpaceOnUse">
      <stop offset="0%" stop-color="#130B24" />
      <stop offset="50%" stop-color="#211033" />
      <stop offset="100%" stop-color="#2B1438" />
    </linearGradient>
    <linearGradient id="borderGrad" x1="0" y1="0" x2="840" y2="400" gradientUnits="userSpaceOnUse">
      <stop offset="0%" stop-color="#C084FC" stop-opacity="0.85" />
      <stop offset="48%" stop-color="#F9A8D4" stop-opacity="0.85" />
      <stop offset="78%" stop-color="#FFFFFF" stop-opacity="0.8" />
      <stop offset="100%" stop-color="#EC4899" stop-opacity="0.85" />
    </linearGradient>
    <filter id="blurBig" x="-40%" y="-40%" width="180%" height="180%">
      <feGaussianBlur stdDeviation="56" />
    </filter>
  </defs>
  <g clip-path="url(#outerClip)">
    <rect x="0" y="0" width="840" height="400" fill="url(#bgBase)" />
    <circle cx="95" cy="50" r="185" fill="#A855F7" fill-opacity="0.42" filter="url(#blurBig)" />
    <circle cx="430" cy="360" r="180" fill="#EC4899" fill-opacity="0.34" filter="url(#blurBig)" />
    <circle cx="755" cy="80" r="170" fill="#FFFFFF" fill-opacity="0.22" filter="url(#blurBig)" />
    <circle cx="720" cy="340" r="160" fill="#F472B6" fill-opacity="0.32" filter="url(#blurBig)" />
  </g>
  <g clip-path="url(#gifClip)">
    <image href="data:image/gif;base64,{gif_b64}" x="18" y="18" width="804" height="364" preserveAspectRatio="xMidYMid slice" />
  </g>
  <rect x="18" y="18" width="804" height="364" rx="14" stroke="#FFFFFF" stroke-opacity="0.28" stroke-width="1" />
  <rect x="1" y="1" width="838" height="398" rx="20" stroke="url(#borderGrad)" stroke-width="1.6" />
</svg>
"""


def build_about(cfg: dict) -> str:
    about = cfg["about"]
    gif_b64 = b64_file(about["gif"])
    if "bio" in about:
        lines = textwrap.wrap(about["bio"], width=58)
        line_h = 22
        start_y = 92 + (148 - (len(lines) - 1) * line_h) / 2 + 4
        body_svg = "\n".join(
            f'    <text x="48" y="{start_y + i * line_h:.1f}" fill="#F5E8FF">{esc(line)}</text>'
            for i, line in enumerate(lines)
        )
        body_font_size = "13"
    else:
        rows = []
        for idx, item in enumerate(about.get("items", [])):
            y = 122 + idx * 30
            label = esc(item["label"])
            val = esc(item["value"])
            dot = item.get("dot", "#F472B6")
            val_color = item.get("value_color", "#F5E8FF")
            val_x = 64 + max(len(item["label"]) * 8 + 6, 72)
            rows.append(
                f'    <circle cx="50" cy="{y}" r="3.5" fill="{dot}" />\n'
                f'    <text x="64" y="{y + 4.5}" fill="#FFFFFF" font-weight="700">{label}</text>\n'
                f'    <text x="{val_x}" y="{y + 4.5}" fill="{val_color}">{val}</text>'
            )
        body_svg = "\n".join(rows)
        body_font_size = "13.5"

    return f"""<svg xmlns="http://www.w3.org/2000/svg" width="840" height="266" viewBox="0 0 840 266" fill="none">
  <defs>
    <clipPath id="aboutClip"><rect x="1" y="1" width="838" height="264" rx="18" /></clipPath>
    <clipPath id="flowerClip"><rect x="546" y="92" width="264" height="148" rx="13" /></clipPath>
    <linearGradient id="aboutBg" x1="0" y1="0" x2="840" y2="266" gradientUnits="userSpaceOnUse">
      <stop offset="0%" stop-color="#130B24" />
      <stop offset="52%" stop-color="#201032" />
      <stop offset="100%" stop-color="#2A1436" />
    </linearGradient>
    <linearGradient id="aboutBorder" x1="0" y1="0" x2="840" y2="266" gradientUnits="userSpaceOnUse">
      <stop offset="0%" stop-color="#C084FC" stop-opacity="0.8" />
      <stop offset="50%" stop-color="#F9A8D4" stop-opacity="0.8" />
      <stop offset="82%" stop-color="#FFFFFF" stop-opacity="0.72" />
      <stop offset="100%" stop-color="#F472B6" stop-opacity="0.8" />
    </linearGradient>
    <linearGradient id="glassStroke" x1="28" y1="24" x2="812" y2="240" gradientUnits="userSpaceOnUse">
      <stop offset="0%" stop-color="#FFFFFF" stop-opacity="0.28" />
      <stop offset="50%" stop-color="#F9A8D4" stop-opacity="0.28" />
      <stop offset="100%" stop-color="#C084FC" stop-opacity="0.32" />
    </linearGradient>
    <filter id="aboutBlur" x="-40%" y="-40%" width="180%" height="180%">
      <feGaussianBlur stdDeviation="54" />
    </filter>
  </defs>
  <g clip-path="url(#aboutClip)">
    <rect x="0" y="0" width="840" height="266" fill="url(#aboutBg)" />
    <circle cx="110" cy="40" r="175" fill="#A855F7" fill-opacity="0.38" filter="url(#aboutBlur)" />
    <circle cx="460" cy="230" r="165" fill="#EC4899" fill-opacity="0.30" filter="url(#aboutBlur)" />
    <circle cx="760" cy="50" r="150" fill="#FFFFFF" fill-opacity="0.18" filter="url(#aboutBlur)" />
    <circle cx="720" cy="220" r="145" fill="#F472B6" fill-opacity="0.26" filter="url(#aboutBlur)" />
  </g>
  <rect x="1" y="1" width="838" height="264" rx="18" stroke="url(#aboutBorder)" stroke-width="1.4" />
  <rect x="28" y="24" width="784" height="50" rx="12" fill="#FFFFFF" fill-opacity="0.06" stroke="url(#glassStroke)" stroke-width="1" />
  <rect x="42" y="37" width="3.5" height="24" rx="2" fill="#F9A8D4" />
  <text x="58" y="53.5" fill="#FFFFFF" font-family="{FONT_SANS}" font-size="13.5" font-style="italic">{esc(about["intro"])}</text>
  <rect x="28" y="92" width="498" height="148" rx="13" fill="#FFFFFF" fill-opacity="0.055" stroke="url(#glassStroke)" stroke-width="1" />
  <g font-family="{FONT_SANS}" font-size="{body_font_size}">
{body_svg}
  </g>
  <g clip-path="url(#flowerClip)">
    <image href="data:image/gif;base64,{gif_b64}" x="546" y="92" width="264" height="148" preserveAspectRatio="xMidYMid slice" />
  </g>
  <rect x="546" y="92" width="264" height="148" rx="13" stroke="#FFFFFF" stroke-opacity="0.35" stroke-width="1.2" />
</svg>
"""


def build_stack(cfg: dict) -> str:
    groups = cfg["stack"]

    def layout_pills(items: list[str], max_w: float) -> list[list[tuple[str, float]]]:
        lines: list[list[tuple[str, float]]] = [[]]
        cur_w = 0.0
        for item in items:
            pw = max(48.0, round(len(item) * 7.2 + 28.0, 1))
            if lines[-1] and cur_w + 8.0 + pw > max_w:
                lines.append([])
                cur_w = 0.0
            lines[-1].append((item, pw))
            cur_w = pw if cur_w == 0.0 else cur_w + 8.0 + pw
        return lines

    # Pair groups into 2-column rows (smart width split so 5-item groups fit on 1 line)
    row_pairs = [groups[i : i + 2] for i in range(0, len(groups), 2)]
    total_w = 784.0
    gap = 16.0
    blocks = []
    cur_y = 22.0

    for pair in row_pairs:
        if len(pair) == 1:
            widths = [total_w]
        else:
            c0 = sum(len(s) + 4 for s in pair[0]["items"])
            c1 = sum(len(s) + 4 for s in pair[1]["items"])
            ratio = max(0.38, min(0.62, c0 / max(c0 + c1, 1)))
            w0 = round((total_w - gap) * ratio)
            widths = [w0, total_w - gap - w0]

        wrapped = [layout_pills(g["items"], w - 32.0) for g, w in zip(pair, widths)]
        max_lines = max(len(ls) for ls in wrapped)
        card_h = 42.0 + max_lines * 32.0

        cur_x = 28.0
        for g, w, lines in zip(pair, widths, wrapped):
            accent = g["accent"]
            text_col = g["text"]
            pill_opacity = "0.12" if accent.upper() == "#FFFFFF" else "0.15"
            pills_svg = []
            for l_idx, line in enumerate(lines):
                py = cur_y + 38.0 + l_idx * 32.0
                px = cur_x + 16.0
                for item, pw in line:
                    pills_svg.append(
                        f'    <rect x="{px:.1f}" y="{py:.1f}" width="{pw:.1f}" height="25" rx="12.5" fill="{accent}" fill-opacity="{pill_opacity}" stroke="{accent}" stroke-opacity="0.48" />\n'
                        f'    <circle cx="{px + 12:.1f}" cy="{py + 12.5:.1f}" r="2.5" fill="{text_col}" />\n'
                        f'    <text x="{px + 21:.1f}" y="{py + 16.5:.1f}">{esc(item)}</text>'
                    )
                    px += pw + 8.0

            blocks.append(
                f'  <rect x="{cur_x:.1f}" y="{cur_y:.1f}" width="{w:.1f}" height="{card_h:.1f}" rx="13" fill="#FFFFFF" fill-opacity="0.055" stroke="{accent}" stroke-opacity="0.34" stroke-width="1" />\n'
                f'  <circle cx="{cur_x + 18:.1f}" cy="{cur_y + 20:.1f}" r="3.2" fill="{accent}" />\n'
                f'  <text x="{cur_x + 29:.1f}" y="{cur_y + 24:.1f}" fill="{text_col}" font-family="{FONT_MONO}" font-size="11" font-weight="700" letter-spacing="1.5">{esc(g["title"])}</text>\n'
                f'  <g font-family="{FONT_MONO}" font-size="11.5" font-weight="600" fill="#FFFFFF">\n'
                + "\n".join(pills_svg)
                + "\n  </g>"
            )
            cur_x += w + gap
        cur_y += card_h + gap

    height = int(cur_y - gap + 22)
    blocks_svg = "\n\n".join(blocks)
    return f"""<svg xmlns="http://www.w3.org/2000/svg" width="840" height="{height}" viewBox="0 0 840 {height}" fill="none">
  <defs>
    <clipPath id="cardClip"><rect x="1" y="1" width="838" height="{height - 2}" rx="18" /></clipPath>
    <linearGradient id="bgBase" x1="0" y1="0" x2="840" y2="{height}" gradientUnits="userSpaceOnUse">
      <stop offset="0%" stop-color="#130B24" />
      <stop offset="52%" stop-color="#201032" />
      <stop offset="100%" stop-color="#2A1436" />
    </linearGradient>
    <linearGradient id="borderGrad" x1="0" y1="0" x2="840" y2="{height}" gradientUnits="userSpaceOnUse">
      <stop offset="0%" stop-color="#C084FC" stop-opacity="0.8" />
      <stop offset="48%" stop-color="#F9A8D4" stop-opacity="0.8" />
      <stop offset="80%" stop-color="#FFFFFF" stop-opacity="0.72" />
      <stop offset="100%" stop-color="#F472B6" stop-opacity="0.8" />
    </linearGradient>
    <filter id="blurBig" x="-40%" y="-40%" width="180%" height="180%">
      <feGaussianBlur stdDeviation="54" />
    </filter>
  </defs>
  <g clip-path="url(#cardClip)">
    <rect x="0" y="0" width="840" height="{height}" fill="url(#bgBase)" />
    <circle cx="115" cy="40" r="165" fill="#A855F7" fill-opacity="0.38" filter="url(#blurBig)" />
    <circle cx="445" cy="{height // 2}" r="160" fill="#EC4899" fill-opacity="0.30" filter="url(#blurBig)" />
    <circle cx="755" cy="{height - 40}" r="155" fill="#FFFFFF" fill-opacity="0.18" filter="url(#blurBig)" />
  </g>
  <rect x="1" y="1" width="838" height="{height - 2}" rx="18" stroke="url(#borderGrad)" stroke-width="1.4" />
{blocks_svg}
</svg>
"""


def fetch_github_repos(username: str, token: str) -> list[dict] | None:
    if not token:
        return None
    req = urllib.request.Request(
        f"https://api.github.com/users/{username}/repos?per_page=100&sort=updated",
        headers={
            "Authorization": f"Bearer {token}",
            "Accept": "application/vnd.github+json",
            "User-Agent": "htmren-profile-builder",
        },
    )
    try:
        with urllib.request.urlopen(req, timeout=15) as resp:
            repos = json.loads(resp.read().decode("utf-8"))
        own = [r for r in repos if not r.get("fork")]
        non_profile = [r for r in own if r["name"].lower() != username.lower()]
        chosen = (non_profile if non_profile else own)[:4]
        dots = ["#F472B6", "#C084FC", "#FFFFFF", "#F9A8D4"]
        result = []
        for idx, r in enumerate(chosen):
            raw_desc = (r.get("description") or "No description yet.").strip()
            words = raw_desc.split()
            line1, line2 = [], []
            for w in words:
                if len(" ".join(line1 + [w])) <= 36 and not line2:
                    line1.append(w)
                elif len(" ".join(line2 + [w])) <= 36:
                    line2.append(w)
            tags = list(r.get("topics") or [])[:3]
            if not tags and r.get("language"):
                tags = [r["language"].lower()]
            result.append({
                "name": r["name"],
                "desc": [" ".join(line1), " ".join(line2)] if line2 else [" ".join(line1)],
                "tags": tags or ["github"],
                "percent": 100,
                "stars": str(r.get("stargazers_count", 0)),
                "updated": f"updated {(r.get('pushed_at') or '')[:10]}",
                "dot": dots[idx % len(dots)],
            })
        return result or None
    except Exception as exc:
        print(f"Warning: could not fetch repos ({exc}), using profile.json.")
        return None


def build_projects(cfg: dict) -> str:
    username = cfg.get("contrib_city", {}).get("username", "htmren")
    token = os.environ.get("GITHUB_TOKEN", "").strip()
    projects = fetch_github_repos(username, token) or cfg["projects"]
    single = len(projects) == 1
    rows_count = max(1, math.ceil(len(projects) / 2))
    height = 74 + rows_count * 178 + 16
    circumference = 2 * math.pi * 24  # r = 24 -> ~150.80

    cards = []
    for idx, p in enumerate(projects):
        col = idx % 2
        row = idx // 2
        card_w = 784 if single else 382
        x = 28 if single else (28 + col * 402)
        y = 74 + row * 178
        name = esc(p["name"])
        dot = p.get("dot", "#F472B6")
        pct = max(10, min(100, int(p.get("percent", 85))))
        seg1 = round(circumference * (pct / 100.0), 1)
        rem = max(0.0, circumference - seg1)
        seg2 = round(rem * 0.65, 1)
        seg3 = round(rem * 0.35, 1)
        off2 = round(-seg1, 1)
        off3 = round(-(seg1 + seg2), 1)

        desc_lines = []
        for l_idx, line in enumerate(p.get("desc", [])[:2]):
            desc_lines.append(
                f'    <text x="{x + 18}" y="{y + 78 + l_idx * 17}" fill="#E9D5FF" font-family="{FONT_SANS}" font-size="12">{esc(line)}</text>'
            )

        tags_svg = []
        tx = x + 18
        for tag in p.get("tags", [])[:3]:
            tw = max(44, len(tag) * 7 + 22)
            tags_svg.append(
                f'    <rect x="{tx}" y="{y + 109}" width="{tw}" height="21" rx="10.5" fill="#F472B6" fill-opacity="0.13" stroke="#F9A8D4" stroke-opacity="0.45" />\n'
                f'    <text x="{tx + tw / 2}" y="{y + 123}" text-anchor="middle" fill="#FBCFE8" font-family="{FONT_MONO}" font-size="10.2">{esc(tag)}</text>'
            )
            tx += tw + 8

        cursor_x = x + 18 + len(p["name"]) * 9.8 + 6
        cx, cy = x + card_w - 48, y + 92

        cards.append(f"""  <!-- Project: {name} -->
  <g>
    <rect x="{x}" y="{y}" width="{card_w}" height="162" rx="13" fill="#0E081C" fill-opacity="0.46" stroke="url(#projCardStroke)" stroke-width="1.1" />
    <circle cx="{x + 18}" cy="{y + 16}" r="2.2" fill="#F9A8D4" />
    <text x="{x + 28}" y="{y + 20}" fill="#E9D5FF" font-family="{FONT_MONO}" font-size="11.5">{name}</text>
    <circle cx="{x + card_w - 20}" cy="{y + 16}" r="4" fill="{dot}" class="dot-pulse" />
    <line x1="{x + 1}" y1="{y + 31}" x2="{x + card_w - 1}" y2="{y + 31}" stroke="#F9A8D4" stroke-opacity="0.22" stroke-width="1" />

    <text x="{x + 18}" y="{y + 56}" fill="#FFFFFF" font-family="{FONT_MONO}" font-size="16" font-weight="700">{name}</text>
    <rect x="{cursor_x:.1f}" y="{y + 55}" width="10" height="2.4" rx="1" fill="#F472B6" class="cursor" />

{chr(10).join(desc_lines)}

    <!-- Language Ring -->
    <circle cx="{cx}" cy="{cy}" r="24" stroke="#FFFFFF" stroke-opacity="0.12" stroke-width="5.5" />
    <circle cx="{cx}" cy="{cy}" r="24" stroke="#C084FC" stroke-width="5.5" stroke-dasharray="{seg1} {circumference:.1f}" transform="rotate(-90 {cx} {cy})" stroke-linecap="butt" />
    <circle cx="{cx}" cy="{cy}" r="24" stroke="#F472B6" stroke-width="5.5" stroke-dasharray="{seg2} {circumference:.1f}" stroke-dashoffset="{off2}" transform="rotate(-90 {cx} {cy})" />
    <circle cx="{cx}" cy="{cy}" r="24" stroke="#FFFFFF" stroke-width="5.5" stroke-dasharray="{seg3} {circumference:.1f}" stroke-dashoffset="{off3}" transform="rotate(-90 {cx} {cy})" />
    <text x="{cx}" y="{cy + 4}" text-anchor="middle" fill="#FFFFFF" font-family="{FONT_MONO}" font-size="11" font-weight="700">{pct}%</text>

{chr(10).join(tags_svg)}

    <text x="{x + 18}" y="{y + 149}" fill="#F472B6" font-family="{FONT_SANS}" font-size="11">★</text>
    <text x="{x + 32}" y="{y + 149}" fill="#FFFFFF" font-family="{FONT_MONO}" font-size="11" font-weight="700">{esc(p.get("stars", "0"))}</text>
    <text x="{x + 68}" y="{y + 149}" fill="#C4B5FD" font-family="{FONT_MONO}" font-size="10.8">{esc(p.get("updated", ""))}</text>
  </g>""")

    cards_svg = "\n\n".join(cards)
    proj_label = "1 public project" if len(projects) == 1 else f"{len(projects)} projects"
    return f"""<svg xmlns="http://www.w3.org/2000/svg" width="840" height="{height}" viewBox="0 0 840 {height}" fill="none">
  <style>
    @keyframes blink {{
      0%, 49% {{ opacity: 1; }}
      50%, 100% {{ opacity: 0; }}
    }}
    @keyframes pulse {{
      0%, 100% {{ opacity: 0.95; }}
      50% {{ opacity: 0.35; }}
    }}
    .cursor {{ animation: blink 1.05s steps(1, end) infinite; }}
    .dot-pulse {{ animation: pulse 2.4s ease-in-out infinite; }}
  </style>
  <defs>
    <clipPath id="projClip"><rect x="1" y="1" width="838" height="{height - 2}" rx="18" /></clipPath>
    <linearGradient id="projBg" x1="0" y1="0" x2="840" y2="{height}" gradientUnits="userSpaceOnUse">
      <stop offset="0%" stop-color="#130B24" />
      <stop offset="52%" stop-color="#201032" />
      <stop offset="100%" stop-color="#2A1436" />
    </linearGradient>
    <linearGradient id="projBorder" x1="0" y1="0" x2="840" y2="{height}" gradientUnits="userSpaceOnUse">
      <stop offset="0%" stop-color="#C084FC" stop-opacity="0.82" />
      <stop offset="50%" stop-color="#F9A8D4" stop-opacity="0.82" />
      <stop offset="82%" stop-color="#FFFFFF" stop-opacity="0.74" />
      <stop offset="100%" stop-color="#F472B6" stop-opacity="0.82" />
    </linearGradient>
    <linearGradient id="projCardStroke" x1="0" y1="0" x2="382" y2="162" gradientUnits="userSpaceOnUse">
      <stop offset="0%" stop-color="#C084FC" stop-opacity="0.5" />
      <stop offset="55%" stop-color="#F9A8D4" stop-opacity="0.4" />
      <stop offset="100%" stop-color="#FFFFFF" stop-opacity="0.35" />
    </linearGradient>
    <filter id="projBlur" x="-40%" y="-40%" width="180%" height="180%">
      <feGaussianBlur stdDeviation="58" />
    </filter>
  </defs>

  <g clip-path="url(#projClip)">
    <rect x="0" y="0" width="840" height="{height}" fill="url(#projBg)" />
    <circle cx="130" cy="60" r="195" fill="#A855F7" fill-opacity="0.40" filter="url(#projBlur)" />
    <circle cx="440" cy="{height // 2}" r="185" fill="#EC4899" fill-opacity="0.30" filter="url(#projBlur)" />
    <circle cx="755" cy="90" r="165" fill="#FFFFFF" fill-opacity="0.18" filter="url(#projBlur)" />
    <circle cx="720" cy="{height - 50}" r="170" fill="#F472B6" fill-opacity="0.28" filter="url(#projBlur)" />
  </g>

  <rect x="1" y="1" width="838" height="{height - 2}" rx="18" stroke="url(#projBorder)" stroke-width="1.4" />

  <!-- Terminal Header Bar -->
  <text x="28" y="40" fill="#FBCFE8" font-family="{FONT_MONO}" font-size="12.5" font-weight="700" letter-spacing="2">PROJECTS.LIST</text>
  <text x="172" y="40" fill="#C4B5FD" font-family="{FONT_MONO}" font-size="12">./projects.sh --all</text>
  <text x="812" y="40" text-anchor="end" fill="#E9D5FF" font-family="{FONT_MONO}" font-size="12">{proj_label}</text>
  <line x1="28" y1="54" x2="812" y2="54" stroke="#F9A8D4" stroke-opacity="0.32" stroke-width="1" />

{cards_svg}
</svg>
"""


def build_goals(cfg: dict) -> str:
    g = cfg["goals"]

    def render_col(items: list[dict], dot_x: int, text_x: int) -> tuple[str, float]:
        parts = []
        y = 94.0
        for it in items:
            lines = textwrap.wrap(it["text"], width=42)
            parts.append(f'    <circle cx="{dot_x}" cy="{y - 4:.1f}" r="3" fill="{it["dot"]}" />')
            for l_idx, line in enumerate(lines):
                parts.append(f'    <text x="{text_x}" y="{y + l_idx * 19:.1f}">{esc(line)}</text>')
            y += len(lines) * 19 + 14
        return "\n".join(parts), y

    left_rows, left_end = render_col(g["left_items"], 52, 66)
    right_rows, right_end = render_col(g["right_items"], 456, 470)
    panel_h = max(146, int(max(left_end, right_end) - 24 + 8))
    height = panel_h + 48

    return f"""<svg xmlns="http://www.w3.org/2000/svg" width="840" height="{height}" viewBox="0 0 840 {height}" fill="none">
  <defs>
    <clipPath id="goalsClip"><rect x="1" y="1" width="838" height="{height - 2}" rx="18" /></clipPath>
    <linearGradient id="goalsBg" x1="0" y1="0" x2="840" y2="{height}" gradientUnits="userSpaceOnUse">
      <stop offset="0%" stop-color="#130B24" />
      <stop offset="52%" stop-color="#201032" />
      <stop offset="100%" stop-color="#2A1436" />
    </linearGradient>
    <linearGradient id="goalsBorder" x1="0" y1="0" x2="840" y2="{height}" gradientUnits="userSpaceOnUse">
      <stop offset="0%" stop-color="#C084FC" stop-opacity="0.8" />
      <stop offset="50%" stop-color="#F9A8D4" stop-opacity="0.8" />
      <stop offset="82%" stop-color="#FFFFFF" stop-opacity="0.72" />
      <stop offset="100%" stop-color="#F472B6" stop-opacity="0.8" />
    </linearGradient>
    <linearGradient id="leftStroke" x1="28" y1="24" x2="408" y2="{24 + panel_h}" gradientUnits="userSpaceOnUse">
      <stop offset="0%" stop-color="#C084FC" stop-opacity="0.45" />
      <stop offset="100%" stop-color="#F472B6" stop-opacity="0.28" />
    </linearGradient>
    <linearGradient id="rightStroke" x1="432" y1="24" x2="812" y2="{24 + panel_h}" gradientUnits="userSpaceOnUse">
      <stop offset="0%" stop-color="#F9A8D4" stop-opacity="0.32" />
      <stop offset="100%" stop-color="#FFFFFF" stop-opacity="0.42" />
    </linearGradient>
    <filter id="goalsBlur" x="-40%" y="-40%" width="180%" height="180%">
      <feGaussianBlur stdDeviation="52" />
    </filter>
  </defs>
  <g clip-path="url(#goalsClip)">
    <rect x="0" y="0" width="840" height="{height}" fill="url(#goalsBg)" />
    <circle cx="130" cy="35" r="155" fill="#A855F7" fill-opacity="0.38" filter="url(#goalsBlur)" />
    <circle cx="430" cy="{height - 35}" r="150" fill="#EC4899" fill-opacity="0.30" filter="url(#goalsBlur)" />
    <circle cx="740" cy="45" r="145" fill="#FFFFFF" fill-opacity="0.18" filter="url(#goalsBlur)" />
  </g>
  <rect x="1" y="1" width="838" height="{height - 2}" rx="18" stroke="url(#goalsBorder)" stroke-width="1.4" />
  <rect x="28" y="24" width="380" height="{panel_h}" rx="14" fill="#FFFFFF" fill-opacity="0.055" stroke="url(#leftStroke)" stroke-width="1" />
  <text x="50" y="54" fill="#FBCFE8" font-family="{FONT_MONO}" font-size="12" font-weight="700" letter-spacing="1.5">{esc(g["left_title"])}</text>
  <line x1="50" y1="68" x2="386" y2="68" stroke="#F472B6" stroke-opacity="0.25" stroke-width="1" />
  <g font-family="{FONT_SANS}" font-size="13" fill="#F5E8FF">
{left_rows}
  </g>
  <rect x="432" y="24" width="380" height="{panel_h}" rx="14" fill="#FFFFFF" fill-opacity="0.055" stroke="url(#rightStroke)" stroke-width="1" />
  <text x="454" y="54" fill="#FFFFFF" font-family="{FONT_MONO}" font-size="12" font-weight="700" letter-spacing="1.5">{esc(g["right_title"])}</text>
  <line x1="454" y1="68" x2="790" y2="68" stroke="#FFFFFF" stroke-opacity="0.25" stroke-width="1" />
  <g font-family="{FONT_SANS}" font-size="13" fill="#F5E8FF">
{right_rows}
  </g>
</svg>
"""


def fetch_github_contributions(username: str, token: str) -> list[list[int]] | None:
    if token:
        query = """
        query($login: String!) {
          user(login: $login) {
            contributionsCollection {
              contributionCalendar {
                weeks {
                  contributionDays {
                    contributionCount
                  }
                }
              }
            }
          }
        }
        """
        payload = json.dumps({"query": query, "variables": {"login": username}}).encode("utf-8")
        req = urllib.request.Request(
            "https://api.github.com/graphql",
            data=payload,
            headers={
                "Authorization": f"Bearer {token}",
                "Content-Type": "application/json",
                "User-Agent": "htmren-profile-builder",
            },
        )
        try:
            with urllib.request.urlopen(req, timeout=15) as resp:
                data = json.loads(resp.read().decode("utf-8"))
            weeks = data["data"]["user"]["contributionsCollection"]["contributionCalendar"]["weeks"]
            return [[int(d["contributionCount"]) for d in w["contributionDays"]] for w in weeks]
        except Exception as exc:
            print(f"Warning: GraphQL fetch failed ({exc}), checking cache.")

    cache_path = ASSETS / "contrib-cache.json"
    if cache_path.exists():
        try:
            cached = json.loads(cache_path.read_text(encoding="utf-8"))
            if cached.get("username") == username and cached.get("weeks"):
                return cached["weeks"]
        except Exception:
            pass
    return None


def format_total(n: int) -> str:
    if n >= 1000:
        return f"{n / 1000:.1f}K"
    return str(n)


def build_contrib_city(cfg: dict) -> str:
    cc = cfg.get("contrib_city", {})
    username = cc.get("username", "htmren")

    token = os.environ.get("GITHUB_TOKEN", "").strip()
    all_weeks = fetch_github_contributions(username, token)
    if all_weeks:
        grid = all_weeks[-53:]
    else:
        grid = [[0] * 7 for _ in range(53)]

    total_contribs = sum(c for w in grid for c in w)
    active_days = sum(1 for w in grid for c in w if c > 0)
    busiest = max((c for w in grid for c in w), default=0)
    max_val = max(busiest, 1)

    # 5 levels: purple -> magenta -> pink -> pearl white
    palette = [
        ("#2A1742", "#1D1030", "#140A22"),  # level 0 (flat tile)
        ("#A855F7", "#7E22CE", "#581C87"),  # level 1
        ("#E879F9", "#A21CAF", "#701A75"),  # level 2
        ("#F9A8D4", "#EC4899", "#9D174D"),  # level 3
        ("#FFFFFF", "#FBCFE8", "#DB2777"),  # level 4 (peak)
    ]

    num_w = len(grid)
    # Horizontal rows (dy_w = 0) with gentle oblique 3D tilt (dx_d = -3.6, dy_d = 14.5)
    ox, oy = 68.0, 174.0
    dx_w = 720.0 / max(num_w, 1)
    dx_d, dy_d = -3.6, 14.5
    bw = dx_w - 2.8  # block width
    sx, sy = 3.2, -4.4  # slight 3D right-up oblique depth

    # Draw back-to-front (d = 0..6), right-to-left (w = num_w-1..0) for accurate 3D overlap
    blocks = []
    for d_idx in range(7):
        for w_idx in range(num_w - 1, -1, -1):
            week = grid[w_idx]
            count = week[d_idx] if d_idx < len(week) else 0
            bx = ox + w_idx * dx_w + d_idx * dx_d
            by = oy + d_idx * dy_d

            if count <= 0:
                lvl = 0
                h = 3.5
            else:
                ratio = count / max_val
                if ratio <= 0.25:
                    lvl = 1
                elif ratio <= 0.55:
                    lvl = 2
                elif ratio <= 0.85:
                    lvl = 3
                else:
                    lvl = 4
                h = 12.0 + (ratio ** 0.8) * 38.0

            c_top, c_front, c_right = palette[lvl]
            front_pts = f"{bx:.1f},{by - h:.1f} {bx + bw:.1f},{by - h:.1f} {bx + bw:.1f},{by:.1f} {bx:.1f},{by:.1f}"
            right_pts = f"{bx + bw:.1f},{by - h:.1f} {bx + bw + sx:.1f},{by - h + sy:.1f} {bx + bw + sx:.1f},{by + sy:.1f} {bx + bw:.1f},{by:.1f}"
            top_pts = f"{bx:.1f},{by - h:.1f} {bx + sx:.1f},{by - h + sy:.1f} {bx + bw + sx:.1f},{by - h + sy:.1f} {bx + bw:.1f},{by - h:.1f}"

            if lvl == 0:
                blocks.append(
                    f'    <g>'
                    f'<polygon points="{front_pts}" fill="{c_front}" />'
                    f'<polygon points="{right_pts}" fill="{c_right}" />'
                    f'<polygon points="{top_pts}" fill="{c_top}" />'
                    f'</g>'
                )
            else:
                delay = round((w_idx * 0.04) + (d_idx * 0.08), 2)
                blocks.append(
                    f'    <g class="b" style="transform-origin:{bx + bw / 2:.1f}px {by:.1f}px;animation-delay:{delay}s">'
                    f'<polygon points="{front_pts}" fill="{c_front}" />'
                    f'<polygon points="{right_pts}" fill="{c_right}" />'
                    f'<polygon points="{top_pts}" fill="{c_top}" />'
                    f'</g>'
                )

    city_svg = "\n".join(blocks)
    total_str = format_total(total_contribs)
    subtitle_x = 36 + len(total_str) * 23 + 12

    return f"""<svg xmlns="http://www.w3.org/2000/svg" width="840" height="296" viewBox="0 0 840 296" fill="none">
  <style>
    @keyframes bounceRise {{
      0%   {{ transform: scaleY(0.14); opacity: 0.45; }}
      22%  {{ transform: scaleY(1.06); opacity: 1; }}
      32%  {{ transform: scaleY(0.96); opacity: 1; }}
      45%  {{ transform: scaleY(1.00); opacity: 1; }}
      72%  {{ transform: scaleY(1.00); opacity: 1; }}
      100% {{ transform: scaleY(0.14); opacity: 0.45; }}
    }}
    .b {{
      animation: bounceRise 5.2s ease-in-out infinite;
    }}
  </style>
  <defs>
    <clipPath id="cityClip"><rect x="1" y="1" width="838" height="294" rx="18" /></clipPath>
    <linearGradient id="cityBg" x1="0" y1="0" x2="840" y2="296" gradientUnits="userSpaceOnUse">
      <stop offset="0%" stop-color="#130B24" />
      <stop offset="52%" stop-color="#201032" />
      <stop offset="100%" stop-color="#2A1436" />
    </linearGradient>
    <linearGradient id="cityBorder" x1="0" y1="0" x2="840" y2="296" gradientUnits="userSpaceOnUse">
      <stop offset="0%" stop-color="#C084FC" stop-opacity="0.82" />
      <stop offset="50%" stop-color="#F9A8D4" stop-opacity="0.82" />
      <stop offset="82%" stop-color="#FFFFFF" stop-opacity="0.74" />
      <stop offset="100%" stop-color="#F472B6" stop-opacity="0.82" />
    </linearGradient>
    <filter id="cityBlur" x="-40%" y="-40%" width="180%" height="180%">
      <feGaussianBlur stdDeviation="56" />
    </filter>
  </defs>

  <g clip-path="url(#cityClip)">
    <rect x="0" y="0" width="840" height="296" fill="url(#cityBg)" />
    <circle cx="120" cy="45" r="185" fill="#A855F7" fill-opacity="0.40" filter="url(#cityBlur)" />
    <circle cx="460" cy="245" r="180" fill="#EC4899" fill-opacity="0.30" filter="url(#cityBlur)" />
    <circle cx="760" cy="55" r="155" fill="#FFFFFF" fill-opacity="0.18" filter="url(#cityBlur)" />
    <circle cx="710" cy="260" r="155" fill="#F472B6" fill-opacity="0.26" filter="url(#cityBlur)" />
  </g>

  <rect x="1" y="1" width="838" height="294" rx="18" stroke="url(#cityBorder)" stroke-width="1.4" />

  <!-- Top-Left: Main Stats -->
  <text x="34" y="40" fill="#FBCFE8" font-family="{FONT_MONO}" font-size="11.5" font-weight="700" letter-spacing="2">CONTRIBUTION CITY</text>
  <text x="34" y="78" fill="#FFFFFF" font-family="{FONT_SANS}" font-size="34" font-weight="800">{esc(total_str)}</text>
  <text x="{subtitle_x}" y="75" fill="#F5E8FF" font-family="{FONT_SANS}" font-size="13.5">contributions in the last year</text>
  <text x="34" y="100" fill="#E9D5FF" font-family="{FONT_MONO}" font-size="11.5">{active_days} active days  ·  Busiest day: {busiest}</text>

  <!-- Top-Right: Compact Handle & Legend -->
  <text x="806" y="40" text-anchor="end" fill="#F9A8D4" font-family="{FONT_MONO}" font-size="12" font-weight="700">@{esc(username)}</text>
  <g transform="translate(662, 66)">
    <text x="0" y="10" fill="#C4B5FD" font-family="{FONT_MONO}" font-size="10">Less</text>
    <rect x="34" y="1" width="10" height="10" rx="2.5" fill="#2A1742" />
    <rect x="48" y="1" width="10" height="10" rx="2.5" fill="#A855F7" />
    <rect x="62" y="1" width="10" height="10" rx="2.5" fill="#E879F9" />
    <rect x="76" y="1" width="10" height="10" rx="2.5" fill="#F9A8D4" />
    <rect x="90" y="1" width="10" height="10" rx="2.5" fill="#FFFFFF" />
    <text x="108" y="10" fill="#C4B5FD" font-family="{FONT_MONO}" font-size="10">More</text>
  </g>

  <line x1="34" y1="116" x2="806" y2="116" stroke="#F9A8D4" stroke-opacity="0.24" stroke-width="1" />

  <!-- Horizontal Slightly-Angled 3D Grid -->
  <g>
{city_svg}
  </g>
</svg>
"""


def main() -> None:
    cfg = json.loads(CONFIG_PATH.read_text(encoding="utf-8"))
    outputs = {
        "banner-card.svg": build_banner(cfg),
        "about-card.svg": build_about(cfg),
        "stack-card.svg": build_stack(cfg),
        "projects-card.svg": build_projects(cfg),
        "goals-card.svg": build_goals(cfg),
        "contrib-city.svg": build_contrib_city(cfg),
    }
    for name, content in outputs.items():
        (ASSETS / name).write_text(content, encoding="utf-8")
        print(f"Built assets/{name}")


if __name__ == "__main__":
    main()
