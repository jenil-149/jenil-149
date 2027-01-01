#!/usr/bin/env python3
"""Generate animated pixel-art profile SVGs for jenil-149."""

from __future__ import annotations

import base64
import datetime as dt
import html
import json
import math
import os
import sys
import urllib.request
from pathlib import Path
from typing import Any

ROOT = Path(__file__).resolve().parent.parent
ASSETS_DIR = ROOT / "assets"
USERNAME = "jenil-149"

# Palette blending deep midnight slate with portfolio accent tokens
BG_DARK = "#11161d"
BG_CARD = "#11161d"
BORDER = "#232d3b"
TEXT_LIGHT = "#F8F5EA"
TEXT_MUTED = "#94A0B0"
ACCENT_GREEN = "#8FD168"
ACCENT_PURPLE = "#B07EF0"
ACCENT_YELLOW = "#E8C547"
ACCENT_ORANGE = "#F28C28"
OBSIDIAN = "#111111"

SHARED_STYLE = """
@keyframes tw{0%,100%{opacity:.2}50%{opacity:1}}
@keyframes drift{from{transform:translateX(-48px)}to{transform:translateX(48px)}}
@keyframes bob{0%,100%{transform:translateY(0)}50%{transform:translateY(-4px)}}
@keyframes spin{to{transform:rotate(360deg)}}
@keyframes blink{0%,48%{opacity:1}52%,100%{opacity:.15}}
@keyframes sway{0%,100%{transform:rotate(-2.2deg)}50%{transform:rotate(2.2deg)}}
@keyframes steam{0%{transform:translateY(0);opacity:0}30%{opacity:.75}100%{transform:translateY(-20px);opacity:0}}
@keyframes pulse{0%,100%{opacity:.55}50%{opacity:1}}
@keyframes floaty{0%,100%{transform:translateY(2px)}50%{transform:translateY(-5px)}}
@keyframes shd{0%,100%{opacity:.5;transform:scaleX(1)}50%{opacity:.2;transform:scaleX(.72)}}
@keyframes dash{to{stroke-dashoffset:-20}}
@keyframes flick{0%,100%{opacity:.055}50%{opacity:.11}}
@keyframes scroll{to{transform:translateY(-78px)}}
@keyframes cat-patrol{0%,56%,100%{transform:translateX(0)}66%{transform:translateX(14px)}78%,88%{transform:translateX(30px)}95%{transform:translateX(12px)}}
@keyframes cat-legs{0%,56%,88%,100%{transform:translateY(0)}63%,75%,93%{transform:translateY(-2px)}69%,81%{transform:translateY(1px)}}
@keyframes cat-look{0%,38%,100%{transform:rotate(0)}44%,50%{transform:rotate(-3deg)}55%,60%{transform:rotate(2deg)}}
@keyframes cat-tail{0%,100%{transform:rotate(-4deg)}50%{transform:rotate(6deg)}}
@keyframes car-drive{0%{transform:translate(0,0);opacity:0}8%{opacity:1}90%{opacity:1}100%{transform:translate(472px,144px);opacity:0}}
@keyframes boat-bob{0%,100%{transform:translateY(0)}50%{transform:translateY(-3px)}}
@keyframes blimp-drift{0%,100%{transform:translateX(0)}50%{transform:translateX(16px)}}
@keyframes bird-fly{0%,100%{transform:translate(0,0)}50%{transform:translate(18px,-5px)}}
@keyframes beam{0%,100%{opacity:.14}50%{opacity:.28}}
@keyframes wave{0%,100%{transform:translateX(0)}50%{transform:translateX(8px)}}
@keyframes room-float{0%,100%{transform:translateY(0)}50%{transform:translateY(-1.5px)}}
.tw{animation:tw 3.2s ease-in-out infinite}
.cl{animation:drift 18s ease-in-out infinite alternate}
.sp{animation:spin 3600s linear infinite}
.sph{animation-duration:43200s}
.bk{animation:blink 1.4s steps(1) infinite}
.sw{animation:sway 4.2s ease-in-out infinite}
.st{animation:steam 2.5s ease-in infinite}
.pl{animation:pulse 2.6s ease-in-out infinite}
.fy{animation:floaty 3.2s ease-in-out infinite}
.shd{animation:shd 3.2s ease-in-out infinite;transform-box:fill-box;transform-origin:center}
.dh{animation:dash 1.4s linear infinite}
.fl{animation:flick 3.4s ease-in-out infinite}
.sc{animation:scroll 14s linear infinite}
.pc-fan{animation:spin 2.4s linear infinite;transform-box:fill-box;transform-origin:50% 50%}
.room-scene{animation:room-float 16s ease-in-out infinite;transform-box:fill-box;transform-origin:center}
.cat-walk{animation:cat-patrol 17s ease-in-out infinite}
.cat-leg-a{animation:cat-legs 17s ease-in-out infinite}
.cat-leg-b{animation:cat-legs 17s ease-in-out infinite reverse}
.cat-head{animation:cat-look 17s ease-in-out infinite;transform-box:fill-box;transform-origin:left bottom}
.cat-tail{animation:cat-tail 3.4s ease-in-out infinite;transform-box:fill-box;transform-origin:100% 100%}
.car{animation:car-drive 13s linear infinite}
.boat{animation:boat-bob 4s ease-in-out infinite}
.blimp{animation:blimp-drift 10s ease-in-out infinite}
.bird{animation:bird-fly 6s ease-in-out infinite alternate}
.bm{animation:beam 4s ease-in-out infinite}
.wv{animation:wave 5s ease-in-out infinite alternate}
.bb{animation:bob 5s ease-in-out infinite}
@media (prefers-reduced-motion:reduce){*{animation:none!important}}
"""

FONT_MONO = "'Courier New', Courier, monospace"

