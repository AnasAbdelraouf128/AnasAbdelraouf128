#!/usr/bin/env python3
"""Self-updating profile telemetry.

Pulls your public GitHub data and renders animated, terminal-style SVG cards into
assets/generated/. Standard library only, so the workflow needs no pip install.

  python scripts/generate.py                  # real data (needs GH_TOKEN, GH_USER)
  python scripts/generate.py --placeholder    # "awaiting first sync" cards
  python scripts/generate.py --fixture f.json # render from a saved data file (for testing)
"""
import argparse
import json
import math
import os
import re
import sys
import time
import urllib.error
import urllib.request
from datetime import date, datetime, timedelta, timezone

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from svglib import (AMBER, CYAN, DIM, GREEN, MUTED, RED, TEXT, T, esc, kt,  # noqa: E402
                    panel, reveal, svg_doc, tw, typed, win)

# Repos shown as cards (order = card order). Edit freely.
FEATURED = ["Bank-System-Queue-System", "RegexToDFAConverter",
            "DEPI-Incident-response-project-", "Portfolio-"]
LEVELS = ["#0d1b2a", "#0e4a63", "#0f7a99", "#00b8d9", "#00e5ff"]
API = "https://api.github.com"


# ----------------------------------------------------------------------------- fetch
def http(method, url, token, body=None):
    last = None
    for attempt in range(4):
        req = urllib.request.Request(url, method=method)
        req.add_header("Accept", "application/vnd.github+json")
        req.add_header("User-Agent", "profile-telemetry")
        if token:
            req.add_header("Authorization", f"Bearer {token}")
        data = None
        if body is not None:
            data = json.dumps(body).encode()
            req.add_header("Content-Type", "application/json")
        try:
            with urllib.request.urlopen(req, data=data, timeout=30) as r:
                return json.loads(r.read().decode())
        except urllib.error.HTTPError as e:
            last = f"HTTP {e.code}: {e.read().decode()[:300]}"
            if e.code in (401, 403, 404, 422) and "rate limit" not in last.lower():
                break
        except Exception as e:  # network hiccup
            last = repr(e)
        time.sleep(2 * (attempt + 1))
    raise RuntimeError(f"{method} {url} failed: {last}")


def gql(query, variables, token):
    out = http("POST", f"{API}/graphql", token, {"query": query, "variables": variables})
    if out.get("errors"):
        raise RuntimeError(f"GraphQL errors: {out['errors']}")
    return out["data"]


PROFILE_Q = """
query($login:String!){
  user(login:$login){
    login name createdAt
    followers{totalCount} following{totalCount}
    pullRequests{totalCount} issues{totalCount}
    starredRepositories{totalCount}
    repositories(privacy:PUBLIC, ownerAffiliations:OWNER, isFork:false, first:100,
                 orderBy:{field:PUSHED_AT, direction:DESC}){
      totalCount
      nodes{
        name description url stargazerCount forkCount pushedAt
        primaryLanguage{name color}
        languages(first:10, orderBy:{field:SIZE, direction:DESC}){edges{size node{name color}}}
      }
    }
    contributionsCollection{
      totalCommitContributions totalPullRequestContributions
      totalIssueContributions totalPullRequestReviewContributions
      restrictedContributionsCount
    }
  }
}"""

CAL_Q = """
query($login:String!,$from:DateTime!,$to:DateTime!){
  user(login:$login){
    contributionsCollection(from:$from, to:$to){
      contributionCalendar{ totalContributions weeks{ contributionDays{ date contributionCount } } }
    }
  }
}"""


def clean(s, fallback=""):
    s = re.sub(r"[^\x20-\x7E -ɏ‐-‧←-↓]", "", s or "").strip()
    return s or fallback


def first_line(s):
    return clean((s or "").strip().split("\n")[0])


