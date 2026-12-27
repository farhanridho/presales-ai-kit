from engine import *

import os
ASSET = os.path.expanduser("~/.kiro/ics-assets/ics-brand/logo/")
LOGO_SEC = ASSET + "ics-logo-secondary-red.png"
DARK_BG = os.path.expanduser("~/.kiro/ics-assets/ics-brand/backgrounds/ics-dark-bg.png")
OUT = "ICS - My Deck.pptx"          # output file name
TITLE = "ICS Compute - My Deck"     # pptx core title
AUTHOR = "Farhan Ridho - ICS Compute"

slides = []

def new(dark=False, num=True):
    s = {"dark": dark, "els": [], "num": num}
    slides.append(s)
    return s

def header(s, kicker, title, lead=None, lead_h=0.48):
    dark = s["dark"]
    s["els"].append(PIC(LOGO_SEC, 8.29, 0.30, 1.15, 0.34))
    s["els"].append(T(0.56, 0.30, 7.4, 0.28, P(kicker, 9.5, RED, bold=True)))
    s["els"].append(T(0.56, 0.56, 7.6, 0.82, P(title, 19, WHITE if dark else BLACK)))
    if lead:
        s["els"].append(T(0.56, 1.36, 8.88, lead_h, P(lead, 10.5, LIGHT if dark else GREY)))

def foot(s, text):
    s["els"].append(T(0.56, 5.17, 8.3, 0.36, P(text, 7.5, NUMG if s["dark"] else GREY), anchor="b"))

def sources(s, text, y=4.94, h=0.56):
    s["els"].append(T(0.56, y, 8.3, h, P("", 8, runs=[("Research sources: ", {"bold": True, "color": BLACK}), (text, {"color": GREY})]), anchor="b"))

def sowhat(s, y, h, text, label="What this means for ICS"):
    s["els"].append(R(0.56, y, 8.88, h, fill=PAPER, line=None))
    s["els"].append(R(0.56, y, 0.06, h, fill=RED, line=None, rnd=False))
    s["els"].append(T(0.72, y, 8.62, h, P("", 10, runs=[(label + ": ", {"bold": True}), (text, {})]), anchor="ctr"))

def card(s, x, y, w, h, title, body_paras, fill=WHITE, title_color=BLACK, title_size=11, sub=None, body_y=None, title_h=0.3):
    s["els"].append(R(x, y, w, h, fill=fill))
    s["els"].append(T(x + 0.1, y + 0.08, w - 0.2, title_h, P(title, title_size, title_color, bold=True)))
    ty = y + 0.08 + title_h
    if sub:
        s["els"].append(T(x + 0.1, y + 0.34, w - 0.2, 0.24, P(sub, 8.5, GREY)))
        ty = y + 0.6
    s["els"].append(R(x + 0.16, ty, 0.36, 0.025, fill=LINEC, line=None, rnd=False))
    by = body_y if body_y else ty + 0.07
    s["els"].append(T(x + 0.1, by, w - 0.2, y + h - by - 0.05, body_paras))

def bullets(items, size=9.5, color=BLACK, after=3):
    return [P(t, size, color, bullet=True, after=after) for t in items]

def divider(kicker, title, sub):
    s = new(dark=True, num=False)
    s["els"].append(PIC(LOGO_SEC, 8.29, 0.30, 1.15, 0.34))
    s["els"].append(T(0.56, 1.95, 8.0, 0.3, P(kicker, 10, RED, bold=True)))
    s["els"].append(T(0.56, 2.28, 7.8, 0.75, P(title, 30, WHITE)))
    s["els"].append(T(0.56, 3.12, 6.6, 0.85, P(sub, 12, LIGHT)))
    return s

# ============ EXAMPLE SLIDES (replace with real content) ============
# COVER (dark graphic background, logo red)
s = new(dark=True, num=False)
s["els"].append(PIC(LOGO_SEC, 0.56, 0.50, 1.9, 0.5616))
s["els"].append(T(0.56, 1.95, 8.5, 0.32, P("ICS COMPUTE  ·  KICKER", 10, RED, bold=True)))
s["els"].append(T(0.56, 2.30, 8.0, 1.05, P("Deck title", 34, WHITE)))
s["els"].append(T(0.56, 3.32, 6.8, 0.75, P("One-sentence subtitle that says what the reader gets.", 13, LIGHT)))

# SECTION DIVIDER (dark)
divider("PART 1", "Where we stand today", "One sentence on what this part answers.")

# EVIDENCE SLIDE (white): message title + lead + 3 cards + so-what + sources
s = new()
header(s, "KICKER", "Message title written as the conclusion sentence",
       "Lead paragraph: one or two full sentences explaining the page, so it reads without a presenter.")
for i, x in enumerate([0.56, 3.55, 6.54]):
    card(s, x, 2.0, 2.9, 1.9, "Card %d title" % (i + 1),
         bullets(["A full sentence, not a fragment.", "Another full sentence."]))
sowhat(s, 4.05, 0.6, "One sentence telling the reader the implication, so they do not have to infer it.")
sources(s, "Publisher, report name (Mon YYYY). Full links in the appendix.")
