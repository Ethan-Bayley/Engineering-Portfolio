"""Build the FTC portfolio for 11143 Barker Yellowbacks (2026-27, BIOBUZZ): the cover plus up to 15 pages.

    python project/outputs/portfolio/build_portfolio.py "what changed"      # saves portfolio_vNN.pptx
    python project/outputs/portfolio/build_portfolio.py --draft x.pptx
    python general/tools/export_pdf.py project/outputs/portfolio/portfolio_vNN.pptx --render project/outputs/renders/vNN
    python general/tools/hand_in_check.py --deliverable portfolio --max-pages 16 --max-mb 15 --min-pt 10

Look: project/design/PORTFOLIO_STYLE.md (the team's cover, colours tightened). FTC A201: cover (team number; not
judged) + at most 15 pages, nothing under 10 pt, first names and last initials only, work since 1 January 2026.
Text drafted from the team's logs, meeting notes and answers (project/logs/, NEXT_STEPS.md, QUESTIONS.md) and the code report (Pinkbacks branch
Isaac, doc/isaac-integration.md); AI credit endnote on page 15 (A201). Results are the team's own (reported 2026-11-11); anything not measured on the robot is a
<RESULT: ...> or <...> placeholder, which the hand-in check fails on until the team fills it. Drawings: the team's
own, recoloured, in assets/cad/linework_page/. Page plan: project/brief/PAGE_PLAN.md.
"""
import sys
from pathlib import Path

ROOT = next(p for p in Path(__file__).resolve().parents if (p / "general" / "design").is_dir())
sys.path.insert(0, str(ROOT / "project" / "design"))
from portfolio_style import (FILL, FILL_TEXT, G, HAND, KEY, LABEL, LINE, MUTED, SMALL, STROKE, THEME,  # noqa: E402
                             SOFT, Portfolio, Rect, _straight, bar, curved_arrow, lines, polygon, pill, pill_width,
                             stripes, text_height, width, write)
from design_system import _picture, _shape  # noqa: E402
from pptx.enum.shapes import MSO_SHAPE  # noqa: E402
from pptx.enum.text import MSO_ANCHOR, PP_ALIGN  # noqa: E402

A = ROOT / "project" / "assets"
# team's line drawings recoloured to the page: white lines on dark, or dark lines on a light theme
LW = A / "cad" / ("linework_page" if THEME == "dark" else "linework_light")
ROBOT_A = A / "cad" / "screenshots" / "robot" / "robot_iso_v2.png"   # robot with the counter roller shooter (2026-11-29)
ROBOT_B = A / "cad" / "screenshots" / "robot" / "robot_side_v2.png"
DELIVERABLE = "portfolio"
NAME = DELIVERABLE if THEME == "paper" else f"portfolio_{THEME}"    # PORTFOLIO_THEME=dark|band saves its own versions
TEAM, TEAM_NAME = "11143", "Barker Yellowbacks"


def trimmed(path):
    """A copy of a see-through drawing cut to what is drawn (no empty margin), so it can be placed larger.
    Saved beside the original as <name>_trim.png and remade when the original is newer."""
    from PIL import Image
    out = path.with_name(path.stem + "_trim.png")
    if not out.exists() or out.stat().st_mtime < path.stat().st_mtime:
        im = Image.open(path)
        box = im.split()[3].getbbox() if im.mode == "RGBA" else im.getbbox()
        im.crop(box).save(out, optimize=True)
    return out


def cover(doc):
    """The user's cover (2026-11-05) with one yellow instead of gold and cream; no FIRST logo yet (add the official
    file if the team wants it, following FIRST's logo rules)."""
    p = doc.cover()
    s = p.slide
    a = p.area
    # banner: two lines of dark caps on yellow, slanted right end, hazard stripes under it
    by, bh = a.y + 1.2 * G, 64
    bw = width("ENGINEERING", 24, True) + 3.5 * G
    polygon(s, [(14, by), (14 + bw + 30, by), (14 + bw, by + bh), (14, by + bh)])
    write(s, Rect(a.x, by + 4, bw, bh - 8), [{"text": "ENGINEERING", "size": 24, "bold": True, "colour": FILL_TEXT, "after": 0},
                                              {"text": "PORTFOLIO", "size": 24, "bold": True, "colour": FILL_TEXT,
                                               "after": 0}],
          anchor=MSO_ANCHOR.MIDDLE, sizes=p.sizes)
    stripes(s, 14 + bw + 1.2 * G, by + bh + 0.6 * G, 22, n=5)
    # pill and team name
    py = by + bh + 4.4 * G
    text = "FTC - FIRST Tech Challenge"
    pill(s, Rect(a.x, py, pill_width(text, 11), 22), text, 11, filled=False, sizes=p.sizes)
    if THEME == "dark":
        write(s, Rect(a.x, py + 30, a.w, 40), ["BARKER **YELLOWBACKS**"], 30, bold=True, sizes=p.sizes)
    else:                                       # yellow text cannot be read on a light page: the name sits in a band
        w0 = width("BARKER ", 30, True)
        _shape(s, MSO_SHAPE.RECTANGLE, Rect(a.x + w0 - 5, py + 30, width("YELLOWBACKS", 30, True) + 10, 40), FILL)
        write(s, Rect(a.x, py + 30, w0, 40), ["BARKER"], 30, bold=True, anchor=MSO_ANCHOR.MIDDLE, sizes=p.sizes)
        write(s, Rect(a.x + w0, py + 30, a.w - w0, 40), [{"text": "YELLOWBACKS", "colour": FILL_TEXT}], 30, bold=True,
              anchor=MSO_ANCHOR.MIDDLE, sizes=p.sizes)
    # robot line art, team number box on the right
    ry = py + 80
    rh = 330                                   # down to just above the bottom drawing (user, 2026-11-10: fill the space)
    nb = Rect(a.r - 64, ry, 64, rh)
    _shape(s, MSO_SHAPE.RECTANGLE, nb, None, MUTED, 2)
    write(s, Rect(nb.x + nb.w / 2 - nb.h / 2, nb.y + nb.h / 2 - nb.w / 2, nb.h, nb.w),
          [{"text": TEAM, "size": 54, "bold": True, "colour": MUTED, "align": PP_ALIGN.CENTER, "after": 0}],
          anchor=MSO_ANCHOR.MIDDLE, rotation=90, sizes=p.sizes)
    bar(s, nb.x - 0.8 * G - 5, nb.y + 0.15 * nb.h, nb.h * 0.7, 5)
    _picture(s, trimmed(ROBOT_A), Rect(a.x, ry, nb.x - a.x - 2 * G, rh), "Line drawing of our robot", "left")
    # season block bottom-left, second drawing bottom-right
    yb = a.b - 150
    bar(s, a.x, yb + 0.6 * G, 92, 4)
    write(s, Rect(a.x + 1.4 * G, yb - 20, 200, 135), [{"text": "2026-2027", "size": 22, "bold": True, "after": 2},
                                                  {"text": "Sydney", "size": 20, "after": 0},
                                                  {"text": "Australia", "size": 20, "after": 4},
                                                  {"text": "Barker College", "size": 11, "colour": MUTED, "after": 0},
                                                  {"text": "Supported by Barker Robotics", "size": 11, "colour": MUTED,
                                                   "after": 0}], sizes=p.sizes)
    _picture(s, ROBOT_B, Rect(a.x + 0.35 * a.w, a.b - 245, 0.65 * a.w, 245), "Second line drawing of our robot",
             "right")
    return p


# The endnote was removed for the working draft (2026-11-29) and put back for nationals (2026-12-01): rule A201 says
# AI help must be credited in the submitted portfolio.
ENDNOTE = ("Endnote: we drafted and laid out this portfolio with help from an AI assistant. All results, photos, CAD, "
           "code and decisions are our own, and we checked every page.")
SW, SH, OD, TU, TR, RB = (LW / k for k in ("swerve", "shooter", "odometry", "turret", "transition", "robot"))
SS = A / "cad" / "screenshots"          # shaded or Onshape-exported views that are not recoloured line art
PHOTOS = A / "photos" / "ready"                    # team photos, prepared with general/tools/photo_prep.py
SHL = A / "cad" / "linework_light" / "shooter" / "shooter_exploded_iso_lines.png"   # user's own line drawing, 2026-11-11
SHOTS = A / "cad" / "screenshots_page" / "shooter"     # shaded Onshape views with the background taken out


# ---------------------------------------------------------------- helpers
EQ = A / "diagrams" / "equations"       # control equations as pictures (project/src/control_equations.py)
LOGS = A / "screenshots" / "logs"       # AdvantageScope screenshots of the team's own logs (user, 2026-11-29)


def eq(p, x, y, name, max_w, align="left"):
    """Place equation picture `name` at its natural size (600 dpi -> pt), shrunk to max_w if needed. Returns its rect."""
    from PIL import Image
    path = EQ / f"{name}.png"
    iw, ih = Image.open(path).size
    w, h = iw * 72 / 600, ih * 72 / 600
    if w > max_w:
        w, h = max_w, h * max_w / w
    x0 = x + (max_w - w) / 2 if align == "center" else x
    return _picture(p.slide, path, Rect(x0, y, w, h), f"Equation: {name.replace('_', ' ')}")