def summarize_event(ev, login):
    t, p, repo = ev.get("type", ""), ev.get("payload", {}) or {}, ev.get("repo", {}).get("name", "")
    short = repo.split("/", 1)[1] if repo.startswith(login + "/") else repo
    when = ev.get("created_at", "")
    if t == "PushEvent":
        commits = p.get("commits") or []
        n = p.get("size") or len(commits) or 1
        msg = first_line(commits[-1].get("message")) if commits else ""
        branch = (p.get("ref") or "").replace("refs/heads/", "")
        detail = msg or f"pushed to {branch or 'default branch'}"
        return dict(kind="PUSH", repo=short, when=when, detail=detail, n=n)
    if t == "CreateEvent":
        rt, ref = p.get("ref_type", "ref"), p.get("ref") or ""
        return dict(kind="CREATE", repo=short, when=when, detail=f"created {rt} {ref}".strip(), n=1)
    if t == "PullRequestEvent":
        pr = p.get("pull_request", {})
        action = "merged" if pr.get("merged") else p.get("action", "updated")
        return dict(kind="PR", repo=short, when=when, detail=f"{action} #{p.get('number', '')} {first_line(pr.get('title'))}", n=1)
    if t == "IssuesEvent":
        i = p.get("issue", {})
        return dict(kind="ISSUE", repo=short, when=when, detail=f"{p.get('action', '')} #{i.get('number', '')} {first_line(i.get('title'))}", n=1)
    if t == "IssueCommentEvent":
        return dict(kind="COMMENT", repo=short, when=when, detail=f"commented on #{p.get('issue', {}).get('number', '')}", n=1)
    if t == "WatchEvent":
        return dict(kind="STAR", repo=short, when=when, detail="starred this repository", n=1)
    if t == "ForkEvent":
        return dict(kind="FORK", repo=short, when=when, detail="forked this repository", n=1)
    if t == "ReleaseEvent":
        return dict(kind="RELEASE", repo=short, when=when, detail=f"released {first_line(p.get('release', {}).get('tag_name'))}", n=1)
    if t == "PublicEvent":
        return dict(kind="PUBLIC", repo=short, when=when, detail="made this repository public", n=1)
    return None


def collect(login, token):
    now = datetime.now(timezone.utc)
    u = gql(PROFILE_Q, {"login": login}, token)["user"]
    created = u["createdAt"][:10]
    cc = u["contributionsCollection"]
    repos_raw = u["repositories"]["nodes"]

    # languages by bytes across public, non-fork repos
    langs = {}
    for r in repos_raw:
        for e in r["languages"]["edges"]:
            n = e["node"]
            cur = langs.setdefault(n["name"], {"name": n["name"], "color": n["color"], "size": 0})
            cur["size"] += e["size"]

    repos = [{
        "name": r["name"], "description": r["description"] or "", "url": r["url"],
        "stars": r["stargazerCount"], "forks": r["forkCount"], "pushed": r["pushedAt"],
        "lang": (r["primaryLanguage"] or {}).get("name"), "lang_color": (r["primaryLanguage"] or {}).get("color"),
    } for r in repos_raw]

    # daily contributions, one query per calendar year since the account was created
    days = {}
    for year in range(int(created[:4]), now.year + 1):
        start = max(datetime(year, 1, 1, tzinfo=timezone.utc), datetime.fromisoformat(u["createdAt"].replace("Z", "+00:00")))
        end = min(datetime(year, 12, 31, 23, 59, 59, tzinfo=timezone.utc), now)
        d = gql(CAL_Q, {"login": login, "from": start.isoformat(), "to": end.isoformat()}, token)
        cal = d["user"]["contributionsCollection"]["contributionCalendar"]
        for w in cal["weeks"]:
            for day in w["contributionDays"]:
                days[day["date"]] = day["contributionCount"]

    events = []
    try:
        raw = http("GET", f"{API}/users/{login}/events/public?per_page=50", token)
        for ev in raw:
            s = summarize_event(ev, login)
            if not s:
                continue
            if events and events[-1]["kind"] == s["kind"] == "PUSH" and events[-1]["repo"] == s["repo"]:
                events[-1]["n"] += s["n"]  # merge consecutive pushes to one repo
                continue
            events.append(s)
    except Exception as e:  # activity feed is optional
        print(f"warning: events unavailable: {e}", file=sys.stderr)

    return {
        "now": now.isoformat(),
        "user": {"login": u["login"], "name": u["name"] or u["login"], "created": created,
                 "followers": u["followers"]["totalCount"], "following": u["following"]["totalCount"],
                 "prs": u["pullRequests"]["totalCount"], "issues": u["issues"]["totalCount"],
                 "starred": u["starredRepositories"]["totalCount"],
                 "public_repos": u["repositories"]["totalCount"],
                 "stars": sum(r["stars"] for r in repos)},
        "last_year": {"commits": cc["totalCommitContributions"], "prs": cc["totalPullRequestContributions"],
                      "issues": cc["totalIssueContributions"], "reviews": cc["totalPullRequestReviewContributions"],
                      "private": cc["restrictedContributionsCount"]},
        "days": days, "langs": sorted(langs.values(), key=lambda x: -x["size"]),
        "repos": repos, "events": events[:8],
    }