PROJECTS = [
    {
        "file": "card_0.svg",
        "title": "Trackwise",
        "desc": [
            "Adaptive coding intelligence and",
            "interview-readiness platform with",
            "daily focused workouts & hints.",
        ],
        "badge_text": "● LIVE",
        "badge_color": ACCENT_GREEN,
        "lang": "Python · Next.js",
        "lang_color": ACCENT_PURPLE,
        "icon": "trackwise",
        "bg_tint": "#1f192d",
        "fg_a": ACCENT_PURPLE,
        "fg_b": ACCENT_GREEN,
    },
    {
        "file": "card_1.svg",
        "title": "Pattern++",
        "desc": [
            "LeetCode study tracker creating",
            "Daily 3 review workouts using",
            "spaced repetition & auto-sync.",
        ],
        "badge_text": "● LIVE",
        "badge_color": ACCENT_YELLOW,
        "lang": "TypeScript",
        "lang_color": "#3178c6",
        "icon": "pattern",
        "bg_tint": "#2a1d13",
        "fg_a": ACCENT_ORANGE,
        "fg_b": ACCENT_YELLOW,
    },
    {
        "file": "card_2.svg",
        "title": "Stream_DB",
        "desc": [
            "Normalized PostgreSQL schema for",
            "a music streaming platform with",
            "21 tables, 1 view & seed data.",
        ],
        "badge_text": "21 TABLES",
        "badge_color": ACCENT_GREEN,
        "lang": "PL/pgSQL",
        "lang_color": "#336791",
        "icon": "streamdb",
        "bg_tint": "#16241b",
        "fg_a": ACCENT_GREEN,
        "fg_b": "#5aa6e8",
    },
    {
        "file": "card_3.svg",
        "title": "next_beat",
        "desc": [
            "Music streaming web app for",
            "uploading tracks, playlists &",
            "a custom browser audio player.",
        ],
        "badge_text": "FULL-STACK",
        "badge_color": ACCENT_YELLOW,
        "lang": "TypeScript",
        "lang_color": "#3178c6",
        "icon": "nextbeat",
        "bg_tint": "#262112",
        "fg_a": ACCENT_YELLOW,
        "fg_b": ACCENT_PURPLE,
    },
    {
        "file": "card_4.svg",
        "title": "Leetcommit",
        "desc": [
            "Chrome & Edge extension that",
            "pushes accepted LeetCode code",
            "straight to GitHub in one click.",
        ],
        "badge_text": "EXTENSION",
        "badge_color": ACCENT_ORANGE,
        "lang": "JavaScript",
        "lang_color": "#f1e05a",
        "icon": "leetcommit",
        "bg_tint": "#261a14",
        "fg_a": ACCENT_ORANGE,
        "fg_b": TEXT_LIGHT,
    },
    {
        "file": "card_5.svg",
        "title": "Chef_AI",
        "desc": [
            "React recipe generator turning",
            "ingredient lists into formatted",
            "recipes with Gemini 2.5 Flash.",
        ],
        "badge_text": "AI · REACT",
        "badge_color": ACCENT_GREEN,
        "lang": "React · CSS",
        "lang_color": "#61dafb",
        "icon": "chefai",
        "bg_tint": "#18241d",
        "fg_a": ACCENT_GREEN,
        "fg_b": ACCENT_YELLOW,
    },
]



def esc(text: str) -> str:
    return html.escape(str(text), quote=True)


def svg_wrap(w: int, h: int, body: str) -> str:
    return (
        f'<svg xmlns="http://www.w3.org/2000/svg" width="{w}" height="{h}" '
        f'viewBox="0 0 {w} {h}" shape-rendering="crispEdges">'
        f"<style>{SHARED_STYLE}</style>{body}</svg>"
    )


def fetch_json(url: str, token: str | None = None, payload: dict[str, Any] | None = None) -> Any:
    headers = {"User-Agent": "jenil-149-profile-generator"}
    if token:
        headers["Authorization"] = f"Bearer {token}"
    data = None
    if payload is not None:
        headers["Content-Type"] = "application/json"
        data = json.dumps(payload).encode("utf-8")
    req = urllib.request.Request(url, data=data, headers=headers)
    with urllib.request.urlopen(req, timeout=20) as resp:
        return json.loads(resp.read().decode("utf-8"))


def fetch_live_data(token: str) -> dict[str, Any]:
    query = """
    query($login: String!) {
      user(login: $login) {
        name
        followers { totalCount }
        repositories(ownerAffiliations: OWNER, isFork: false, privacy: PUBLIC) { totalCount }
        contributionsCollection {
          totalCommitContributions
          totalPullRequestContributions
          contributionCalendar {
            totalContributions
            weeks {
              contributionDays {
                date
                contributionCount
              }
            }
          }
        }
      }
    }
    """
    gql = fetch_json(
        "https://api.github.com/graphql",
        token=token,
        payload={"query": query, "variables": {"login": USERNAME}},
    )
    user = gql["data"]["user"]
    commits: list[str] = []
    for repo in ("Trackwise", "portfolio", "jenil-149"):
        try:
            items = fetch_json(
                f"https://api.github.com/repos/{USERNAME}/{repo}/commits?per_page=4",
                token=token,
            )
            for c in items:
                sha = c["sha"][:7]
                full_msg = c["commit"]["message"].splitlines()[0]
                low = full_msg.lower()
                if any(skip in low for skip in ("old name", "rename project", "wip", "merge ")):
                    continue
                msg = full_msg[:30]
                dt_str = c["commit"]["author"]["date"]
                commits.append((dt_str, f"{sha} {msg}"))
        except Exception:
            continue
    commits.sort(reverse=True)
    log_lines = [line for _, line in commits[:6]]
    if len(log_lines) < 6:
        log_lines.extend(DEFAULT_COMMITS[len(log_lines) :])
    return {"user": user, "commits": log_lines}


DEFAULT_COMMITS = [
    "8b74440 feat: add JM favicon & icons",
    "0a1c436 feat(contact): add api route",
    "15d63cb security: HTTP security hdrs",
    "80fbfa1 fix(security): Phase 1 hard",
    "cd974fb fix(k6): avoid reserved var",
    "2d5a41e feat(trackwise): AST engine",
]


def load_data(snapshot_path: str | None) -> dict[str, Any]:
    token = os.environ.get("GITHUB_TOKEN") or os.environ.get("GH_TOKEN")
    if snapshot_path:
        raw = json.load(open(snapshot_path, encoding="utf-8"))
        user = raw["data"]["user"] if "data" in raw else raw["user"]
        commits = raw.get("commits", DEFAULT_COMMITS)
        return {"user": user, "commits": commits}
    if token:
        try:
            return fetch_live_data(token)
        except Exception as exc:
            print(f"Live fetch failed ({exc}), falling back to cached snapshot.", file=sys.stderr)
    fallback = ASSETS_DIR.parent / "scripts" / "snapshot.json"
    if fallback.exists():
        raw = json.load(open(fallback, encoding="utf-8"))
        user = raw["data"]["user"] if "data" in raw else raw["user"]
        return {"user": user, "commits": raw.get("commits", DEFAULT_COMMITS)}
    raise RuntimeError("No GITHUB_TOKEN and no snapshot file provided.")


def compute_stats(user: dict[str, Any]) -> dict[str, Any]:
    cc = user["contributionsCollection"]
    cal = cc["contributionCalendar"]
    days = [d for w in cal["weeks"] for d in w["contributionDays"]]
    active = sum(1 for d in days if d["contributionCount"] > 0)
    best = cur = 0
    for d in days:
        if d["contributionCount"] > 0:
            cur += 1
            best = max(best, cur)
        else:
            cur = 0
    return {
        "name": user.get("name") or "Jenil Mistry",
        "followers": user["followers"]["totalCount"],
        "repos": user["repositories"]["totalCount"],
        "contributions": cal["totalContributions"],
        "commits": cc["totalCommitContributions"],
        "prs": cc["totalPullRequestContributions"],
        "active_days": active,
        "best_streak": best,
        "weeks": cal["weeks"][-52:],
    }