def callout(box, img, fx, fy, title, note, lx, ly, w=118, bend=0.2):
    """Greybacks-style annotation: a handwritten label with a short note under it and a curved arrow to the part.
    (fx, fy) is the point on the picture and (lx, ly) the label centre, both as fractions of the picture."""
    p = box.page
    px, py = img.x + fx * img.w, img.y + fy * img.h
    cx, cy = img.x + lx * img.w, img.y + ly * img.h
    th = lines(title, LABEL, w, True, HAND) * LABEL * 1.05
    nh = text_height([note], SMALL, w, after=0) if note else 0
    lab = Rect(cx - w / 2, cy - (th + nh) / 2, w, th + nh)
    edge = box.rect.inset(1)
    if lab.x < edge.x or lab.r > edge.r or lab.y < edge.y or lab.b > edge.b:
        p.problems.append(f"callout {title!r} goes outside its box")
    box.write(Rect(lab.x, lab.y, w, th), [{"text": title, "size": LABEL, "font": HAND, "colour": KEY, "bold": True,
                                           "after": 0, "align": PP_ALIGN.CENTER}], anchor=MSO_ANCHOR.MIDDLE)
    if note:
        box.write(Rect(lab.x, lab.y + th, w, nh), [{"text": note, "size": SMALL, "colour": MUTED, "after": 0,
                                                    "align": PP_ALIGN.CENTER}])
    if lab.x <= px <= lab.r:
        sx, sy = cx, (lab.b + 2 if py > lab.b else lab.y - 2)
    else:
        sx, sy = (lab.x - 2 if px < lab.x else lab.r + 2), lab.y + th / 2
    curved_arrow(p.slide, sx, sy, px, py, bend=bend if fx >= lx else -bend)


def step_rows(box, r, steps, label_w=150, gap=None):
    """Numbered maths steps: [(pill text, one-line words, [equation names])], pill and words on the left, the
    equations on the right, a thin rule between steps. Returns the bottom y."""
    gap = 0.55 * G if gap is None else gap
    from PIL import Image
    y = r.y
    for k, (name, words, eqs) in enumerate(steps):
        ph = SMALL * 1.9
        wh = text_height([words], SMALL, label_w, after=0)
        eh = sum(Image.open(EQ / f"{e}.png").size[1] * 72 / 600 for e in eqs) + 0.3 * G * (len(eqs) - 1)
        h = max(ph + 0.25 * G + wh, eh)
        pill(box.page.slide, Rect(r.x, y, min(label_w, pill_width(name)), ph), name, filled=False,
             sizes=box.page.sizes)
        box.write(Rect(r.x, y + ph + 0.25 * G, label_w, wh), [{"text": words, "size": SMALL, "after": 0}])
        ey = y + (h - eh) / 2
        for e in eqs:
            ey = eq(box.page, r.x + label_w + G, ey, e, r.w - label_w - G).b + 0.3 * G
        y += h
        if k < len(steps) - 1:
            from portfolio_style import _straight
            _straight(box.page.slide, r.x, y + gap / 2, r.r, y + gap / 2, LINE, 0.5)
            y += gap
    if y > r.b + 1:
        box.page.problems.append(f"maths steps need {y - r.y:.0f} pt but have {r.h:.0f} pt")
    return y


def stats(p, r, items):
    """A row of filled tiles: [(big number or word, what it means)]. Only numbers and words the team has given."""
    for c, (num, label) in zip(p.cols(r, *[1] * len(items)), items):
        _shape(p.slide, MSO_SHAPE.RECTANGLE, c, FILL, None, 0)
        write(p.slide, c.inset(0.4 * G, 0.2 * G), [
            {"text": num, "size": 16, "bold": True, "colour": FILL_TEXT, "align": PP_ALIGN.CENTER, "after": 1},
            {"text": label, "size": 10, "colour": FILL_TEXT, "align": PP_ALIGN.CENTER, "after": 0}],
            anchor=MSO_ANCHOR.MIDDLE, sizes=p.sizes)


# ---------------------------------------------------------------- 1-5: team, season, outreach, process, strategy
def choices(p, rect, rows, col_weights=(0.75, 1.1, 0.95, 2.8)):
    """'Choices we compared' (user, 2026-11-11): what we chose, what we chose it over and why. Only options the team has
    told us about are filled in; <...> marks what the team still has to tell us."""
    c = p.box(rect, "Choices we compared")
    c.table(c.content, [["Choice", "We chose", "Instead of", "Why"]] + rows, col_weights=list(col_weights))
    return c


def needs(p, rect, text):
    """'What it needs to do' at the top of each subsystem page (user, 2026-11-28)."""
    n = p.box(rect, "What it needs to do", accent=True)
    n.text(n.content, [text])
    return n


def subteam_cols(r):
    """The 3 subteam columns on page 1, shared by the leads band so every column lines up (user, 2026-11-29)."""
    cw = (r.w - 2 * 0.6 * G) / 3
    return [Rect(r.x + k * (cw + 0.6 * G), r.y, cw, r.h) for k in range(3)]