# ----------------------------------------------------------------------------- helpers
def fmt(n):
    n = int(n)
    return f"{n/1000:.1f}k" if n >= 10000 else f"{n:,}"


def fit(s, n):
    s = clean(s)
    return s if len(s) <= n else s[: n - 1].rstrip() + "…"


def ago(iso, now):
    try:
        d = now - datetime.fromisoformat(iso.replace("Z", "+00:00"))
    except Exception:
        return "-"
    s = int(d.total_seconds())
    if s < 3600:
        return f"{max(s // 60, 1)}m ago"
    if s < 86400:
        return f"{s // 3600}h ago"
    if s < 86400 * 30:
        return f"{s // 86400}d ago"
    if s < 86400 * 365:
        return f"{s // (86400 * 30)}mo ago"
    return f"{s // (86400 * 365)}y ago"


def visible(hexcol, default=CYAN):
    """Lift very dark language colours so they stay readable on the dark panel."""
    if not hexcol or not re.fullmatch(r"#[0-9a-fA-F]{6}", hexcol):
        return default
    r, g, b = (int(hexcol[i:i + 2], 16) for i in (1, 3, 5))
    lum = 0.2126 * r + 0.7152 * g + 0.0722 * b
    if lum < 70:
        k = (70 - lum) / (255 - lum)
        r, g, b = (int(c + (255 - c) * k) for c in (r, g, b))
    return f"#{r:02x}{g:02x}{b:02x}"


def star_icon(x, y, col):
    pts = []
    for k in range(10):
        r = 6.5 if k % 2 == 0 else 2.8
        a = math.radians(-90 + k * 36)
        pts.append(f"{x + r * math.cos(a):.1f},{y + r * math.sin(a):.1f}")
    return f'<polygon points="{" ".join(pts)}" fill="{col}"/>'


def fork_icon(x, y, col):
    return (f'<g fill="none" stroke="{col}" stroke-width="1.6" stroke-linecap="round">'
            f'<circle cx="{x-4}" cy="{y-6}" r="2"/><circle cx="{x+4}" cy="{y-6}" r="2"/><circle cx="{x}" cy="{y+5}" r="2"/>'
            f'<path d="M{x-4} {y-4}V{y-1}Q{x-4} {y+1} {x} {y+1}Q{x+4} {y+1} {x+4} {y-1}V{y-4}M{x} {y+1}V{y+3}"/></g>')


def window(w, h, title, rx=12):
    b = panel(w, h, rx, grid=False)
    b += (f'<rect x="1" y="1" width="{w-2}" height="34" rx="{rx-1}" fill="#0b1424"/>'
          f'<rect x="1" y="24" width="{w-2}" height="11" fill="#0b1424"/>')
    for i, c in enumerate(("#ff5f57", "#febc2e", "#28c840")):
        b += f'<circle cx="{22 + i * 18}" cy="18" r="5.5" fill="{c}"/>'
    b += T(w / 2, 22, title, 12, MUTED, anchor="middle")
    b += f'<rect x="1" y="35" width="{w-2}" height="1" fill="{DIM}"/>'
    return b


def prompt(x, y, cmd, t0, tt, off, loop, size=14):
    return (T(x, y, "$", size, GREEN, weight=700)
            + typed(x + size * 1.3, y, cmd, size, "#ffffff", t0, tt, off, loop, hold=0.4))