def make_room(commits: list[str], name: str) -> str:
    now_ist = dt.datetime.now(dt.timezone(dt.timedelta(hours=5, minutes=30)))
    sec_of_day = now_ist.hour * 3600 + now_ist.minute * 60 + now_ist.second
    hour_delay = -(sec_of_day % 43200)
    min_delay = -(sec_of_day % 3600)

    parts: list[str] = []
    # Wall backdrop & subtle stripes
    parts.append('<rect x="0" y="0" width="900" height="420" fill="#181e2c"/>')
    parts.append('<g class="room-scene">')
    for x in range(0, 900, 36):
        parts.append(f'<rect x="{x}" y="0" width="16" height="328" fill="#1e2538"/>')

    # Window on left with twilight sky, moon/sun, drifting cloud & stars
    parts.append('<rect x="60" y="34" width="214" height="164" fill="#0d111a"/>')
    parts.append('<rect x="68" y="42" width="198" height="148" fill="#2b5f9e"/>')
    parts.append('<clipPath id="win"><rect x="68" y="42" width="198" height="148"/></clipPath>')
    parts.append('<g clip-path="url(#win)">')
    parts.append('<rect x="68" y="130" width="198" height="60" fill="#3a72b5"/>')
    parts.append('<rect x="68" y="160" width="198" height="30" fill="#527aa6"/>')
    # Sun/moon glow
    parts.append(f'<rect x="202" y="58" width="24" height="24" fill="{ACCENT_YELLOW}" class="pl"/>')
    parts.append(f'<rect x="206" y="62" width="16" height="16" fill="#fff0a6"/>')
    # Drifting pixel cloud
    parts.append('<g class="cl" style="animation-duration:22s"><rect x="92" y="76" width="48" height="10" fill="#e6eef8"/>'
                 '<rect x="102" y="68" width="24" height="10" fill="#e6eef8"/></g>')
    # Twinkling stars
    for sx, sy, dl in [(88, 56, "0s"), (144, 52, "1.1s"), (180, 92, "2.0s"), (114, 102, "0.6s")]:
        parts.append(f'<rect x="{sx}" y="{sy}" width="3" height="3" fill="{TEXT_LIGHT}" class="tw" style="animation-delay:{dl}"/>')
    # Distant silhouette skyline inside window
    for bx, bw, bh in [(68, 22, 26), (92, 18, 42), (112, 28, 20), (144, 16, 36), (178, 26, 28), (210, 22, 46), (236, 30, 24)]:
        parts.append(f'<rect x="{bx}" y="{190-bh}" width="{bw}" height="{bh}" fill="#172338"/>')
    parts.append("</g>")
    # Window muntins & wooden sill
    parts.append('<rect x="164" y="42" width="6" height="148" fill="#0d111a"/>')
    parts.append('<rect x="68" y="112" width="198" height="6" fill="#0d111a"/>')
    parts.append('<rect x="52" y="196" width="230" height="10" fill="#6b4a30"/>')
    parts.append('<rect x="52" y="206" width="230" height="3" fill="#4b321e"/>')

    # Framed wall sign (avoids repeating name shown in About card below)
    parts.append(f'<rect x="296" y="22" width="308" height="56" fill="{TEXT_LIGHT}"/>')
    parts.append(f'<rect x="300" y="26" width="300" height="48" fill="none" stroke="{OBSIDIAN}" stroke-width="3"/>')
    # Subtle viewfinder corner ticks (nod to photography)
    for cx, cy in [(306, 32), (594, 32), (306, 68), (594, 68)]:
        sx = 1 if cx < 450 else -1
        sy = 1 if cy < 50 else -1
        parts.append(f'<path d="M{cx} {cy+sy*6} V{cy} H{cx+sx*6}" fill="none" stroke="{ACCENT_ORANGE}" stroke-width="2"/>')
    parts.append(
        f'<text x="450" y="58" text-anchor="middle" font-family="{FONT_MONO}" '
        f'font-weight="bold" font-size="19" letter-spacing="2" fill="{OBSIDIAN}">CODE · FRAME · SHIP</text>'
    )

    # Analog wall clock
    parts.append(f'<circle cx="780" cy="56" r="26" fill="{TEXT_LIGHT}" stroke="{OBSIDIAN}" stroke-width="4"/>')
    parts.append(f'<line x1="780" y1="56" x2="780" y2="41" stroke="{OBSIDIAN}" stroke-width="3" stroke-linecap="round" class="sp sph" '
                 f'style="transform-origin:780px 56px;animation-delay:{hour_delay}s"/>')
    parts.append(f'<line x1="780" y1="56" x2="780" y2="35" stroke="{OBSIDIAN}" stroke-width="2" stroke-linecap="round" class="sp" '
                 f'style="transform-origin:780px 56px;animation-delay:{min_delay}s"/>')
    parts.append(f'<circle cx="780" cy="56" r="3" fill="{ACCENT_ORANGE}"/>')

    # Right Shelf 1: Tech-stack books
    parts.append('<rect x="640" y="148" width="220" height="8" fill="#6b4a30"/>')
    parts.append('<rect x="640" y="156" width="220" height="3" fill="#4b321e"/>')
    books_top = [
        (652, 46, "#3572A5"),  # Python
        (680, 58, "#3178c6"),  # TypeScript
        (708, 44, ACCENT_YELLOW),  # JavaScript
        (736, 54, ACCENT_PURPLE),  # C++/Tech
        (764, 48, ACCENT_GREEN),   # Supabase/Backend
        (792, 60, ACCENT_ORANGE),  # Photography/HTML
    ]
    for bx, bh, bc in books_top:
        by = 148 - bh
        parts.append(f'<rect x="{bx}" y="{by}" width="22" height="{bh}" fill="{bc}"/>')
        parts.append(f'<rect x="{bx}" y="{by}" width="22" height="4" fill="#ffffff" opacity="0.28"/>')
        parts.append(f'<rect x="{bx+4}" y="{by+12}" width="14" height="3" fill="#000000" opacity="0.32"/>')
        parts.append(f'<rect x="{bx+4}" y="{by+bh-10}" width="14" height="2" fill="#000000" opacity="0.22"/>')

    # Right Shelf 2: Books + Retro Rangefinder Camera + Framed Print
    parts.append('<rect x="640" y="238" width="220" height="8" fill="#6b4a30"/>')
    parts.append('<rect x="640" y="246" width="220" height="3" fill="#4b321e"/>')
    for bx, bh, bc in [(652, 44, "#2496ED"), (680, 54, "#3ECF8E"), (708, 46, ACCENT_GREEN)]:
        by = 238 - bh
        parts.append(f'<rect x="{bx}" y="{by}" width="22" height="{bh}" fill="{bc}"/>')
        parts.append(f'<rect x="{bx}" y="{by}" width="22" height="4" fill="#ffffff" opacity="0.25"/>')
        parts.append(f'<rect x="{bx+4}" y="{by+11}" width="14" height="3" fill="#000000" opacity="0.3"/>')
    # Vintage pixel camera (subtle nod to concert/street/birding photography)
    parts.append('<rect x="752" y="210" width="44" height="28" fill="#252c38" stroke="#586475" stroke-width="2"/>')
    parts.append('<rect x="760" y="203" width="14" height="8" fill="#252c38" stroke="#586475" stroke-width="1.5"/>')
    parts.append('<rect x="782" y="206" width="8" height="5" fill="#d92d20"/>')  # Shutter/REC dot
    parts.append('<circle cx="774" cy="224" r="10" fill="#10141c" stroke="#9aa8ba" stroke-width="2"/>')
    parts.append('<circle cx="774" cy="224" r="5" fill="#2a3d59"/>')
    parts.append('<rect x="771" y="221" width="3" height="3" fill="#8fd8ff" opacity="0.8"/>')
    # Spare mini lens next to camera
    parts.append('<rect x="812" y="218" width="18" height="20" fill="#1b212c" stroke="#586475" stroke-width="1.5"/>')
    parts.append('<rect x="812" y="224" width="18" height="4" fill="#E8C547" opacity="0.7"/>')

    # Desk
    parts.append('<rect x="250" y="262" width="400" height="14" fill="#7a5230"/>')
    parts.append('<rect x="250" y="276" width="400" height="6" fill="#5d3f26"/>')
    parts.append('<rect x="266" y="282" width="14" height="46" fill="#5d3f26"/>')
    parts.append('<rect x="620" y="282" width="14" height="46" fill="#5d3f26"/>')

    # Warm desk lamp
    parts.append('<rect x="260" y="252" width="32" height="10" fill="#4f3520"/>')
    parts.append('<rect x="273" y="148" width="6" height="104" fill="#2a303f"/>')
    parts.append(f'<polygon points="240,148 318,148 298,108 260,108" fill="{ACCENT_YELLOW}"/>')
    parts.append(f'<polygon points="240,148 318,148 348,260 212,260" fill="{ACCENT_YELLOW}" opacity="0.06" class="fl"/>')

    # Wide monitor showing live git log
    parts.append('<rect x="325" y="96" width="250" height="150" fill="#32394a" rx="3"/>')
    parts.append('<rect x="333" y="104" width="234" height="134" fill="#0b1019"/>')
    parts.append('<rect x="435" y="246" width="30" height="16" fill="#32394a"/>')
    parts.append('<rect x="410" y="258" width="80" height="6" fill="#32394a"/>')
    parts.append(f'<text x="344" y="121" font-family="{FONT_MONO}" font-size="10" fill="{TEXT_LIGHT}">$ git log --oneline</text>')
    # Terminal dots
    parts.append(f'<circle cx="554" cy="117" r="2.5" fill="{ACCENT_GREEN}"/>')
    parts.append(f'<circle cx="545" cy="117" r="2.5" fill="{ACCENT_YELLOW}"/>')
    parts.append(f'<circle cx="536" cy="117" r="2.5" fill="{ACCENT_ORANGE}"/>')
    parts.append('<clipPath id="scr"><rect x="339" y="130" width="222" height="92"/></clipPath>')
    parts.append('<g clip-path="url(#scr)"><g class="sc">')
    scroll_lines = commits + commits
    for idx, line in enumerate(scroll_lines):
        y = 143 + idx * 13
        parts.append(
            f'<text x="344" y="{y}" font-family="{FONT_MONO}" font-size="8.8" fill="{ACCENT_GREEN}">{esc(line)}</text>'
        )
    parts.append("</g></g>")

    # Gaming/dev PC tower with dual spinning fans in portfolio purple & orange
    parts.append('<rect x="590" y="174" width="48" height="86" fill="#202938" rx="3" stroke="#5f6f85" stroke-width="2"/>')
    parts.append('<rect x="595" y="179" width="38" height="76" fill="#0f1520"/>')
    for cy, ring_c, blade_c in [(198, ACCENT_PURPLE, "#cca6ff"), (231, ACCENT_ORANGE, "#ffba70")]:
        parts.append(f'<circle cx="614" cy="{cy}" r="13" fill="#182231" stroke="{ring_c}" stroke-width="2"/>')
        parts.append(f'<g transform="translate(614 {cy})"><g class="pc-fan">')
        parts.append('<rect x="-11" y="-11" width="22" height="22" fill="none"/>')
        parts.append(
            f'<path d="M0 -2 C-1 -5 0 -10 3 -10 C6 -9 5 -5 2 0 C5 -1 10 0 10 3 '
            f'C9 6 5 5 0 2 C1 5 0 10 -3 10 C-6 9 -5 5 -2 0 C-5 1 -10 0 -10 -3 '
            f'C-9 -6 -5 -5 0 -2Z" fill="{blade_c}"/>'
        )
        parts.append(f'</g><circle r="3" fill="{TEXT_LIGHT}"/></g>')
    parts.append(f'<circle cx="629" cy="182" r="2" fill="{ACCENT_GREEN}" class="bk"/>')

    # Steaming coffee mug
    parts.append(f'<rect x="524" y="248" width="22" height="12" fill="{TEXT_LIGHT}" stroke="#526174" stroke-width="1.5"/>')
    parts.append('<ellipse cx="535" cy="248" rx="11" ry="3" fill="#6b422c"/>')
    parts.append(f'<path d="M546 250 Q556 248 553 256 Q551 260 546 258" fill="none" stroke="{TEXT_LIGHT}" stroke-width="3.5"/>')
    parts.append('<path d="M530 242 Q525 236 531 231 M539 242 Q545 235 539 229" fill="none" stroke="#c5d3df" stroke-width="2" class="st"/>')

    # Headphones with green & purple accents
    parts.append('<path d="M563 248 V244 Q563 232 576 232 Q589 232 589 244 V248" fill="none" stroke="#252d3a" stroke-width="5"/>')
    parts.append('<rect x="559" y="246" width="8" height="14" fill="#32394a" stroke="#65758b" stroke-width="1"/>')
    parts.append('<rect x="585" y="246" width="8" height="14" fill="#32394a" stroke="#65758b" stroke-width="1"/>')
    parts.append(f'<rect x="561" y="250" width="4" height="7" fill="{ACCENT_GREEN}"/>')
    parts.append(f'<rect x="587" y="250" width="4" height="7" fill="{ACCENT_PURPLE}"/>')

    # Wooden plank floor
    parts.append('<rect x="0" y="320" width="900" height="12" fill="#6b4a30"/>')
    parts.append('<rect x="0" y="332" width="900" height="88" fill="#543825"/>')
    for fy in (344, 366, 388, 410):
        parts.append(f'<rect x="0" y="{fy}" width="900" height="2" fill="#412b1c"/>')
    for fx in (40, 150, 260, 370, 480, 590, 700, 810):
        parts.append(f'<rect x="{fx}" y="332" width="2" height="88" fill="#412b1c"/>')

    # Potted swaying plant
    parts.append('<rect x="150" y="280" width="44" height="50" fill="#b5603c"/>')
    parts.append('<rect x="146" y="276" width="52" height="8" fill="#c97246"/>')
    parts.append('<g class="sw" style="transform-origin:172px 278px">')
    parts.append('<rect x="168" y="214" width="8" height="62" fill="#4e8f3c"/>')
    parts.append(f'<rect x="130" y="230" width="40" height="10" fill="{ACCENT_GREEN}"/>')
    parts.append(f'<rect x="176" y="246" width="40" height="10" fill="{ACCENT_GREEN}"/>')
    parts.append('<rect x="140" y="258" width="30" height="8" fill="#4e8f3c"/>')
    parts.append(f'<rect x="160" y="202" width="24" height="12" fill="{ACCENT_GREEN}"/>')
    parts.append("</g>")

    # Patrolling pixel cat
    parts.append('<g class="cat-walk">')
    parts.append('<g class="cat-tail"><rect x="650" y="294" width="18" height="6" fill="#F28C28"/>'
                 '<rect x="646" y="286" width="8" height="8" fill="#F28C28"/></g>')
    parts.append('<rect x="666" y="290" width="56" height="24" fill="#F28C28"/>')
    parts.append('<g class="cat-head"><rect x="712" y="280" width="26" height="24" fill="#F28C28"/>'
                 '<rect x="714" y="274" width="8" height="8" fill="#F28C28"/>'
                 '<rect x="728" y="274" width="8" height="8" fill="#F28C28"/>'
                 '<rect x="732" y="288" width="3" height="3" fill="#1e1612"/>'
                 '<rect x="738" y="295" width="5" height="2" fill="#f7c88a"/></g>')
    parts.append('<g class="cat-leg-a"><rect x="674" y="310" width="8" height="10" fill="#F28C28"/>'
                 '<rect x="714" y="310" width="8" height="10" fill="#F28C28"/></g>')
    parts.append('<g class="cat-leg-b"><rect x="690" y="310" width="8" height="10" fill="#f7c88a"/>'
                 '<rect x="726" y="310" width="8" height="10" fill="#f7c88a"/></g>')
    parts.append("</g>")

    parts.append("</g>")
    return svg_wrap(900, 420, "".join(parts))