def leads(p, r, people):
    """Team leads (user, 2026-11-29): Isaac and Brandon each lead several areas, so each lead role is its own filled
    pill and the count is said in words. The name card is the same width as a subteam card and the pills fill the
    other two subteam columns, so the band lines up with the grid below."""
    t = p.box(r, "Team leads", accent=True)
    for row, (name, roles) in zip(p.rows(t.content, *[1] * len(people)), people):
        c1, c2, c3 = subteam_cols(row)
        _shape(p.slide, MSO_SHAPE.RECTANGLE, c1, None, LINE, 1.0)
        inner = c1.inset(0.6 * G)
        side = inner.h
        _picture(p.slide, PHOTOS / f"team_{name.lower().replace('.', '').replace(' ', '_')}.jpg",
                 Rect(inner.x, inner.y, side, side), f"Photo of {name}")
        tx = inner.x + side + 0.7 * G
        write(p.slide, Rect(tx, inner.y, inner.r - tx, inner.h),
              [{"text": name, "size": 11.5, "bold": True, "after": 1},
               {"text": f"{len(roles)} LEAD ROLES", "size": SMALL, "bold": True, "colour": MUTED, "after": 0}],
              anchor=MSO_ANCHOR.MIDDLE, sizes=p.sizes)
        ph = SMALL * 1.9
        top = row.y + (row.h - 2 * ph - 0.5 * G) / 2
        for k, role in enumerate(roles):
            col = (c2, c3)[k % 2]
            pill(p.slide, Rect(col.x, top + (k // 2) * (ph + 0.5 * G), col.w, ph), role, filled=True, sizes=p.sizes)


def versions(p, r, items, weights=None):
    """Version cards with the picture big on the left and pros/cons on the right (user, 2026-11-29: the version
    photos were far too small). items = [(name, picture or None, alt, pros, cons)]; the last card is the one we kept."""
    from portfolio_style import CON, PRO
    ag = 2.4 * G
    weights = weights or [1] * len(items)
    cards = p.cols(r, *weights) if len(items) > 1 else [r]
    for i, ((name, pic, alt, pros, cons), c) in enumerate(zip(items, cards)):
        last = i == len(items) - 1
        c = Rect(c.x, c.y, c.w - (ag - 0.6 * G if not last else 0), c.h) if not last else c
        _shape(p.slide, MSO_SHAPE.RECTANGLE, c, None, STROKE if last else LINE, 1.5 if last else 1.0)
        inner = c.inset(0.7 * G)
        ph = SMALL * 1.9
        pill(p.slide, Rect(inner.x, inner.y, pill_width(name), ph), name, filled=last, sizes=p.sizes)
        body = Rect(inner.x, inner.y + ph + 0.5 * G, inner.w, inner.h - ph - 0.5 * G)
        paras = [{"text": "+ " + x, "colour": PRO, "after": 3} for x in pros] + \
                [{"text": "− " + x, "colour": CON, "after": 3} for x in cons]
        if pic:
            pw = body.w * 0.5
            _picture(p.slide, pic, Rect(body.x, body.y, pw, body.h), alt)
            tr = Rect(body.x + pw + G, body.y, body.w - pw - G, body.h)
        else:
            tr = body
        th = text_height(paras, SMALL, tr.w)
        if th > tr.h + 1:
            p.problems.append(f"version card {name!r}: text does not fit")
        write(p.slide, Rect(tr.x, tr.y + (tr.h - th) / 2 if pic else tr.y, tr.w, th), paras, sizes=p.sizes)
        if not last:
            y = c.y + c.h / 2
            _straight(p.slide, c.r + 0.3 * G, y, c.r + ag - 0.9 * G, y, STROKE, 2, arrow=True)


def tested(p, rect, items, title="Tested on the robot"):
    """Test results as big tiles instead of a thin table (user, 2026-11-29): [(result, what was tested)]."""
    t = p.box(rect, title)
    stats(p, t.content, items)
    return t


def gantt(p, r, start, weeks, rows, events, note):
    """Season Gantt chart (user, 2026-11-29: "add back in a Gantt chart"). rows = [(task, planned (a, b) or None,
    what happened (a, b) or None)]; grey bar = the plan from the 10 October meeting, yellow = what happened; events =
    [(date, label)] as diamonds. Only dates the team gave us (NEXT_STEPS.md, the Wollongong debrief)."""
    import datetime as dt
    label_w = 116
    head_h = 2 * SMALL * 1.2
    note_h = text_height([note], SMALL, r.w, after=0)
    n = len(rows) + 1
    row_h = (r.h - head_h - note_h - 0.5 * G) / n
    col_w = (r.w - label_w) / weeks
    x0 = r.x + label_w

    def X(d):
        return x0 + (d - start).days / 7 * col_w

    last_month = None
    for k in range(weeks):
        d = start + dt.timedelta(days=7 * k)
        if d.month != last_month:
            write(p.slide, Rect(x0 + k * col_w, r.y, 3 * col_w, SMALL * 1.2),
                  [{"text": d.strftime("%b").upper(), "size": SMALL, "bold": True, "after": 0}], sizes=p.sizes)
            last_month = d.month
        write(p.slide, Rect(x0 + k * col_w, r.y + SMALL * 1.2, col_w, SMALL * 1.2),
              [{"text": str(d.day), "size": SMALL, "colour": MUTED, "after": 0}], sizes=p.sizes)
    body = Rect(r.x, r.y + head_h, r.w, n * row_h)
    for k in range(weeks + 1):                                    # week lines
        _straight(p.slide, x0 + k * col_w, body.y, x0 + k * col_w, body.b, SOFT, 0.75)
    for i, (task, plan, did) in enumerate(rows + [("Meetings and events", None, None)]):
        y = body.y + i * row_h
        _straight(p.slide, r.x, y, r.r, y, LINE, 0.5)
        write(p.slide, Rect(r.x, y, label_w - 0.5 * G, row_h), [{"text": task, "size": SMALL, "after": 0}],
              anchor=MSO_ANCHOR.MIDDLE, sizes=p.sizes)
        bh = row_h * 0.3
        if plan:
            _shape(p.slide, MSO_SHAPE.RECTANGLE, Rect(X(plan[0]), y + row_h * 0.15, X(plan[1]) - X(plan[0]), bh),
                   SOFT, None, 0)
        if did:
            _shape(p.slide, MSO_SHAPE.RECTANGLE, Rect(X(did[0]), y + row_h * 0.55, X(did[1]) - X(did[0]), bh),
                   FILL, None, 0)
    _straight(p.slide, r.x, body.b, r.r, body.b, LINE, 0.5)
    y = body.y + len(rows) * row_h
    dm = row_h * 0.5
    for d, label, future, side in events:                      # side: label right (1) or left (-1) of the diamond
        cx = X(d)
        _shape(p.slide, MSO_SHAPE.DIAMOND, Rect(cx - dm / 2, y + (row_h - dm) / 2, dm, dm),
               None if future else STROKE, STROKE if future else None, 1.0)
        lw = width(label, SMALL) + 4
        lx = cx + dm / 2 + 1 if side > 0 else cx - dm / 2 - 1 - lw
        write(p.slide, Rect(lx, y, lw, row_h), [{"text": label, "size": SMALL, "after": 0,
                                                 "align": PP_ALIGN.LEFT if side > 0 else PP_ALIGN.RIGHT}],
              anchor=MSO_ANCHOR.MIDDLE, sizes=p.sizes)
    write(p.slide, Rect(r.x, r.b - note_h, r.w, note_h), [{"text": note, "size": SMALL, "colour": MUTED, "after": 0}],
          sizes=p.sizes)


def flowchart(p, r, steps, cols=3):
    """Simple numbered flowchart in a snake (user, 2026-11-29: like the Greybacks' swerve flowchart, simple for a
    judge): steps = [(title, words)]; row 1 left to right, row 2 right to left, arrows between."""
    rows = -(-len(steps) // cols)
    ag = 2.6 * G
    vg = 2.2 * G
    bw = (r.w - ag * (cols - 1)) / cols
    bh = (r.h - vg * (rows - 1)) / rows
    rects = []
    for i in range(len(steps)):
        row, k = divmod(i, cols)
        if row % 2:
            k = cols - 1 - k
        rects.append(Rect(r.x + k * (bw + ag), r.y + row * (bh + vg), bw, bh))
    for i, (step, c) in enumerate(zip(steps, rects)):
        title, words = step[0], step[1]
        state = step[2] if len(step) > 2 else "now"
        _shape(p.slide, MSO_SHAPE.RECTANGLE, c, SOFT, STROKE if state == "now" and len(step) > 2 else None,
               1.2 if state == "now" and len(step) > 2 else 0)
        inner = c.inset(0.7 * G, 0.5 * G)
        d = SMALL * 1.9
        _shape(p.slide, MSO_SHAPE.OVAL, Rect(inner.x, inner.y, d, d), FILL if state == "now" else "FFFFFF", None, 0)
        write(p.slide, Rect(inner.x, inner.y, d, d), [{"text": str(i + 1), "size": SMALL, "bold": True,
                                                       "colour": FILL_TEXT, "align": PP_ALIGN.CENTER, "after": 0}],
              anchor=MSO_ANCHOR.MIDDLE, sizes=p.sizes)
        write(p.slide, Rect(inner.x + d + 0.5 * G, inner.y, inner.w - d - 0.5 * G, d),
              [{"text": title, "size": 10.5, "bold": True, "after": 0}], anchor=MSO_ANCHOR.MIDDLE, sizes=p.sizes)
        wh = text_height([words], SMALL, inner.w, after=0)
        if d + 0.4 * G + wh > inner.h + 1:
            p.problems.append(f"flowchart step {title!r} does not fit")
        write(p.slide, Rect(inner.x, inner.y + d + 0.4 * G, inner.w, wh), [{"text": words, "size": SMALL,
                                                                             "after": 0}], sizes=p.sizes)
        if i + 1 < len(rects):
            n_ = rects[i + 1]
            if abs(n_.y - c.y) < 1:
                y = c.y + c.h / 2
                x_a, x_b = (c.r + 0.4 * G, n_.x - 0.4 * G) if n_.x > c.x else (c.x - 0.4 * G, n_.r + 0.4 * G)
                _straight(p.slide, x_a, y, x_b, y, STROKE, 1.6, arrow=True)
            else:
                x = c.x + c.w / 2
                _straight(p.slide, x, c.b + 0.4 * G, x, n_.y - 0.4 * G, STROKE, 1.6, arrow=True)
    return rects


def p01_team(doc):
    p = doc.page("Meet the team")
    top, bottom = p.rows(p.area, 1.5, 1)
    # one column per subteam, lead at the top, four in each (user, 2026-11-29): Brandon leads design, Isaac programming
    design = [("Brandon L.", "Lead design", "electrical, assembly"), ("Ethan B.", "Assembly", "manufacturing"),
              ("Ryan T.", "CAD", "driver"), ("Lucas T.", "CAD", "assembly")]
    code = [("Isaac H.", "Lead programming", "design, manufacturing, electrical"), ("Ivy W.", "Programming", "assembly"),
            ("Tina X.", "Programming", "strategy, scouting, assembly"), ("Jemima C.", "Programming", "scouting")]
    strat = [("Will Q.", "Lead strategy", "drive coach"), ("Chelsey W.", "Scouting", "assembly"),
             ("Chloe L.", "Scouting", "electrical, assembly"), ("Chloe S.", "Strategy", "scouting, assembly")]
    t = p.box(top, "Our subteams")
    head_h = 2.2 * G
    hr = Rect(t.content.x, t.content.y, t.content.w, head_h)
    gr = Rect(t.content.x, t.content.y + head_h + 0.5 * G, t.content.w, t.content.h - head_h - 0.5 * G)
    cw = (hr.w - 2 * 0.6 * G) / 3
    for k, (title, col) in enumerate([("Design and assembly", design), ("Programming", code),
                                      ("Strategy and scouting", strat)]):
        c = Rect(hr.x + k * (cw + 0.6 * G), hr.y, cw, hr.h)
        _shape(p.slide, MSO_SHAPE.RECTANGLE, c, FILL, None, 0)
        write(p.slide, c, [{"text": title.upper(), "size": 10, "bold": True, "colour": FILL_TEXT,
                            "align": PP_ALIGN.CENTER, "after": 0}], anchor=MSO_ANCHOR.MIDDLE, sizes=p.sizes)
        card_h = (gr.h - 3 * 0.6 * G) / 4                 # every card the same height as in a 4-row column
        col_h = len(col) * card_h + (len(col) - 1) * 0.6 * G
        t.team(Rect(c.x, gr.y, cw, col_h),
               [(n, r_, PHOTOS / f"team_{n.lower().replace('.', '').replace(' ', '_')}.jpg", note)
                for n, r_, note in col], cols=1)
    l, r = p.cols(bottom, 1.1, 1)
    h = p.box(l, "How we split the work")
    h.text(h.content, [
        "- **CAD:** four of us worked on the CAD, mostly at the start of the season. Once the design was done we "
        "joined assembly so the build went faster",
        "- **Code:** four of us wrote the basic structure of the code and our simulator. We were ready to test "
        "as soon as the robot was finished, and we kept the work moving steadily",
        "- **Strategy:** three of us planned our strategy. We worked together on autonomous routes that suit our "
        "robot and the alliances we are likely to play with. Five of us scout",
        "- **Assembly:** eight of us assembled the manufactured parts with the design team once the CAD was done"])
    w = p.box(r, "How we work")
    w.text(w.content, [
        "- We meet **every week**",
        "- **Subteam meetings:** each subteam shares updates from its areas. The programmers cover the shooter, "
        "the swerve and the ball transfer in turn",
        "- **Whole-team meetings:** we share the changes and progress that affect everyone. When the design team "
        "removed the turret, we had to tell the programmers",
        "- Whole-team meetings also keep us on schedule so deadlines do not slip",
        "- Each subteam decides its own area, then tells everyone else"])


def p02_season(doc):
    p = doc.page("Our season")
    import datetime as dt
    D = lambda m, d: dt.date(2026, m, d)                                        # noqa: E731
    top, nums, deb, bottom = p.rows(p.area, 230, 50, 348, 106)
    gb = p.box(top, "Our season: what we planned and what happened")
    gantt(p, gb.content, D(9, 14), 14, [
        ("Design and CAD", (D(10, 12), D(10, 19)), (D(9, 18), D(10, 19))),
        ("Programming", (D(10, 26), D(11, 9)), (D(9, 18), D(11, 29))),
        ("Make parts", (D(10, 12), D(10, 26)), (D(10, 19), D(10, 26))),
        ("Assembly", (D(10, 19), D(10, 26)), (D(10, 19), D(11, 2))),
        ("Wiring and fixes", (D(10, 26), D(11, 2)), None),
        ("Drive practice", (D(11, 2), D(11, 9)), None),
        ("After Wollongong", None, (D(11, 14), D(11, 29))),
        ("After Macquarie", None, (D(11, 30), D(12, 4)))],
        [(D(9, 18), "First meeting", False, 1), (D(10, 10), "Refocus", False, 1),
         (D(11, 13), "Wollongong", False, -1), (D(11, 29), "Macquarie", False, -1), (D(12, 5), "Nationals", True, 1)],
        "Grey: the plan from our 10 October meeting. Yellow: what happened. Filled diamond: done; outline: still "
        "to come. 2-8 November was not recorded, so those rows show the plan only. Nationals: 5-6 December. "
        "Worlds: 28 April-1 May, if we qualify.")
    stats(p, nums, [("Think", "Award, Wollongong"), ("Inspire", "Award, 1st place, Macquarie"),
                    ("Champions", "Macquarie, playoffs 3-0")])
    d = p.box(deb, "Debriefs: Wollongong (2-3-1, 7th of 10) and Macquarie (4-2-0, 5th of 16)", accent=True)
    d.table(d.content, [["Problem", "Why it happened", "What we changed"],
                        ["No autonomous. We started every match with 0 auto points",
                         "We needed more time to tune the autonomous and to tune our localisation. The robot can only "
                         "drive a route accurately once the odometry pods, the camera and the filter agree on where it "
                         "is, and we had not finished that",
                         "We tuned the localisation, ran the route in our simulator first (page 12), then started with "
                         "one HIVE TIP and park. We have done this consistently since (page 14)"],
                        ["Shooter backspin. Only 1 in 4 shots went in",
                         "The flywheel only touched one side of the pollen, so it left spinning. We had no counter "
                         "rollers",
                         "Rebuilt the shooter with 2 counter rollers geared to the flywheel's surface speed: now 3-4 "
                         "in 4 (page 9)"],
                        ["Brownouts and electrical issues. The swerve was inconsistent",
                         "Poor coordination of which batteries we used; cramped wiring that was hard to check; "
                         "connectors that vibration could shake loose",
                         "Batteries numbered and charged in rotation; all wiring redone with more room, easier to see "
                         "and debug; every connector hot-glued"],
                        ["High friction. Mechanisms turned stiffly",
                         "Belts in the transition and the swerve pods were not running freely",
                         "WD-40 and new belt sizes in the transition; silicone grease in the swerve pods"],
                        ["Macquarie: the intake motor pulleys started rounding out",
                         "The pulleys were wearing round on the motor shafts",
                         "A set screw onto the D-profile shaft, before nationals"]],
            col_weights=[1.0, 1.4, 1.4])
    l, r = p.cols(bottom, 1, 1)
    g = p.box(l, "Goals for nationals", accent=True)
    g.text(g.content, ["- Qualify for **Worlds**",
                       "- Run the full **45-point** autonomous",
                       "- Contend for **Inspire** again"])
    s = p.box(r, "Our season goals")
    s.text(s.content, ["- Win nationals and qualify for Worlds",
                       "- Contend for the Design, Control and Innovate awards",
                       "- Keep teaching Darkinjung students"])


def p03_outreach(doc):
    p = doc.page("Outreach and impact")
    top, a_r, mid, bottom = p.rows(p.area, 0.34, 1.2, 1.5, 0.85)
    stats(p, top, [("20+", "Darkinjung students taught"), ("About 15", "sessions since February 2026"),
                   ("1,500+", "people at Round Square"), ("32", "countries at Round Square")])
    a = p.box(a_r, "Teaching Darkinjung students", accent=True)
    a.story(a.content, [("What", "Six of us (Ethan B., Brandon L., Chloe S., Ivy W., Ryan T. and Will Q.) have run "
                                 "**about 15 sessions** for **over 20 Darkinjung students**, once a fortnight since "
                                 "February 2026."),
                        ("What they learn", "They built robots for this year's **VEX IQ** game and learnt how to "
                                            "build, how to code, how to do interviews and how to write portfolios."),
                        ("Impact", "Students from our sessions formed their own teams and competed for the first "
                                   "time. With our help they won **Skills**, **Teamwork Champion** and "
                                   "**Excellence** awards.")])
    d = p.box(mid, "Round Square International Conference")
    ds, dp = p.cols(d.content, 1.15, 1)
    d.picture(dp, PHOTOS / "round_square_rsic_2026.jpg",
              "Photo from above of our robotics showcase at the Round Square conference: fields, robots and visitors",
              "Our robotics showcase at Round Square")
    d.story(ds, [("What", "In the Term 2-3 holidays eight of us (Ivy W., Ethan B., Ryan T., Chelsey W., Chloe L., "
                          "Isaac H., Tina X. and Will Q.) ran the robotics part of the conference at Barker."),
                 ("Demos", "At the opening fair we showed robots driving, shooting, intaking and scoring."),
                 ("Impact", "**Over 1,500 people** from **32 countries** came. Many of them had not heard of FIRST "
                            "before.")])
    l, r = p.cols(bottom, 1, 1)
    b = p.box(l, "Mentoring and volunteering")
    b.text(b.content, ["Three of us (Ethan B., Isaac H. and Brandon L.) mentor the Darkinjung Maliyan VEX team. It "
                       "is very rewarding to watch the students flourish in their games and competitions.",
                       "On **14 November 2026** the same three refereed, queued teams and helped the Barker VEX "
                       "competition run smoothly."])
    c = p.box(r, "What outreach did for us", accent=True)
    c.text(c.content, ["- Teaching made us better at **explaining our robot** and why we made each choice, which "
                       "helps in judging interviews",
                       "- Planning lessons taught us to **lead a group**",
                       "- Round Square was very rewarding, and it was great to see so many people there"])


def p04_process(doc):
    p = doc.page("How we design")
    top, loop, mid, bottom = p.rows(p.area, 117, 300, 170, 140)
    c = p.box(top, "Our design loop")
    c.timeline(c.content, [("1", "Goals", "what the game needs"), ("2", "Sketch + CAD", "Onshape layouts"),
                           ("3", "Simulate", "same code, desktop sim"), ("4", "Build", "parts and assembly"),
                           ("5", "Test + change", "back to step 2")])
    t = p.box(loop, "How we used the loop on our robot", accent=True)
    t.table(t.content, [
        ["Step", "Shooter", "Intake and transition", "Code and auto-aim"],
        ["1 Goals", "launch from anywhere, quickly (page 5)", "hold 4 pollen (rule G407) with little backspin",
         "aim and shoot while we drive"],
        ["2 Sketch + CAD", "a turret first; on 10 Oct we cut it for a fixed rear shooter (page 9)",
         "the pollen path first, then the plates and belts (below)",
         "one behaviour code for the robot and the simulator (page 12)"],
        ["3 Simulate", "3 of 3 shots in, also while moving", "pick up 3, aim and score 3",
         "we ran code like our autonomous route before the robot was ready (page 12)"],
        ["4 Build", "a flywheel, 2 counter rollers, a moving hood and a gate", "polycarbonate ramps; 32 mm gecko wheels at the top",
         "subsystems merged on 25 Oct; the bugs it showed are fixed"],
        ["5 Test + change", "backspin: 1 in 4 shots; counter rollers made it 3-4 in 4", "no jams in 20 pickups; WD-40 and new belts",
         "on the robot: 3 of 3 while still, 2 of 3 while moving (page 13)"]],
        col_weights=[0.8, 1.3, 1.3, 1.3])
    s = p.box(mid, "Our CAD process, shown on the transition")
    a, b, c3 = p.cols(s.content, 1, 1, 1)
    s.labelled(a, TR / "transition_ball_path_sketch_dimensions.png",
               "Dimensioned layout sketch of the pollen path through the transition",
               labels=[(0.12, 0.8, "pollen", 0.5, 0.96)],
               caption="1. We sketch the layout first, with the pollen and roller sizes")
    s.labelled(b, TR / "transition_side_ball_path_highlight.png",
               "Side view of the transition built from that sketch, with the pollen path highlighted",
               labels=[(0.1, 0.55, "rollers", 0.1, 0.02), (0.38, 0.38, "gecko wheels", 0.55, 0.02)],
               caption="2. We design the plates and belts around the sketch")
    s.picture(c3, TR / "transition_iso.png", "Line drawing of the complete intake and transition assembly",
              "3. We assemble the whole transition in CAD")
    l, r = p.cols(bottom, 1, 1)
    m = p.box(l, "Coding together")
    m.text(m.content, ["We each code one subsystem on its own branch, so we do not overwrite each other's work. "
                       "Tina X. wrote the intake and Jemima C. wrote the shooter. Merging on **25 October** showed "
                       "bugs that only appear when subsystems meet, such as mixed units (RPM, ticks, degrees)."])
    v = p.box(r, "Ideas from VEX and last season")
    v.text(v.content, ["Five of us (Ethan B., Isaac H., Will Q., Ryan T. and Tina X.) competed in VEX **Push Back**. The match "
                       "loaders in that game worked well for getting pollen out, so we made our own version for the "
                       "flower (page 10).",
                       "Swerve and logging carried over from last season."])


def p05_strategy(doc):
    p = doc.page("Game and strategy")
    top, how, mid, tab, bottom = p.rows(p.area, 168, 110, 116, 234, 86)
    g = p.box(top, "What scores points (manual, Table 10-2)")
    g.table(g.content, [["Scoring action", "Points", "Our answer"],
                        ["HIVE TIP, by launching into the upward cell", "20 in auto and 20 in teleop",
                         "shooter, hood and auto-aim"],
                        ["Pollen left in an upward cell at the end", "2 each", "the same launches"],
                        ["Pollen in a flower we own", "2 each", "we do not do this: too few points"],
                        ["Park, at least partly in our loading zone", "5 in auto and 5 in teleop",
                         "we park in our loading zone"]],
            col_weights=[1.6, 1.1, 1.2])
    h = p.box(how, "How we play")
    h.text(h.content, ["- We score pollen to maximise our ranking points (RP)",
                       "- We need to outscore other teams to maximise our output",
                       "- We cycle fast and stay robust",
                       "- We want a simple robot that we can make quickly"])
    c = p.box(mid, "One scoring cycle")
    c.timeline(c.content, [("1", "Collect", "until we hold 4"), ("2", "Aim", "turn along the aim vector (page 13)"),
                           ("3", "Spin up", "flywheel and hood from our lookup table"),
                           ("4", "Feed", "the gate opens once ready for 0.1 s")])
    r = p.box(tab, "Requirements, and how the robot meets each", accent=True)
    r.table(r.content, [["We need to", "Why", "Our answer"],
                 ["Launch from anywhere", "fewer trips across the field", "moving hood"],
                 ["Launch the same way every time", "backspin spoils shots", "counter rollers geared to the flywheel"],
                 ["Launch without turning round", "pollen collects along the wall", "rear-facing shooter"],
                 ["Aim while driving", "save time every cycle", "swerve and auto-aim"],
                 ["Hold our spot", "defence will push us", "swerve X-lock"],
                 ["Avoid defence", "defenders will chase us", "very small frame perimeter"],
                 ["Empty the flower", "pollen sits inside it", "flower mechanism"],
                 ["Find the goal", "aim without guessing", "rear camera reads AprilTags"]],
            col_weights=[1.25, 1.35, 1.25])
    s = p.box(bottom, "Scouting")
    s.text(s.content, ["Jemima C., Chelsey W., Chloe L., Tina X. and Chloe S. scout. Scouting shows us what other "
                       "teams' robots can and cannot do. We use it to choose alliance partners whose strengths cover our "
                       "weaknesses and to plan how we play each match."])


# ---------------------------------------------------------------- 6-10: the robot
def p06_robot(doc):
    p = doc.page("Robot overview")
    top, mid, bottom = p.rows(p.area, 1.15, 0.85, 0.72)
    o = p.box(top, "Our robot")
    o.labelled(o.content.inset(2.5 * G, 0.2 * G), SS / "robot" / "robot_iso_v2.png",
               "Line drawing of the whole robot with the counter roller shooter and the folded flower mechanism",
               labels=[(0.55, 0.15, "shooter", 0.82, 0.04), (0.86, 0.47, "swerve pod", 0.95, 0.28),
                       (0.12, 0.62, "intake", 0.06, 0.95), (0.33, 0.42, "transition", 0.45, 0.97),
                       (0.22, 0.15, "flower mechanism", 0.12, 0.0)])
    l, r = p.cols(mid, 1, 1.05)
    s = p.box(l, "Pollen path")
    s.labelled(s.content, SS / "robot" / "robot_section_v2.png",
               "Side section of the robot: pollen, shaded, comes in at the front, goes up the transition and out of "
               "the shooter at the top",
               labels=[(0.18, 0.65, "in", 0.04, 0.95), (0.3, 0.3, "up", 0.06, 0.1), (0.72, 0.22, "shooter", 0.93, 0.04)],
               caption="In at the front, up the transition, out of the rear shooter")
    k = p.box(r, "Design choices", accent=True)
    k.text(k.content, ["- A **very small frame perimeter**, so defence is easier to avoid",
                       "- **Swerve drive:** we move in any direction and can lock the wheels in an X",
                       "- A **rear-facing shooter**, so we can launch straight after collecting along the wall",
                       "- A **light robot**, 6.5 kg, so it moves more efficiently"])
    c = p.box(bottom, "Chassis")
    l, r = p.cols(c.content, 1.1, 1)
    c.labelled(l, LW / "chassis" / "chassis_exploded_iso.png", "Exploded line drawing of the chassis and swerve pods",
               labels=[(0.3, 0.2, "side panel", 0.1, 0.05), (0.47, 0.2, "swerve pod", 0.82, 0.07),
                       (0.45, 0.86, "base plate", 0.1, 0.93)],
               caption="Exploded view: pods, plates and side panels")
    c.picture(r, LW / "chassis" / "chassis_bottom.png", "Line drawing of the underside of the chassis",
              "Underneath: a pod in each corner")


def p07_swerve(doc):
    """Why we chose swerve first, then the versions, then the pod (user, 2026-11-29: choices above the pod; no thin
    tests table; versions V1-V3 with no years or names; V1 photo and V2 render from the 2025-2026 champs notebook)."""
    p = doc.page("Swerve drivetrain")
    ch, ver, top, mid = p.rows(p.area, 228, 184, 176, 126)
    c = p.box(ch, "Why swerve, and how we built it", accent=True)
    c.table(c.content, [["Choice", "We chose", "Instead of", "Why"],
                        ["Drivetrain", "Swerve", "Mecanum",
                         "We already knew swerve from last season. Every wheel keeps full grip in any direction, so "
                         "it is faster and pushes harder than mecanum. X-lock holds our spot under defence, and we "
                         "can drive one way while the shooter faces the goal"],
                        ["Pod angle", "An absolute encoder in every pod", "Servo mode (V1)",
                         "V1 steered in servo mode and its pods drifted out of line. An absolute encoder reads the "
                         "true angle as soon as the robot turns on, so the pods never need lining up by hand"],
                        ["Tracking", "4 odometry pods and the IMU", "Drive motor encoders",
                         "Much more accurate: swerve wheels turn and slip, while the odometry wheels only measure "
                         "how far the robot really moved"]],
            col_weights=[0.62, 0.95, 0.85, 2.9])
    v = p.box(ver, "Our swerve versions")
    versions(p, v.content, [
        ("V1", A / "photos" / "swerve" / "swerve_v1_photo_champs.png", "Photo of our first swerve pod on a bench",
         ["our team's first swerve"], ["a lot of friction", "servo mode: pods drifted out of line",
                                       "heavy and bulky"]),
        ("V2", SW / "swerve_pod_assembled_iso.png", "Line drawing of this season's machined pod",
         ["higher wheel RPM than V1", "more modular", "absolute encoder, not servo mode"],
         [])])
    l, r = p.cols(top, 1.1, 1)
    d = p.box(l, "One swerve pod")
    d.labelled(d.content.inset(2.2 * G, 0.4 * G), SW / "swerve_pod_exploded_iso_a.png",
               "Exploded line drawing of one swerve pod",
               labels=[(0.46, 0.1, "angle sensor", 0.0, 0.06), (0.5, 0.33, "steering gears", 0.98, 0.22),
                       (0.62, 0.53, "frame plates", 1.0, 0.44), (0.22, 0.68, "drive motor", -0.03, 0.55),
                       (0.62, 0.82, "bevel gear", 1.03, 0.7), (0.47, 0.86, "wheel", 0.02, 0.97)])
    k = p.box(r, "Our pods")
    k.text(k.content, [
        "- A drive motor and a steering servo in each pod",
        "- We can swap a pod in **3 minutes**",
        "- An **absolute encoder** in every pod",
        "- **X-lock:** wheels in an X; pushed in X-lock, the robot **did not move**",
        "- Top speed **250 cm/s** measured: across the 3.6 m field in about 1.5 s"])
    l, r = p.cols(mid, 1, 1)
    a = p.box(l, "Wheel drive")
    a.labelled(a.content.inset(1.5 * G, 0), SW / "swerve_geartrain_wheel_drive_iso_highlight.png",
               "Gear train that drives the wheel, highlighted",
               labels=[(0.15, 0.42, "drive motor", 0.08, 0.12), (0.58, 0.28, "gears", 0.92, 0.06),
                       (0.43, 0.8, "bevel gears", 0.1, 0.97), (0.82, 0.78, "wheel", 1.0, 0.95)])
    b = p.box(r, "Module rotation")
    b.labelled(b.content.inset(1.5 * G, 0), SW / "swerve_geartrain_module_rotation_iso_highlight.png",
               "Gear train that turns the pod, highlighted",
               labels=[(0.28, 0.42, "ring gear", 0.02, 0.08), (0.76, 0.26, "steering gears", 0.9, 0.04),
                       (0.17, 0.66, "wheel fork", 0.04, 0.9), (0.55, 0.88, "wheel", 0.98, 0.9)])

def p08_intake(doc):
    p = doc.page("Intake and transition")
    top, mid, bottom = p.rows(p.area, 262, 226, 158)
    ch, tr = p.cols(bottom, 4.4, 1)
    l, r = p.cols(top, 1.25, 1)
    d = p.box(l, "Pollen path")
    d.labelled(d.content.inset(0.5 * G, 1.2 * G), TR / "transition_side_ball_path_highlight.png",
               "Side view of the transition with the pollen path highlighted",
               labels=[(0.1, 0.55, "mecanum rollers", 0.15, 0.0), (0.38, 0.38, "gecko wheels", 0.6, 0.0),
                       (0.55, 0.78, "pollen guide", 0.82, 0.86)],
               caption="Rollers pull pollen in and gecko wheels lift it to the shooter")
    k = p.box(r, "How it works", accent=True)
    k.text(k.content, ["- Mecanum rollers at the front pull pollen in",
                       "- Gecko wheels in the transition grip the pollen and carry it up",
                       "- Smaller gecko wheels at the top reduce **backspin** going into the shooter",
                       "- **Polycarbonate ramps** give the pollen a low-friction surface",
                       "- Two motors drive the intake and the transition",
                       "- We hold up to **4 pollen**, the most rule G407 allows",
                       "- After Wollongong: **WD-40** and new belt sizes so it spins freely"])
    a = p.box(mid, "Assembly")
    l2, r2 = p.cols(a.content, 1, 1)
    a.labelled(l2, TR / "transition_iso.png", "Line drawing of the intake and transition assembly",
               labels=[(0.42, 0.38, "gecko wheels", 0.17, 0.08), (0.6, 0.46, "gears", 0.9, 0.12),
                       (0.15, 0.62, "intake", 0.07, 0.93)],
               caption="The intake and transition together")
    a.labelled(r2, TR / "transition_front.png", "Front line drawing of the intake and transition",
               labels=[(0.15, 0.67, "mecanum rollers", 0.15, 0.92), (0.77, 0.3, "gears", 0.9, 0.06)],
               caption="From the front")
    choices(p, ch, [["Top wheels", "32 mm gecko wheels", "48 mm gecko wheels",
                     "The smaller wheels put less backspin on the pollen before it reaches the shooter, so shots "
                     "are more consistent"],
                    ["Ramps", "Polycarbonate", "3D printed ramps",
                     "A smooth, low-friction surface, so the pollen slides up to the shooter without catching"]],
            col_weights=(0.7, 1.3, 0.95, 2.4))
    tested(p, tr, [("0 jams", "in 20 pickups")])


def p09_shooter(doc):
    """Shooter, annotated like the Greybacks' champs portfolio (user, 2026-11-29). Every drawing is rendered from the
    team's STEP (Proper Turret Assembly.step, 29 Nov) by project/src/step_render.py, turntable hidden; each arrow
    points at the part found by its CAD name (anchors in the .json next to each render)."""
    import json
    R = A / "cad" / "renders" / "shooter"
    anc = {n: json.loads((R / f"{n}.json").read_text()) for n in
           ("shooter_hero", "shooter_flywheel_drive", "shooter_roller_drive", "shooter_hood_drive")}
    p = doc.page("Shooter design")
    it_r, hero, drv = p.rows(p.area, 192, 314, 230)
    it = p.box(it_r, "What we tried")
    it.iterations(it.content, [
        ("V1 turret", None, "", ["aims without turning the robot"], ["slow to tune"]),
        ("V2 turret", TU / "turret_iso_rotation_highlight.png",
         "Line drawing of this season's turret design with the turntable highlighted",
         ["aims without turning the robot"], ["not enough time to build"]),
        ("V3 fixed", SHL, "Exploded line drawing of our fixed rear shooter", ["simple, fewer parts"],
         ["backspin: 1 in 4 scored"]),
        ("V4 rollers", R / "shooter_hero.png", "Line drawing of our shooter with counter rollers",
         ["no backspin: 3-4 in 4 scored"], ["more gears and belts"])])

    # hero: the whole shooter, callouts down both sides
    h = p.box(hero, "Our shooter now: V4 with counter rollers", accent=True)
    c = h.content
    ph_ = c.h - 0.6 * G
    pw_ = ph_ * 2400 / 1955
    img = _picture(p.slide, R / "shooter_hero.png", Rect(c.x + (c.w - pw_) / 2, c.y + 0.3 * G, pw_, ph_),
                   "Line drawing rendered from our CAD: the flywheel at the front and 2 counter rollers above it, "
                   "both highlighted, with the gears on the side plate")
    side = (c.w - pw_) / 2
    L, Rr = -(side / 2) / img.w + 0.0, 1 + (side / 2) / img.w
    cw = side - 0.6 * G
    a = anc["shooter_hero"]
    callout(h, img, *a["rollers"], "2 counter rollers", "27 mm; spin against the flywheel, so no backspin",
            Rr, 0.14, w=cw)
    callout(h, img, *a["gears"], "geared to the flywheel", "no extra motor", Rr, 0.47, w=cw)
    callout(h, img, *a["plates"], "pocketed side plates", "light but stiff", Rr, 0.8, w=cw)
    callout(h, img, *a["guides"], "ball guides", "centre the pollen on the wheels", L, 0.3, w=cw, bend=0.1)
    callout(h, img, *a["flywheel"], "63.5 mm flywheel", "grips one side of the pollen", L, 0.62, w=cw)
    callout(h, img, *a["base"], "base plate", "", L, 0.92, w=cw)

    # how each part is driven, one render each
    d = p.box(drv, "How it is driven")
    cols = p.cols(d.content, 1, 1, 1)
    panels = [
        ("Flywheel", "shooter_flywheel_drive", 1241,
         "Line drawing with the 2 flywheel motors, their belts and the long belt to the flywheel highlighted",
         [("motors", "2 motors", 0.2, -0.12), ("encoder", "encoder", 0.3, 1.12), ("belt", "long belt", 0.82, 1.12)],
         "2 motors on one shaft, then a long belt to the flywheel. The encoder reads that shaft."),
        ("Counter rollers", "shooter_roller_drive", 1077,
         "Side line drawing, rollers hidden, with the belt and gears from the flywheel and the GT2 belt that joins "
         "the two rollers highlighted",
         [("belt", "belt from flywheel", 0.3, 1.1), ("g32", "32T to 17T", 0.88, -0.1),
          ("gt2", "GT2 belt", 0.4, -0.1)],
         "Driven by the flywheel shaft, so the surface speeds always match (63.5 ÷ 27 ≈ 2.35×)."),
        ("Hood", "shooter_hood_drive", 1134,
         "Side line drawing with the hood, its curved rack, the gears and the Axon servo highlighted",
         [("hood", "curved rack", 0.45, -0.1), ("servo", "Axon MAX", 0.6, 1.1)],
         "The servo turns 35T to 15T gears onto the hood's curved rack: 33.6 to 67 degrees."),
    ]
    for col, (title, name, hpx, alt, labels, note) in zip(cols, panels):
        write(p.slide, Rect(col.x, col.y, col.w, 14), [{"text": title.upper(), "size": SMALL, "bold": True,
                                                        "after": 0}], sizes=p.sizes)
        nh = text_height([note], SMALL, col.w, after=0)
        box_r = Rect(col.x, col.y + 4.0 * G, col.w, col.h - 4.0 * G - 2.6 * G - nh)
        im = _picture(p.slide, R / f"{name}.png", box_r, alt)
        for key, text, lx, ly in labels:
            d.label(im, *anc[name][key], text, lx, ly)
        d.write(Rect(col.x, col.b - nh, col.w, nh), [{"text": note, "size": SMALL, "colour": MUTED, "after": 0}])



def p10_loader(doc):
    p = doc.page("Flower, cameras, blocker")
    top, mid, blk, ch = p.rows(p.area, 222, 182, 166, 166)
    m = p.box(top, "Flower mechanism", accent=True)
    ml, mr = p.cols(m.content, 1, 1.15)
    m.story(ml, [("Inspiration", "Another team's **match loader** in VEX Push Back got pollen out of a container "
                                 "quickly."),
                 ("Our version", "Five of us competed in Push Back, so we designed our own version. It empties the "
                                 "flower in **under a second**.")])
    m.labelled(mr, SS / "robot" / "robot_iso_flower_v2.png",
               "Line drawing of the robot with the flower mechanism, a frame that folds out at the front",
               labels=[(0.86, 0.62, "flower mechanism", 0.84, 0.06), (0.25, 0.15, "shooter", 0.08, 0.06)],
               caption="Our flower mechanism, at the front of the robot")
    c = p.box(mid, "Cameras")
    cl, cr = p.cols(c.content, 1.25, 1)
    c.labelled(cl, TR / "transition_side_cameras_highlight.png",
               "Side line drawing of the robot with the front and rear cameras highlighted",
               labels=[(0.15, 0.2, "front camera", 0.1, 0.9), (0.77, 0.25, "rear camera", 0.55, 0.92)])
    c.text(cr, ["- **Rear camera:** reads the **AprilTags** and finds our position by trigonometry",
                "- It faces the same way as the shooter, so it sees the **goal** while we aim",
                "- The **Kalman filter** corrects the odometry with it (page 13)",
                "- **Front camera:** finds pollen for our autonomous"])
    b = p.box(blk, "Blocker: still to come")
    bl, br = p.cols(b.content, 2.9, 1)
    versions(p, bl, [("V1 folding", None, "", ["one polycarbonate sheet"], ["less stable"]),
                     ("V2 linear", SS / "blocker" / "blocker_linear_v2_from_v48.png",
                      "Line drawing of the linear slide blocker", ["more reliable", "retracts low"], ["more parts"])],
             weights=[1.0, 1.6])
    b.text(br, ["We first planned a **folding** blocker from a polycarbonate sheet.",
                "Short on **time**, so it is not on the robot yet."])
    choices(p, ch, [["Flower mechanism", "Our own version of a Push Back match loader", "Side vertical intake wheels",
                     "Gravity lowers the pollen as fast as it falls, so roller speed never limits us. It is also "
                     "simpler: one stage instead of bevel gears driving a vertical roller, and easier for the driver "
                     "to use"],
                    ["Blocker", "Servo-driven linear slide", "Folding polycarbonate sheet",
                     "More stable and reliable. It retracts low, so the robot keeps a low centre of gravity"]])


def p11_control(doc):
    """Control system with the real control maths from the robot code (user, 2026-11-29): Pinkbacks branch Isaac,
    SwerveDrivetrain.command, SwerveSteeringController and Shooter.update. Gains are the code's own values."""
    p = doc.page("Control system")
    top, code, bottom = p.rows(p.area, 192, 316, 216)
    m = p.box(top, "What each part does")
    m.table(m.content, [
        ["Part", "What it does"],
        ["4 swerve pods: drive motor, steering servo, angle sensor", "drive and turn each wheel; read its angle"],
        ["IMU and 4 odometry pods", "which way we face, and where we are (pods averaged)"],
        ["Rear camera", "reads AprilTags to correct our position"],
        ["2 intake motors and the gate servo", "pull pollen in and up; hold it until the shot is ready"],
        ["2 shooter motors, shaft encoder, hood servo", "hold the flywheel speed and set the launch angle"],
        ["Flower mechanism servo", "empties the flower"]],
        col_weights=[1.35, 1.65])
    s = p.box(code, "Swerve control: from joystick to every pod", accent=True)
    c = s.content
    fr = Rect(c.x, c.y, c.w, c.h * 0.58)
    flowchart(p, fr, [("Driver or path", "Field speed and turn rate from the joystick or the auto path"),
                      ("Robot frame", "Rotate by the heading we will have when the wheels respond"),
                      ("Each pod", "Add the turn to the drive: each pod gets its own speed and angle"),
                      ("Shortest turn", "Never turn a pod more than 90°: flip it and run the wheel backwards"),
                      ("Motor power", "Drive: feedforward from our measured model. Steering: PD on the angle"),
                      ("4 pods", "Power goes to the 4 drive motors and the 4 steering servos")])
    ey = fr.b + 1.2 * G
    l, r = p.cols(Rect(c.x, ey, c.w, c.b - ey), 1, 1)
    for col, title, eqs, words in (
            (l, "Each pod's speed and angle (step 3)", ["sw_pod", "sw_pod2"], None),
            (r, "Drive feedforward (step 5)", ["sw_ff"],
             "Measured on our robot: kS = 1.47 V, kV = 3.86 V per m/s, so (12 - 1.47) / 3.86 = 2.7 m/s free speed. "
             "We measured 2.5 m/s.")):
        write(p.slide, Rect(col.x, col.y, col.w, SMALL * 1.3), [{"text": title.upper(), "size": SMALL, "bold": True,
                                                                  "after": 0}], sizes=p.sizes)
        y = col.y + SMALL * 1.3 + 0.6 * G
        for e in eqs:
            y = eq(p, col.x, y, e, col.w).b + 0.5 * G
        if words:
            s.write(Rect(col.x, y, col.w, col.b - y), [{"text": words, "size": SMALL, "colour": MUTED, "after": 0}])
    f = p.box(bottom, "Flywheel speed control")
    l, r = p.cols(f.content, 1.3, 1)
    fy = step_rows(f, l, [("Ramp", "Raise the target at 2100 rpm per s", ["fw_ref"]),
                          ("Hold", "Feedforward model plus PI", ["fw_u"]),
                          ("Recover", "Extra push after each ball", ["fw_boost"])], label_w=74, gap=0.4 * G)
    f.write(Rect(l.x, fy + 0.4 * G, l.w, l.b - fy - 0.4 * G),
            [{"text": "We only feed a ball when the wheel is within **35 rpm** of the target.", "size": SMALL,
              "after": 0}])
    f.picture(r, LOGS / "shooter_rpm_real_2026-11-28.png",
              "AdvantageScope graph from a real robot log on 28 November: the target speed steps from 1120 to 1600 "
              "rpm, the measured speed climbs to it, dips as each ball leaves and recovers, with motor power on the "
              "right axis",
              "Real log, 28 Nov: target (yellow), measured (blue), power (red). Each dip is a ball leaving.")


def p12_software(doc):
    p = doc.page("Software and simulation")
    top, logb, mid, ch = p.rows(p.area, 120, 212, 224, 160)
    a = p.box(top, "Same code on the robot and on a laptop")
    a.table(a.content, [["Part", "What it holds", "Why"],
                        ["RobotCode", "behaviour: driving, aiming, shooting", "written once, used on both"],
                        ["TeamCode", "the real motors, servos and sensors", "only place that touches hardware"],
                        ["RobotSim", "simulated robot, field and pollen", "test without the robot"]],
            col_weights=[0.9, 1.6, 1.5])
    lg = p.box(logb, "We log everything, then replay it", accent=True)
    pic, words = p.cols(lg.content, 2.45, 1)
    lg.picture(pic, LOGS / "advantagescope_3d_replay.png",
               "AdvantageScope replaying one of our logs in 3D: the field, our robot and a yellow arc showing the shot "
               "it planned, with the list of logged subsystems on the left")
    lg.text(words, ["- Every loop logs **every input, output and timing**: 785 values",
                    "- Replay any run in **3D**. The yellow arc is the planned shot",
                    "- Something went wrong? **Pull the log** and see why",
                    "- Run **new code on an old log** to check a fix"], size=SMALL)
    l, r = p.cols(mid, 1.1, 1)
    h = p.box(l, "How our simulator works")
    h.story(h.content, [("Interface", "Our code reaches the hardware through our own **I/O interface**, like FRC "
                                      "teams."),
                        ("Simulation", "On a laptop the same interface **fakes the encoder ticks**, so our team code "
                                       "runs without the robot."),
                        ("Why", "We run our **autonomous route** before it goes on the robot.")])
    r_ = p.box(r, "What the simulator shows")
    rt = r_.table(r_.content, [["Test (in simulation)", "Result", "Status"],
                               ["Pick up 3, aim and score 3", "3 of 3", "PASS"],
                               ["Score while still and moving", "3 of 3", "PASS"],
                               ["Lose the heading sensor", "stops driving", "PASS"]],
                  col_weights=[1.8, 1.1, 1.05], status_col=2)
    r_.text(Rect(r_.content.x, rt.b + 0.8 * G, r_.content.w, r_.content.b - rt.b - 0.8 * G),
            ["- **24 desktop tests** pass (25 October 2026): heading wrap, 10 ms loops, a lost heading sensor and "
             "stop outputs"], size=SMALL)
    choices(p, ch, [["Testing the code", "Our own simulator", "Waiting for the finished robot",
                     "Programmers test and fix code while the robot is still being built, so build time is not "
                     "spent finding software bugs"],
                    ["Code structure", "One behaviour code with separate hardware code",
                     "Separate code for the robot and the simulator",
                     "The behaviour is written once and runs unchanged on both, so what passes in simulation is the "
                     "same code that runs in a match"]])


def p13_aim(doc):
    """Team's version (user, 2026-11-29): aim from where the robot will be 0.4 s ahead and a lookup table for speed
    and hood, written up with the maths. The interpolation is ShooterInterpolationMap's; no table values are shown."""
    p = doc.page("Auto-aim")
    loc, aim, ch, bottom = p.rows(p.area, 190, 276, 148, 100)
    l = p.box(loc, "Knowing where we are", accent=True)
    l.story(l.content, [("Odometry", "We average our **4 odometry pods** to track how far we have moved."),
                        ("Camera", "The rear camera sees the **AprilTags** and solves our pose with trigonometry."),
                        ("Filter", "An **extended Kalman filter** weighs each camera result against the odometry, then "
                                   "corrects our pose.")])
    a, b = p.cols(aim, 1.3, 1)
    d = p.box(a, "Aiming: a vector from the goal")
    d.picture(d.content, A / "diagrams" / "auto_aim_vector.png",
              "Diagram: an aim vector runs from the goal to where the robot will be in 0.4 seconds; the robot turns so "
              "its rear shooter points along it")
    f = p.box(b, "The aiming maths")
    c = f.content
    y = c.y
    f.write(Rect(c.x, y, c.w, 40), [{"text": "Our sensors and motors lag the real robot, so we aim from where we "
                                              "**will be 0.4 s from now**.", "size": SMALL, "after": 0}])
    y += 40
    y = eq(p, c.x, y, "aim_p", c.w).b + 0.5 * G
    y = eq(p, c.x, y, "aim_a", c.w).b + 0.9 * G
    f.write(Rect(c.x, y, c.w, 28), [{"text": "The chassis turns to that heading with feedforward plus PD:",
                                     "size": SMALL, "after": 0}])
    y += 28
    y = eq(p, c.x, y, "aim_w", c.w).b + 0.5 * G
    y = eq(p, c.x, y, "aim_ff", c.w).b + 0.9 * G
    f.text(Rect(c.x, y, c.w, c.b - y), [{"text": "Aiming ahead makes us **more accurate while moving**.",
                                         "size": SMALL, "after": 0}])
    cb = p.box(ch, "Choices we compared")
    tr = cb.table(cb.content, [["Choice", "We chose", "Instead of", "Why"],
                               ["Working out the shot", "A lookup table of measured shots", "A gravity solver",
                                "A physics solver needs values we cannot measure well, such as drag and spin on the "
                                "pollen. Measured shots already include them, and reached 3-4 in 4 in the time we "
                                "had"]],
                  col_weights=[0.75, 1.1, 0.95, 2.8])
    ty = tr.b + 0.7 * G
    cb.write(Rect(cb.content.x, ty, 170, 30), [{"text": "Between two measured shots we interpolate speed and hood:",
                                                "size": SMALL, "after": 0}])
    eq(p, cb.content.x + 178, ty, "aim_table", cb.content.w - 178)
    tested(p, bottom, [("3 of 3", "scored standing still"), ("2 of 3", "scored while moving"),
                       ("3 of 3", "both, in our simulator")])


def p14_auto(doc):
    p = doc.page("Autonomous")
    top, mid = p.rows(p.area, 470, 250)                            # less white space (user, 2026-11-29)
    l, r = p.cols(top, 2.55, 1)
    r1, r2, r3 = p.rows(r, 1.3, 1, 1)
    rt = p.box(l, "Our full route", accent=True)
    rt.picture(rt.content, A / "auto" / "auto_path_team_x4_crop.png",   # right edge cropped to fit the box
               "Our full autonomous route drawn in yellow on the field: from the start to a flower, a curve to the "
               "shooting position, back to the flower, then to the loading zone")
    n = p.box(r1, "Our autonomous now")
    n.text(n.content, ["- **No autonomous** at Wollongong",
                       "- Now: one HIVE TIP, then park, **25 points**, every match",
                       "- Next: the full route, **45 points**"])
    s1 = p.box(mid, "The full route, step by step")
    rects = flowchart(p, s1.content, [
        ("Preload: HIVE TIP", "Shoot our preloaded pollen. **20 points**", "now"),
        ("Match load 1", "Get pollen from the flower", "next"),
        ("Drive across", "To our shooting position on the other side", "next"),
        ("Shoot", "Shoot the first load", "next"),
        ("Match load 2", "Collect pollen from the flower again", "next"),
        ("Second HIVE TIP", "Shoot, causing a HIVE TIP. **20 points**", "next"),
        ("Park", "Park in our loading zone. **5 points**", "now")], cols=4)
    tile = Rect(rects[0].x, rects[4].y, rects[0].w, rects[4].h)        # the empty slot under step 1
    _shape(p.slide, MSO_SHAPE.RECTANGLE, tile, FILL, None, 0)
    write(p.slide, tile.inset(0.6 * G, 0.4 * G),
          [{"text": "25 points now", "size": 13, "bold": True, "colour": FILL_TEXT, "after": 0},
           {"text": "outlined steps, every match", "size": SMALL, "colour": FILL_TEXT, "after": 4},
           {"text": "45 points", "size": 13, "bold": True, "colour": FILL_TEXT, "after": 0},
           {"text": "the full route", "size": SMALL, "colour": FILL_TEXT, "after": 0}],
          anchor=MSO_ANCHOR.MIDDLE, sizes=p.sizes)
    h = p.box(r2, "How it works")
    h.text(h.content, ["- Same **localisation** as auto-aim (page 13)",
                       "- Each route runs in our **simulator** first (page 12)"])
    w = p.box(r3, "Why tip and park first")
    w.text(w.content, ["- A HIVE TIP is the **biggest score** in auto",
                       "- A short route is **reliable** while we tune the full one"])


def p15_tests(doc):
    p = doc.page("Lessons and risks")
    top, bot, foot = p.rows(p.area, 352, 308, 24)
    a = p.box(top, "Lessons and what we changed", accent=True)
    a.table(a.content, [["What we learned", "What we changed"],
                        ["A turret cost us months last season", "this season the drivetrain aims"],
                        ["Time ran short in October", "we cut the least necessary part and made the rest consistent"],
                        ["Backspin makes shots inconsistent", "counter rollers: 1 in 4 to 3-4 in 4"],
                        ["An autonomous needs time to tune", "start simple (tip and park), then build up"],
                        ["Localisation must be right before the auto", "tune odometry, camera and filter together"],
                        ["Brownouts came from not coordinating batteries", "numbered batteries, charged in rotation"],
                        ["Vibration can pull connectors out", "every connector is hot-glued"],
                        ["Messy wiring is hard to debug", "we redid all the wiring with more room"],
                        ["Friction slows our subsystems", "WD-40, new belts and grease in the pods"],
                        ["Simulation finds bugs before the robot", "aiming 12 degrees short was fixed in the simulator"],
                        ["Exams and outreach change what a week fits", "we plan each week around them"]],
            col_weights=[1.4, 1.5])
    n = p.box(bot, "Risks and how we reduce them")
    n.table(n.content, [["Risk", "How we reduce it"],
                        ["A flat battery changes the shot", "feedforward scaled by battery voltage"],
                        ["Brownouts in a match", "batteries numbered, charged in rotation and checked"],
                        ["A connector comes loose", "hot glue on every connector"],
                        ["Defence pushes us off our spot", "X-lock: pushed in testing, the robot did not move"],
                        ["Pollen jams in the intake", "no jams in 20 pickups in testing"],
                        ["A swerve pod fails", "we can swap a pod in 3 minutes"],
                        ["Localisation drifts", "the camera and Kalman filter correct the odometry"],
                        ["The autonomous misses", "a short, tested route first; simulated before the robot"],
                        ["Backspin comes back", "counter rollers geared to the flywheel"],
                        ["An intake pulley slips on its motor", "a set screw onto the D-profile shaft"]],
            col_weights=[1, 1.5])
    write(p.slide, foot, [{"text": ENDNOTE, "size": 10, "colour": MUTED, "after": 0}], sizes=p.sizes)


PAGES = [p01_team, p02_season, p03_outreach, p04_process, p05_strategy, p06_robot, p07_swerve, p08_intake,
         p09_shooter, p10_loader, p11_control, p12_software, p13_aim, p14_auto, p15_tests]


def build():
    doc = Portfolio(TEAM, TEAM_NAME)
    cover(doc)
    for page in PAGES:
        page(doc)
    return doc


if __name__ == "__main__":
    doc = build()
    if "--draft" in sys.argv:
        print(doc.save(sys.argv[-1], strict="--loose" not in sys.argv))
    else:
        print(doc.save_versioned(DELIVERABLE, NAME, sys.argv[1] if len(sys.argv) > 1 else "first version"))