def grow(x, y, w, h, fill, t_on, dur, off, loop, rx=2, extra=""):
    off = min(off, loop - 0.4)
    kts = [0, t_on / loop, (t_on + dur) / loop, off / loop, (off + 0.3) / loop, 1]
    vals = [0, 0, w, w, 0, 0]
    return (f'<rect x="{x:.1f}" y="{y:.1f}" width="{w:.1f}" height="{h}" rx="{rx}" fill="{fill}" {extra}>'
            f'<animate attributeName="width" dur="{loop}s" repeatCount="indefinite" keyTimes="{kt(kts)}" '
            f'values="{";".join(f"{v:.1f}" for v in vals)}"/></rect>')


def stamp(w, h, now):
    return T(w - 20, h - 12, f"synced {now.strftime('%Y-%m-%d %H:%M')} UTC", 10, "#3f5875", anchor="end")


# ----------------------------------------------------------------------------- cards
def card_stats(d, now):
    W, H, LOOP = 490, 312, 14.0
    OFF = LOOP - 0.8
    u, ly = d["user"], d["last_year"]
    rows = [("commits · 1y", ly["commits"]), ("pull requests", u["prs"]), ("issues", u["issues"]),
            ("code reviews", ly["reviews"]), ("public repos", u["public_repos"]),
            ("stars earned", u["stars"]), ("followers", u["followers"])]
    b = window(W, H, "threat-intel-report")
    b += prompt(24, 64, f"gh stats --user {fit(u['login'], 24)}", 0.3, 1.4, OFF, LOOP)
    for i, (label, val) in enumerate(rows):
        y = 100 + i * 28
        t_on = 1.9 + i * 0.35
        frac = min(1.0, math.log10(1 + val) / 3.0)
        g = (T(24, y, label, 14, "#00b8d9") + T(W - 24, y, fmt(val), 15, "#ffffff", anchor="end", weight=700)
             + f'<rect x="24" y="{y+8}" width="{W-48}" height="3" rx="1.5" fill="#0d1d30"/>')
        b += reveal(g, t_on, OFF, LOOP, 0.25, slide=-10)
        b += grow(24, y + 8, max((W - 48) * frac, 3 if val else 0), 3, GREEN if i % 2 == 0 else CYAN, t_on + 0.1, 0.9, OFF, LOOP, rx=1.5)
    b += stamp(W, H, now)
    return svg_doc(W, H, b, "", "", f"GitHub stats for {u['login']}")


def card_langs(d, now):
    W, H, LOOP = 490, 312, 14.0
    OFF = LOOP - 0.8
    langs = [l for l in d["langs"] if l["size"] > 0]
    total = sum(l["size"] for l in langs) or 1
    top = langs[:6]
    rest = total - sum(l["size"] for l in top)
    items = [(l["name"], l["size"], visible(l["color"])) for l in top]
    if rest > 0:
        items.append(("Other", rest, "#5b6b82"))
    b = window(W, H, "attack-surface")
    b += prompt(24, 64, "cloc ~/repos --by-lang", 0.3, 1.2, OFF, LOOP)
    bx, bw, by = 24, W - 48, 84
    b += f'<rect x="{bx}" y="{by}" width="{bw}" height="14" rx="7" fill="#0d1d30"/>'
    x = bx
    for i, (name, size, col) in enumerate(items):
        w = bw * size / total
        if w >= 1:
            b += grow(x, by, max(w - 1.5, 1), 14, col, 1.6 + i * 0.25, 0.7, OFF, LOOP, rx=3)
        x += w
    if not items:
        b += T(24, 140, "no language data yet", 14, MUTED)
    for i, (name, size, col) in enumerate(items):
        y = 130 + i * 24
        pct = 100 * size / total
        g = (f'<circle cx="31" cy="{y-5}" r="5" fill="{col}"/>' + T(46, y, fit(name, 16), 14, "#e8f1fb")
             + f'<rect x="200" y="{y-9}" width="200" height="6" rx="3" fill="#0d1d30"/>'
             + T(W - 24, y, f"{pct:.1f}%", 14, col, anchor="end", weight=700))
        b += reveal(g, 2.2 + i * 0.3, OFF, LOOP, 0.25, slide=-10)
        b += grow(200, y - 9, max(200 * pct / 100, 3), 6, col, 2.3 + i * 0.3, 0.8, OFF, LOOP, rx=3)
    b += stamp(W, H, now)
    return svg_doc(W, H, b, "", "", "Most used languages")