def make_about(stats: dict[str, Any], avatar_b64: str) -> str:
    body = (
        f'<rect x="0" y="0" width="900" height="152" fill="{BG_CARD}" rx="12"/>'
        f'<rect x="1" y="1" width="898" height="150" rx="12" fill="none" stroke="{BORDER}" stroke-width="2"/>'
        f'<text x="32" y="38" font-family="{FONT_MONO}" font-size="14" fill="{ACCENT_GREEN}">&gt; ABOUT</text>'
        f'<text x="32" y="76" font-family="{FONT_MONO}" font-size="28" font-weight="bold" fill="{TEXT_LIGHT}">{esc(stats["name"])}</text>'
        f'<text x="32" y="106" font-family="{FONT_MONO}" font-size="15" fill="{TEXT_LIGHT}">Building AI systems, full-stack apps &amp; shooting street frames.</text>'
        f'<text x="32" y="131" font-family="{FONT_MONO}" font-size="12" fill="{TEXT_MUTED}">'
        f'{stats["followers"]} followers · {stats["repos"]} repositories · {stats["contributions"]} contributions · {stats["commits"]} commits'
        f"</text>"
        f'<rect x="778" y="29" width="92" height="92" fill="{TEXT_LIGHT}"/>'
        f'<rect x="782" y="33" width="84" height="84" fill="#0d111a"/>'
        f'<image x="784" y="35" width="80" height="80" preserveAspectRatio="none" '
        f'style="image-rendering:pixelated;image-rendering:crisp-edges" '
        f'href="data:image/jpeg;base64,{avatar_b64}"/>'
        f'<rect x="777" y="28" width="94" height="94" fill="none" stroke="{ACCENT_GREEN}" stroke-width="2" class="pl"/>'
    )
    return svg_wrap(900, 152, body)