def streaks(days, today):
    if not days:
        return 0, None, 0, None, 0
    first = date.fromisoformat(min(days))
    longest = run = 0
    l_rng = r_start = None
    d = first
    total = sum(days.values())
    while d <= today:
        if days.get(d.isoformat(), 0) > 0:
            if run == 0:
                r_start = d
            run += 1
            if run > longest:
                longest, l_rng = run, (r_start, d)
        else:
            run = 0
        d += timedelta(days=1)
    cur, d = 0, today
    if days.get(d.isoformat(), 0) == 0:
        d -= timedelta(days=1)  # today isn't over yet
    end = d
    while days.get(d.isoformat(), 0) > 0:
        cur += 1
        d -= timedelta(days=1)
    c_rng = (d + timedelta(days=1), end) if cur else None
    return cur, c_rng, longest, l_rng, total


def rng(r, today):
    if not r:
        return "-"
    a, b = r
    f = lambda x: f"{x.strftime('%b')} {x.day}" + (f", {x.year}" if x.year != today.year else "")  # noqa: E731
    return f(a) if a == b else f"{f(a)} - {f(b)}"


def card_streak(d, now):
    W, H, LOOP = 1000, 200, 12.0
    OFF = LOOP - 0.8
    today = now.date()
    cur, c_rng, longest, l_rng, total = streaks({k: v for k, v in d["days"].items()}, today)
    first = min(d["days"]) if d["days"] else today.isoformat()
    try:
        first_d = date.fromisoformat(first)
        since = f"{first_d.strftime('%b')} {first_d.day}, {first_d.year}"
    except Exception:
        since = "-"
    cols = [("TOTAL CONTRIBUTIONS", total, f"{since} - present", CYAN, 1.0),
            ("CURRENT STREAK", cur, rng(c_rng, today), RED, min(1.0, cur / longest) if longest else 0),
            ("LONGEST STREAK", longest, rng(l_rng, today), AMBER, 1.0)]
    b = panel(W, H, 14)
    b += T(28, 34, "STREAK TELEMETRY", 13, CYAN, weight=700) + T(972, 34, "// contribution history", 11.5, MUTED, anchor="end")
    R, circ = 40, 2 * math.pi * 40
    for i, (label, val, sub, col, frac) in enumerate(cols):
        cx = 170 + i * 330
        if i:
            b += f'<rect x="{cx-165}" y="56" width="1" height="124" fill="{DIM}"/>'
        s = 38 if len(fmt(val)) <= 3 else 28 if len(fmt(val)) <= 5 else 22
        off0, off1 = circ, circ * (1 - frac)
        b += (f'<circle cx="{cx}" cy="100" r="{R}" fill="none" stroke="#0d1d30" stroke-width="6"/>'
              f'<circle cx="{cx}" cy="100" r="{R}" fill="none" stroke="{col}" stroke-width="6" stroke-linecap="round" '
              f'stroke-dasharray="{circ:.1f}" stroke-dashoffset="{off1:.1f}" transform="rotate(-90 {cx} 100)" filter="url(#glow)">'
              f'<animate attributeName="stroke-dashoffset" dur="{LOOP}s" repeatCount="indefinite" '
              f'keyTimes="{kt([0, 0.3/LOOP, 2.0/LOOP, OFF/LOOP, 1])}" values="{off0:.1f};{off0:.1f};{off1:.1f};{off1:.1f};{off0:.1f}"/></circle>')
        b += reveal(T(cx, 100 + s * 0.35, fmt(val), s, "#ffffff", anchor="middle", weight=800), 0.4 + i * 0.25, OFF, LOOP, 0.4)
        b += T(cx, 164, label, 12, col, anchor="middle", weight=700) + T(cx, 183, sub, 11.5, MUTED, anchor="middle")
    return svg_doc(W, H, b, "", "", "Contribution streaks")


def card_heatmap(d, now):
    W, H = 1000, 232
    today = now.date()
    start = today - timedelta(days=364)
    start -= timedelta(days=(start.weekday() + 1) % 7)  # back to Sunday
    cell, pitch, gx, gy = 14, 17, 52, 72
    days = d["days"]
    window_days = [(start + timedelta(days=i)) for i in range((today - start).days + 1)]
    counts = [days.get(x.isoformat(), 0) for x in window_days]
    year_total = sum(days.get((today - timedelta(days=i)).isoformat(), 0) for i in range(365))
    mx = max(counts) if counts and max(counts) > 0 else 1
    b = panel(W, H, 14)
    b += T(28, 34, "COMMIT HEATMAP", 13, CYAN, weight=700)
    b += T(972, 34, f"{fmt(year_total)} contributions in the last year", 12, "#e8f1fb", anchor="end")
    last_m, last_col = None, -9
    for i, x in enumerate(window_days):
        col, row = i // 7, (x.weekday() + 1) % 7
        if row == 0 and x.month != last_m and col - last_col >= 3:
            b += T(gx + col * pitch, 62, x.strftime("%b"), 11, MUTED)
            last_m, last_col = x.month, col
    for row, lab in ((1, "Mon"), (3, "Wed"), (5, "Fri")):
        b += T(24, gy + row * pitch + 11, lab, 10.5, MUTED)
    cells = ""
    for i, x in enumerate(window_days):
        col, row = i // 7, (x.weekday() + 1) % 7
        c = counts[i]
        lvl = 0 if c == 0 else min(4, math.ceil(4 * c / mx))
        cls = "c" + (" hot" if lvl == 4 else "")
        cells += (f'<rect class="{cls}" x="{gx + col * pitch}" y="{gy + row * pitch}" width="{cell}" height="{cell}" rx="3" '
                  f'fill="{LEVELS[lvl]}" style="animation-delay:{col * 0.05:.2f}s"><title>{c} on {x.isoformat()}</title></rect>')
    b += cells
    gw = (window_days and ((len(window_days) - 1) // 7 + 1) * pitch) or 0
    b += (f'<rect class="sweep" x="{gx}" y="{gy-6}" width="26" height="{7*pitch+8}" fill="url(#sw)"/>')
    more_w = tw("more", 10.5)
    sq0 = 972 - more_w - 8 - 5 * 17 + 3
    b += T(972, 216, "more", 10.5, MUTED, anchor="end")
    for i, col in enumerate(LEVELS):
        b += f'<rect x="{sq0 + i * 17:.1f}" y="205" width="{cell}" height="{cell}" rx="3" fill="{col}"/>'
    b += T(sq0 - 8, 216, "less", 10.5, MUTED, anchor="end")
    b += T(28, H - 12, f"synced {now.strftime('%Y-%m-%d %H:%M')} UTC", 10, "#3f5875")
    css = ("@keyframes pop{0%{opacity:0}5%{opacity:1}90%{opacity:1}100%{opacity:0}}"
           ".c{animation:pop 12s ease-out infinite both}"
           "@keyframes glowp{0%,100%{filter:brightness(1)}50%{filter:brightness(1.7)}}"
           ".hot{animation:pop 12s ease-out infinite both,glowp 2.6s ease-in-out infinite}"
           f"@keyframes sweep{{from{{transform:translateX(-30px)}}to{{transform:translateX({gw + 30}px)}}}}"
           ".sweep{animation:sweep 6s linear infinite}")
    defs = (f'<linearGradient id="sw" x1="0" x2="1"><stop offset="0" stop-color="{CYAN}" stop-opacity="0"/>'
            f'<stop offset=".5" stop-color="{CYAN}" stop-opacity=".30"/><stop offset="1" stop-color="{CYAN}" stop-opacity="0"/></linearGradient>')
    return svg_doc(W, H, b, css, defs, f"Contribution heatmap, {year_total} contributions in the last year")


KIND_COL = {"PUSH": CYAN, "CREATE": GREEN, "PR": AMBER, "ISSUE": RED, "COMMENT": MUTED,
            "STAR": AMBER, "FORK": CYAN, "RELEASE": GREEN, "PUBLIC": GREEN}


def card_activity(d, now):
    ev = d["events"][:8]
    LOOP = 14.0
    OFF = LOOP - 0.8
    n = max(len(ev), 1)
    W, H = 1000, 134 + n * 30
    b = window(W, H, "tail -f ~/activity.log")
    b += prompt(28, 66, "tail -n 8 -f ~/activity.log", 0.3, 1.6, OFF, LOOP)
    if not ev:
        b += reveal(T(28, 104, "no public activity in the recent feed", 14, MUTED), 2.0, OFF, LOOP, 0.3)
    for i, e in enumerate(ev):
        y = 104 + i * 30
        col = KIND_COL.get(e["kind"], CYAN)
        label = e["kind"] + (f" x{e['n']}" if e["kind"] == "PUSH" and e["n"] > 1 else "")
        g = (T(28, y, ago(e["when"], now).ljust(8), 13, MUTED)
             + f'<rect x="124" y="{y-14}" width="84" height="20" rx="10" fill="{col}" fill-opacity=".12" stroke="{col}" stroke-opacity=".55"/>'
             + T(166, y, label, 11, col, anchor="middle", weight=700)
             + T(224, y, fit(e["repo"], 26), 14, "#e8f1fb", weight=700)
             + T(224 + 27 * 8.4, y, fit(e["detail"], 56), 13, "#9fb3c8"))
        b += reveal(g, 2.2 + i * 0.4, OFF, LOOP, 0.3, slide=-14)
    ty = 104 + len(ev) * 30
    cur = (T(28, ty, "$", 14, GREEN, weight=700) + f'<rect class="blink" x="48" y="{ty-13}" width="9" height="17" fill="{CYAN}"/>')
    b += reveal(cur, 2.2 + len(ev) * 0.4, OFF, LOOP, 0.3)
    b += stamp(W, H, now)
    return svg_doc(W, H, b, "", "", "Recent public GitHub activity")


def wrap(s, width, lines):
    words, out, cur = clean(s).split(), [], ""
    for w in words:
        if len(cur) + len(w) + (1 if cur else 0) <= width:
            cur = f"{cur} {w}".strip()
        else:
            out.append(cur)
            cur = w
    if cur:
        out.append(cur)
    if len(out) > lines:
        out = out[:lines]
        out[-1] = fit(out[-1] + "…", width)
    return out


def card_repo(r, idx, now):
    W, H, LOOP = 490, 156, 12.0
    b = panel(W, H, 12, grid=True)
    b += (f'<rect x="1" y="1" width="{W-2}" height="34" rx="11" fill="#0b1424"/><rect x="1" y="24" width="{W-2}" height="11" fill="#0b1424"/>'
          f'<rect x="1" y="35" width="{W-2}" height="1" fill="{DIM}"/>')
    b += f'<polygon points="18,16 18,28 27,22" fill="{CYAN}"/>' + T(36, 24, fit(r["name"], 40), 14, "#ffffff", weight=700)
    b += T(W - 18, 24, "public", 11, MUTED, anchor="end")
    desc = wrap(r["description"], 54, 2) if r["description"] else []
    if desc:
        for i, line in enumerate(desc):
            b += T(18, 62 + i * 20, line, 13, "#b8c9dc")
    else:
        b += T(18, 62, "// no description yet", 13, "#4f6683")
    col = visible(r.get("lang_color"))
    y = 128
    if r.get("lang"):
        b += f'<circle cx="24" cy="{y-5}" r="5" fill="{col}"/>' + T(36, y, fit(r["lang"], 14), 12.5, "#e8f1fb")
    x = 36 + (len(fit(r["lang"] or "", 14)) * 7.5 if r.get("lang") else -20) + 22
    b += (star_icon(x + 6, y - 4, AMBER) + T(x + 18, y, str(r["stars"]), 12.5, "#e8f1fb")
          + fork_icon(x + 62, y - 4, CYAN) + T(x + 74, y, str(r["forks"]), 12.5, "#e8f1fb"))
    b += T(W - 18, y, f"pushed {ago(r['pushed'], now)}", 11.5, MUTED, anchor="end")
    perim = 2 * (W + H)
    b += (f'<rect x="1" y="1" width="{W-2}" height="{H-2}" rx="12" fill="none" stroke="{CYAN}" stroke-width="2" '
          f'pathLength="1000" stroke-dasharray="60 940" filter="url(#glow)" opacity=".9">'
          f'<animate attributeName="stroke-dashoffset" from="0" to="-1000" dur="{LOOP}s" begin="{idx * 1.5}s" repeatCount="indefinite"/></rect>')
    return svg_doc(W, H, b, "", "", f"Repository {r['name']}")


# ----------------------------------------------------------------------------- placeholders
def placeholder(w, h, title, sub="syncing with GitHub · this panel refreshes itself"):
    b = panel(w, h, 12)
    b += T(w / 2, h / 2 - 8, title, 14, CYAN, anchor="middle", weight=700)
    b += T(w / 2, h / 2 + 14, sub, 11.5, MUTED, anchor="middle")
    bw = min(220, w - 80)
    x0 = (w - bw) / 2
    y0 = h / 2 + 30
    b += (f'<rect x="{x0:.1f}" y="{y0:.1f}" width="{bw}" height="3" rx="1.5" fill="#0d1d30"/>'
          f'<rect y="{y0:.1f}" width="{bw*0.3:.1f}" height="3" rx="1.5" fill="{CYAN}" filter="url(#glow)"><animate attributeName="x" '
          f'values="{x0:.1f};{x0 + bw*0.7:.1f};{x0:.1f}" dur="2.4s" repeatCount="indefinite"/></rect>')
    return svg_doc(w, h, b, "", "", title)


def write(out, name, svg):
    with open(os.path.join(out, name), "w", encoding="utf-8") as f:
        f.write(svg)
    print(f"  {name:20s}{len(svg) / 1024:6.1f} KB")


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("--out", default="assets/generated")
    ap.add_argument("--fixture")
    ap.add_argument("--placeholder", action="store_true")
    ap.add_argument("--dump", help="also save the collected data to this json file")
    a = ap.parse_args()
    os.makedirs(a.out, exist_ok=True)

    if a.placeholder:
        for name, w, h, t in (("stats.svg", 490, 312, "THREAT INTEL REPORT"), ("langs.svg", 490, 312, "ATTACK SURFACE"),
                              ("streak.svg", 1000, 200, "STREAK TELEMETRY"), ("heatmap.svg", 1000, 232, "COMMIT HEATMAP"),
                              ("activity.svg", 1000, 180, "ACTIVITY LOG"), ("snake.svg", 880, 192, "KILL-CHAIN SNAKE"),
                              ("snake-dark.svg", 880, 192, "KILL-CHAIN SNAKE")):
            write(a.out, name, placeholder(w, h, t + " · AWAITING FIRST SYNC"))
        for i, name in enumerate(FEATURED, 1):
            write(a.out, f"repo-{i}.svg", placeholder(490, 156, fit(name, 38)))
        return 0

    if a.fixture:
        d = json.load(open(a.fixture))
    else:
        login, token = os.environ.get("GH_USER"), os.environ.get("GH_TOKEN")
        if not login or not token:
            print("GH_USER and GH_TOKEN are required (or use --fixture / --placeholder)", file=sys.stderr)
            return 2
        d = collect(login, token)
    if a.dump:
        json.dump(d, open(a.dump, "w"), indent=1)

    now = datetime.fromisoformat(d["now"])
    write(a.out, "stats.svg", card_stats(d, now))
    write(a.out, "langs.svg", card_langs(d, now))
    write(a.out, "streak.svg", card_streak(d, now))
    write(a.out, "heatmap.svg", card_heatmap(d, now))
    write(a.out, "activity.svg", card_activity(d, now))
    by_name = {r["name"]: r for r in d["repos"]}
    for i, name in enumerate(FEATURED, 1):
        r = by_name.get(name)
        if not r:
            print(f"  warning: featured repo '{name}' not found among public repos", file=sys.stderr)
            continue
        write(a.out, f"repo-{i}.svg", card_repo(r, i, now))
    return 0


if __name__ == "__main__":
    sys.exit(main())