def iso_pt(col: float, row: float) -> tuple[float, float]:
    # Clean isometric projection fitting 52 weeks x 7 days across the island
    x0, y0 = 204.0, 188.0
    return x0 + col * 10.4 - row * 11.4, y0 + col * 3.15 + row * 5.6


def iso_poly(pts: list[tuple[float, float]]) -> str:
    return " ".join(f"{x:.1f},{y:.1f}" for x, y in pts)


def make_city(stats: dict[str, Any]) -> str:
    weeks = stats["weeks"]
    n_cols = len(weeks)
    parts: list[str] = []
    parts.append('<clipPath id="citycard"><rect width="900" height="520" rx="12"/></clipPath>')
    parts.append('<g clip-path="url(#citycard)">')

    # Crisp coastal sky & ocean
    parts.append('<rect x="0" y="0" width="900" height="142" fill="#4683c2"/>')
    parts.append('<rect x="0" y="142" width="900" height="378" fill="#255988"/>')
    parts.append('<rect x="0" y="140" width="900" height="3" fill="#8bc3ea"/>')

    # Glowing pixel sun
    parts.append(f'<circle cx="716" cy="76" r="28" fill="{ACCENT_YELLOW}" opacity="0.22" class="pl"/>')
    parts.append(f'<g transform="translate(716,76)">'
                 f'<rect x="-12" y="-12" width="24" height="24" fill="{ACCENT_YELLOW}"/>'
                 f'<rect x="-7" y="-17" width="14" height="5" fill="{ACCENT_YELLOW}"/>'
                 f'<rect x="-7" y="12" width="14" height="5" fill="{ACCENT_YELLOW}"/>'
                 f'<rect x="-17" y="-7" width="5" height="14" fill="{ACCENT_YELLOW}"/>'
                 f'<rect x="12" y="-7" width="5" height="14" fill="{ACCENT_YELLOW}"/></g>')

    # Drifting clouds
    for cx, cy, sc, dur, dl in [(342, 46, 1.0, "24s", "-4s"), (528, 72, 1.2, "28s", "-12s")]:
        parts.append(
            f'<g class="cl" style="animation-duration:{dur};animation-delay:{dl}">'
            f'<g transform="translate({cx},{cy}) scale({sc})">'
            '<rect x="0" y="8" width="54" height="10" fill="#eef4fb"/>'
            '<rect x="10" y="1" width="24" height="9" fill="#eef4fb"/>'
            '<rect x="28" y="-4" width="16" height="12" fill="#eef4fb"/></g></g>'
        )

    # Pixel birds
    parts.append('<g class="bird">')
    for bx, by in [(390, 92), (404, 86), (416, 94)]:
        parts.append(f'<path d="M{bx} {by} l3 -3 l3 3" fill="none" stroke="#1b2a40" stroke-width="2"/>')
    parts.append("</g>")

    # Portfolio-striped hot air balloon
    parts.append('<g class="bb" style="animation-duration:6s">')
    parts.append(f'<rect x="824" y="42" width="26" height="22" fill="{ACCENT_PURPLE}"/>')
    parts.append(f'<rect x="830" y="42" width="7" height="22" fill="{ACCENT_YELLOW}"/>')
    parts.append(f'<rect x="837" y="42" width="7" height="22" fill="{ACCENT_ORANGE}"/>')
    parts.append('<rect x="828" y="64" width="18" height="4" fill="#6b4a30"/>')
    parts.append('<line x1="831" y1="68" x2="833" y2="75" stroke="#2b2118" stroke-width="1.5"/>')
    parts.append('<line x1="843" y1="68" x2="841" y2="75" stroke="#2b2118" stroke-width="1.5"/>')
    parts.append('<rect x="832" y="75" width="10" height="8" fill="#8b5e34"/></g>')

    # Ocean ripples
    waves = [(40, 210), (140, 250), (80, 320), (310, 440), (470, 470), (650, 430),
             (790, 310), (820, 230), (640, 175), (370, 165), (560, 485), (160, 495)]
    for i, (wx, wy) in enumerate(waves):
        parts.append(f'<rect x="{wx}" y="{wy}" width="26" height="2" fill="#8bc3ea" opacity="0.55" '
                     f'class="wv" style="animation-delay:-{i*0.4:.1f}s"/>')
        parts.append(f'<rect x="{wx+8}" y="{wy+5}" width="14" height="2" fill="#8bc3ea" opacity="0.35" '
                     f'class="wv" style="animation-delay:-{i*0.4:.1f}s"/>')

    # Island base: foam, sand, grass, road
    def pad_poly(pad_c: float, pad_r: float) -> str:
        return iso_poly([
            iso_pt(-pad_c, -pad_r),
            iso_pt(n_cols + pad_c, -pad_r),
            iso_pt(n_cols + pad_c, 7 + pad_r),
            iso_pt(-pad_c, 7 + pad_r),
        ])

    # Ocean foam shadow ring
    parts.append(f'<polygon points="{pad_poly(3.6, 2.3)}" fill="#8bc3ea" opacity="0.45"/>')
    # Sandy shoreline
    parts.append(f'<polygon points="{pad_poly(2.6, 1.7)}" fill="#e3c588"/>')
    # Lower cliff/wet sand edge on front
    front_pts = [
        iso_pt(-2.6, 8.7),
        iso_pt(n_cols + 2.6, 8.7),
        (iso_pt(n_cols + 2.6, 8.7)[0], iso_pt(n_cols + 2.6, 8.7)[1] + 10),
        (iso_pt(-2.6, 8.7)[0], iso_pt(-2.6, 8.7)[1] + 10),
    ]
    parts.append(f'<polygon points="{iso_poly(front_pts)}" fill="#b3925d"/>')
    # Lush island park deck
    parts.append(f'<polygon points="{pad_poly(1.3, 1.0)}" fill="#4c8e43"/>')
    # City block asphalt pad
    parts.append(f'<polygon points="{pad_poly(0.3, 0.25)}" fill="#252e3d"/>')

    # Front road strip
    road_pts = [iso_pt(-0.8, 7.2), iso_pt(n_cols + 0.8, 7.2), iso_pt(n_cols + 0.8, 8.15), iso_pt(-0.8, 8.15)]
    parts.append(f'<polygon points="{iso_poly(road_pts)}" fill="#1d2431"/>')
    for rc in range(0, n_cols, 3):
        p1 = iso_pt(rc, 7.67)
        p2 = iso_pt(rc + 1.5, 7.67)
        parts.append(f'<line x1="{p1[0]:.1f}" y1="{p1[1]:.1f}" x2="{p2[0]:.1f}" y2="{p2[1]:.1f}" '
                     f'stroke="{TEXT_LIGHT}" stroke-width="1.5" opacity="0.5"/>')

    # Animated tiny pixel car on the road
    car_start = iso_pt(0, 7.55)
    parts.append(
        f'<g class="car"><g transform="translate({car_start[0]:.1f},{car_start[1]:.1f})">'
        f'<rect x="-5" y="-5" width="11" height="5" fill="{ACCENT_YELLOW}"/>'
        f'<rect x="-2" y="-8" width="6" height="3" fill="{TEXT_LIGHT}"/></g></g>'
    )

    # Back-row park trees along top edge of island
    for tc in range(1, n_cols, 4):
        tx, ty = iso_pt(tc, -0.75)
        parts.append(f'<rect x="{tx-1:.1f}" y="{ty-7:.1f}" width="2" height="8" fill="#6b4a30"/>')
        parts.append(f'<rect x="{tx-5:.1f}" y="{ty-13:.1f}" width="10" height="7" fill="#3b7a34"/>')
        parts.append(f'<rect x="{tx-4:.1f}" y="{ty-15:.1f}" width="8" height="4" fill="{ACCENT_GREEN}"/>')

    # Isometric skyscrapers for every day in Jenil's GitHub contribution calendar
    beacons: list[tuple[float, float, int]] = []
    for col, week in enumerate(weeks):
        days = week["contributionDays"]
        for row, day in enumerate(days):
            cnt = day["contributionCount"]
            p0 = iso_pt(col + 0.08, row + 0.08)
            p1 = iso_pt(col + 0.92, row + 0.08)
            p2 = iso_pt(col + 0.92, row + 0.92)
            p3 = iso_pt(col + 0.08, row + 0.92)
            if cnt == 0:
                fill = "#313d50" if (col + row) % 2 == 0 else "#2a3445"
                parts.append(f'<polygon points="{iso_poly([p0, p1, p2, p3])}" fill="{fill}" stroke="#232c3b" stroke-width="0.5"/>')
                continue

            h = min(78.0, 7.0 + cnt * 3.4)
            # Color ramp echoing portfolio palette
            if cnt <= 2:
                top_c, left_c, right_c, win_c = "#688996", "#465e6d", "#334754", "#9be0ff"
            elif cnt <= 6:
                top_c, left_c, right_c, win_c = "#7bbf75", "#4c8062", "#355d48", ACCENT_YELLOW
            elif cnt <= 12:
                top_c, left_c, right_c, win_c = ACCENT_GREEN, "#558c5d", "#3c6844", ACCENT_YELLOW
            else:
                top_c, left_c, right_c, win_c = "#d0a8ff", "#6e5599", "#4f3b70", ACCENT_YELLOW

            t0 = (p0[0], p0[1] - h)
            t1 = (p1[0], p1[1] - h)
            t2 = (p2[0], p2[1] - h)
            t3 = (p3[0], p3[1] - h)
            # Left face (p3 -> p2)
            parts.append(f'<polygon points="{iso_poly([p3, p2, t2, t3])}" fill="{left_c}"/>')
            # Right face (p2 -> p1)
            parts.append(f'<polygon points="{iso_poly([p2, p1, t1, t2])}" fill="{right_c}"/>')
            # Roof
            parts.append(f'<polygon points="{iso_poly([t0, t1, t2, t3])}" fill="{top_c}"/>')

            # Tiny glowing windows on tallest skyscrapers
            if h >= 16:
                floors = min(6, int((h - 6) // 9))
                for f in range(floors):
                    wy = p3[1] - 6 - f * 9
                    wx = p3[0] + 4
                    parts.append(f'<rect x="{wx:.1f}" y="{wy:.1f}" width="2" height="3" fill="{win_c}" opacity="0.85"/>')
                    wx2 = p2[0] + 3
                    parts.append(f'<rect x="{wx2:.1f}" y="{wy+2:.1f}" width="2" height="3" fill="{ACCENT_GREEN}" opacity="0.65"/>')

            if cnt >= 14:
                beacons.append(((t0[0] + t2[0]) / 2, (t0[1] + t2[1]) / 2, cnt))

    # Rooftop antennas with blinking beacons on top commit days
    for idx, (bx, by, _cnt) in enumerate(sorted(beacons, key=lambda b: -b[2])[:8]):
        bc = ACCENT_ORANGE if idx % 2 == 0 else ACCENT_YELLOW
        parts.append(f'<line x1="{bx:.1f}" y1="{by:.1f}" x2="{bx:.1f}" y2="{by-8:.1f}" stroke="{TEXT_LIGHT}" stroke-width="1"/>')
        parts.append(f'<circle cx="{bx:.1f}" cy="{by-9:.1f}" r="2" fill="{bc}" class="bk" style="animation-delay:{idx*0.25:.2f}s"/>')

    # Front beach umbrellas (portfolio accent pops)
    for uc, ucol in [(6, ACCENT_ORANGE), (20, ACCENT_PURPLE), (34, ACCENT_YELLOW), (46, ACCENT_GREEN)]:
        ux, uy = iso_pt(uc, 8.65)
        parts.append(f'<line x1="{ux:.1f}" y1="{uy:.1f}" x2="{ux:.1f}" y2="{uy-7:.1f}" stroke="#6b4a30" stroke-width="1.5"/>')
        parts.append(f'<rect x="{ux-6:.1f}" y="{uy-10:.1f}" width="12" height="4" fill="{ucol}"/>')

    # Blimp towing yearly CONTRIBUTIONS banner (top-left)
    contrib_fmt = f"{stats['contributions']:,}"
    parts.append('<g class="blimp"><g transform="translate(24,22)">')
    parts.append(f'<rect x="0" y="6" width="122" height="44" fill="{TEXT_LIGHT}" stroke="#2b2118" stroke-width="2"/>')
    parts.append(f'<text x="61" y="29" text-anchor="middle" font-family="{FONT_MONO}" font-size="20" font-weight="bold" fill="#1b1612">{esc(contrib_fmt)}</text>')
    parts.append(f'<text x="61" y="43" text-anchor="middle" font-family="{FONT_MONO}" font-size="9" font-weight="bold" fill="#594635">CONTRIBUTIONS</text>')
    parts.append(f'<line x1="122" y1="18" x2="146" y2="18" stroke="{TEXT_LIGHT}" stroke-width="1.5"/>')
    parts.append(f'<line x1="122" y1="38" x2="146" y2="38" stroke="{TEXT_LIGHT}" stroke-width="1.5"/>')
    # Orange blimp hull
    parts.append(f'<rect x="150" y="10" width="60" height="36" fill="{ACCENT_ORANGE}"/>')
    parts.append(f'<rect x="142" y="16" width="76" height="24" fill="{ACCENT_ORANGE}"/>')
    parts.append(f'<rect x="156" y="14" width="44" height="5" fill="#ffd299"/>')
    parts.append('<rect x="218" y="8" width="10" height="12" fill="#ffd299"/>')
    parts.append('<rect x="218" y="36" width="10" height="12" fill="#ffd299"/>')
    parts.append('<rect x="162" y="47" width="34" height="8" fill="#6b4a30"/>')
    parts.append(f'<rect x="167" y="49" width="5" height="4" fill="{ACCENT_YELLOW}"/>')
    parts.append(f'<rect x="177" y="49" width="5" height="4" fill="{ACCENT_YELLOW}"/>')
    parts.append(f'<rect x="187" y="49" width="5" height="4" fill="{ACCENT_YELLOW}"/>')
    parts.append("</g></g>")

    # Sailboat on ocean (right) towing PULL REQUESTS flag
    parts.append('<g class="boat"><g transform="translate(658,200)">')
    parts.append('<rect x="46" y="-26" width="3" height="66" fill="#4a3223"/>')
    parts.append(f'<rect x="8" y="-20" width="84" height="38" fill="{TEXT_LIGHT}" stroke="#2b2118" stroke-width="2"/>')
    parts.append(f'<text x="50" y="-1" text-anchor="middle" font-family="{FONT_MONO}" font-size="16" font-weight="bold" fill="#1b1612">{stats["prs"]}</text>')
    parts.append(f'<text x="50" y="12" text-anchor="middle" font-family="{FONT_MONO}" font-size="8.5" font-weight="bold" fill="#594635">PULL REQUESTS</text>')
    parts.append('<polygon points="8,36 92,36 80,52 20,52" fill="#7a4c2a"/>')
    parts.append('<rect x="16" y="36" width="68" height="4" fill="#a86d40"/>')
    parts.append("</g></g>")

    # Lighthouse on bottom-left showing BEST STREAK
    parts.append('<g transform="translate(22,350)">')
    # Rock base
    parts.append('<polygon points="0,122 18,98 68,98 88,122" fill="#4e596b"/>')
    # Tower stripes
    parts.append(f'<polygon points="22,98 64,98 58,34 28,34" fill="{TEXT_LIGHT}"/>')
    parts.append(f'<rect x="25" y="76" width="36" height="14" fill="{ACCENT_ORANGE}"/>')
    parts.append(f'<rect x="27" y="48" width="32" height="14" fill="{ACCENT_ORANGE}"/>')
    # Lamp room & beam
    parts.append('<rect x="30" y="18" width="26" height="16" fill="#1f2738"/>')
    parts.append(f'<rect x="34" y="21" width="18" height="10" fill="{ACCENT_YELLOW}" class="pl"/>')
    parts.append(f'<polygon points="52,22 146,2 146,44" fill="{ACCENT_YELLOW}" class="bm"/>')
    parts.append(f'<polygon points="28,18 58,18 43,4" fill="{ACCENT_ORANGE}"/>')
    # Plaque sign
    parts.append(f'<rect x="60" y="54" width="84" height="36" fill="{TEXT_LIGHT}" stroke="#2b2118" stroke-width="2"/>')
    parts.append(f'<text x="102" y="72" text-anchor="middle" font-family="{FONT_MONO}" font-size="14" font-weight="bold" fill="#1b1612">{stats["best_streak"]}D</text>')
    parts.append(f'<text x="102" y="84" text-anchor="middle" font-family="{FONT_MONO}" font-size="8" font-weight="bold" fill="#594635">BEST STREAK</text>')
    parts.append("</g>")

    # Pixel star emblem displaying COMMITS
    parts.append('<g class="fy" style="animation-duration:4.4s"><g transform="translate(232,438)">')
    parts.append(f'<polygon points="0,-44 13,-15 44,-13 19,8 27,39 0,22 -27,39 -19,8 -44,-13 -13,-15" '
                 f'fill="{ACCENT_YELLOW}" stroke="#b8921c" stroke-width="2"/>')
    parts.append(f'<text x="0" y="2" text-anchor="middle" font-family="{FONT_MONO}" font-size="15" font-weight="bold" fill="#1b1612">{stats["commits"]}</text>')
    parts.append(f'<text x="0" y="15" text-anchor="middle" font-family="{FONT_MONO}" font-size="8" font-weight="bold" fill="#594635">COMMITS</text>')
    parts.append("</g></g>")

    # Bottom-right HUD pill
    parts.append(f'<rect x="606" y="488" width="280" height="22" fill="{BG_DARK}" rx="6" opacity="0.9" stroke="{BORDER}" stroke-width="1"/>')
    parts.append(
        f'<text x="746" y="503" text-anchor="middle" font-family="{FONT_MONO}" font-size="11" '
        f'font-weight="bold" fill="{TEXT_LIGHT}">INDIA · IST · {stats["active_days"]} DAYS ACTIVE</text>'
    )
    parts.append("</g>")
    return svg_wrap(900, 520, "".join(parts))


def make_header(title: str) -> str:
    upper = title.upper()
    line_x = 46 + len(upper) * 15.5
    body = (
        f'<text x="8" y="30" font-family="{FONT_MONO}" font-size="22" font-weight="bold" fill="{ACCENT_GREEN}">&gt; {esc(upper)}</text>'
        f'<line x1="{line_x:.0f}" y1="22" x2="900" y2="22" stroke="{ACCENT_GREEN}" stroke-width="2" '
        f'stroke-dasharray="4 6" opacity="0.55" class="dh"/>'
    )
    return svg_wrap(900, 44, body)


def render_project_icon(kind: str, bg: str, a: str, b: str) -> str:
    parts = [f'<rect x="18" y="20" width="60" height="60" fill="{bg}" rx="4"/>']
    if kind == "trackwise":
        # Adaptive brain/radar grid
        coords = [(28, 30, a), (42, 30, b), (56, 30, a),
                  (28, 44, b), (42, 44, a), (56, 44, b),
                  (42, 58, b), (28, 58, a), (56, 58, a)]
        for i, (x, y, c) in enumerate(coords):
            parts.append(f'<rect x="{x}" y="{y}" width="10" height="10" fill="{c}" class="pl" style="animation-delay:{i*0.22:.2f}s"/>')
    elif kind == "pattern":
        # Spaced repetition stepping bars
        bars = [(24, 58, 12, a), (40, 44, 26, b), (56, 30, 40, a)]
        for i, (x, y, h, c) in enumerate(bars):
            parts.append(f'<rect x="{x}" y="{y}" width="12" height="{h}" fill="{c}" class="pl" style="animation-delay:{i*0.35:.2f}s"/>')
    elif kind == "streamdb":
        # Stacked relational DB cylinders
        for i, (y, c) in enumerate([(26, a), (44, b), (62, a)]):
            parts.append(f'<rect x="26" y="{y}" width="44" height="11" fill="{c}" rx="2" class="pl" style="animation-delay:{i*0.3:.2f}s"/>')
            parts.append(f'<rect x="30" y="{y+3}" width="6" height="4" fill="{OBSIDIAN}" opacity="0.5"/>')
    elif kind == "nextbeat":
        # Equalizer / vinyl bars
        eq = [(24, 48, 22, a), (36, 32, 38, b), (48, 42, 28, a), (60, 28, 42, b)]
        for i, (x, y, h, c) in enumerate(eq):
            parts.append(f'<rect x="{x}" y="{y}" width="9" height="{h}" fill="{c}" class="pl" style="animation-delay:{i*0.25:.2f}s"/>')
    elif kind == "leetcommit":
        # Git branch / push icon (centered cleanly in 18..78 x 20..80)
        parts.append(f'<rect x="30" y="28" width="8" height="34" fill="{a}"/>')
        parts.append(f'<rect x="38" y="42" width="20" height="7" fill="{b}"/>')
        parts.append(f'<rect x="54" y="28" width="12" height="12" fill="{a}" class="pl"/>')
        parts.append(f'<rect x="28" y="59" width="12" height="12" fill="{b}"/>')
    elif kind == "chefai":
        # Pixel sparkle / chef flame
        pts = [(42, 28, a), (30, 40, b), (42, 40, a), (54, 40, b), (42, 52, a), (34, 62, b), (50, 62, b)]
        for i, (x, y, c) in enumerate(pts):
            parts.append(f'<rect x="{x}" y="{y}" width="11" height="11" fill="{c}" class="pl" style="animation-delay:{i*0.2:.2f}s"/>')
    return "".join(parts)


def make_card(proj: dict[str, Any], idx: int) -> str:
    delay = f"-{idx * 0.45:.2f}s"
    icon = render_project_icon(proj["icon"], proj["bg_tint"], proj["fg_a"], proj["fg_b"])
    desc_svg = "".join(
        f'<text x="96" y="{54 + i * 16}" font-family="{FONT_MONO}" font-size="11.5" fill="{TEXT_MUTED}">{esc(line)}</text>'
        for i, line in enumerate(proj["desc"])
    )
    lang_x = 420 - len(proj["lang"]) * 7.4
    body = (
        f'<rect x="0" y="0" width="440" height="132" fill="{BG_CARD}" rx="10"/>'
        f'<rect x="1" y="1" width="438" height="130" rx="10" fill="none" stroke="{BORDER}" stroke-width="2"/>'
        f'<g class="fy" style="animation-delay:{delay}">{icon}</g>'
        f'<rect x="30" y="92" width="36" height="3" fill="#000000" class="shd"/>'
        f'<text x="96" y="34" font-family="{FONT_MONO}" font-size="15.5" font-weight="bold" fill="{TEXT_LIGHT}">{esc(proj["title"])}</text>'
        f"{desc_svg}"
        f'<text x="96" y="118" font-family="{FONT_MONO}" font-size="11.5" font-weight="bold" fill="{proj["badge_color"]}">{esc(proj["badge_text"])}</text>'
        f'<rect x="{lang_x - 16:.1f}" y="108" width="10" height="10" fill="{proj["lang_color"]}"/>'
        f'<text x="{lang_x:.1f}" y="117" font-family="{FONT_MONO}" font-size="11.5" fill="{TEXT_MUTED}">{esc(proj["lang"])}</text>'
    )
    return svg_wrap(440, 132, body)


def main() -> None:
    snapshot_path = sys.argv[1] if len(sys.argv) > 1 else None
    data = load_data(snapshot_path)
    stats = compute_stats(data["user"])
    commits = data["commits"]

    ASSETS_DIR.mkdir(parents=True, exist_ok=True)
    avatar_path = ASSETS_DIR / "avatar.jpg"
    avatar_b64 = base64.b64encode(avatar_path.read_bytes()).decode("ascii")

    outputs = {
        "room.svg": make_room(commits, stats["name"]),
        "about.svg": make_about(stats, avatar_b64),
        "city.svg": make_city(stats),
        "header_projects.svg": make_header("Projects"),
        "header_skills.svg": make_header("Skills"),
        "header_connect.svg": make_header("Connect"),
    }
    for i, proj in enumerate(PROJECTS):
        outputs[proj["file"]] = make_card(proj, i)

    for fname, content in outputs.items():
        p = ASSETS_DIR / fname
        p.write_text(content, encoding="utf-8")
        print(f"Wrote {fname} ({len(content):,} bytes)")


if __name__ == "__main__":
    main()
