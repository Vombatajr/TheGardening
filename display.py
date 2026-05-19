# display.py - Hex rendering and UI

import pygame
import math
from settings import *

HEX_W = math.sqrt(3) * HEX_R
HEX_H = 2 * HEX_R


def hex_center(r, c):
    x = GARDEN_X + c * HEX_W
    if r % 2 == 1:
        x += HEX_W / 2
    y = GARDEN_Y + r * (HEX_R * 1.5)
    return (int(x), int(y))


def hex_points(cx, cy, radius):
    pts = []
    for i in range(6):
        angle = math.radians(60 * i - 30)
        pts.append((cx + radius * math.cos(angle), cy + radius * math.sin(angle)))
    return pts


def point_in_hex(mx, my, cx, cy, radius):
    dx, dy = abs(mx - cx), abs(my - cy)
    if dx > radius or dy > radius:
        return False
    return dx * dx + dy * dy <= radius * radius * 1.1


class Display:
    def __init__(self):
        pygame.font.init()
        self.title_font = pygame.font.SysFont("Courier New", 26, bold=True)
        self.menu_font  = pygame.font.SysFont("Courier New", 20)
        self.info_font  = pygame.font.SysFont("Courier New", 16)
        self.tiny_font  = pygame.font.SysFont("Courier New", 13)
        self.hex_font   = pygame.font.SysFont("Courier New", 18, bold=True)

        self.menu_items = [
            {"key": ACT_SCAN,  "label": "Scan",  "hint": "Reveal what's growing"},
            {"key": ACT_TEND,  "label": "Tend",  "hint": "Bloom a seed with care"},
            {"key": ACT_GUARD, "label": "Guard", "hint": "Protect tile for 2 seasons"},
            {"key": ACT_REST,  "label": "Rest",  "hint": "Reduce soil stress -5"},
        ]
        self.care_items = [
            {"key": "Rain",    "label": "Rain",    "dot": FRUIT_DOT},
            {"key": "Compost", "label": "Compost", "dot": VEGGIE_DOT},
            {"key": "Sun",     "label": "Sun",     "dot": FLOWER_DOT},
        ]
        self.menu_x = 30
        self.menu_y = 170

        self.end_rect   = pygame.Rect(30, 660, 250, 30)
        self.retry_rect = pygame.Rect(SCREEN_W // 2 - 100, 420, 200, 45)
        self.play_rect  = pygame.Rect(400, 672, 200, 48)

        self.msg      = ""
        self.msg_life = 0

    def flash(self, text, dur=90):
        self.msg      = text
        self.msg_life = dur

    # ── hit detection ─────────────────────────────────────────────────

    def play_hit(self, mpos):
        return self.play_rect.collidepoint(mpos)

    def menu_hit(self, mpos):
        if not (self.menu_x <= mpos[0] <= self.menu_x + 250):
            return None
        y = self.menu_y
        for item in self.menu_items:
            if pygame.Rect(self.menu_x, y, 250, 38).collidepoint(mpos):
                return item["key"]
            y += 44
        return None

    def care_hit(self, mpos):
        if not (self.menu_x <= mpos[0] <= self.menu_x + 250):
            return None
        y = self.menu_y + len(self.menu_items) * 44 + 42
        for item in self.care_items:
            if pygame.Rect(self.menu_x, y, 250, 28).collidepoint(mpos):
                return item["key"]
            y += 32
        return None

    def end_hit(self, mpos):
        return self.end_rect.collidepoint(mpos)

    def retry_hit(self, mpos):
        return self.retry_rect.collidepoint(mpos)

    def tile_at(self, mpos):
        mx, my = mpos
        best, best_dist = None, float("inf")
        for r in range(ROWS):
            for c in range(COLS):
                cx, cy = hex_center(r, c)
                d = (mx - cx) ** 2 + (my - cy) ** 2
                if d < best_dist and point_in_hex(mx, my, cx, cy, HEX_R):
                    best_dist, best = d, (r, c)
        return best

    # ── intro screen ──────────────────────────────────────────────────

    def draw_intro(self, surf):
        """
        Layout verified for Courier New 16pt (≈10 px/char monospace):

          LH  = 28  — body line height (16pt font + 12px gap, no slipping)
          H   = 36  — section header advance (menu_font 20pt + 16px gap)
          GAP = 14  — gap between sections
          KW  = 108 — keyword column in ACTIONS block

          Left  col x=60,  descriptions from x=176, max chars to rx=540 ≈ 36
          Right col x=545, descriptions from x=553, max chars to edge ≈ 44

          Left  ends  ≈ y=488  (well under divider y=644)
          Right ends  ≈ y=614  (under divider y=644)
        """
        surf.fill((22, 28, 20))

        LH  = 28
        H   = 36
        GAP = 14
        KW  = 108

        # ── Title ─────────────────────────────────────────────────────
        t = self.title_font.render("QUANTUM  GARDEN", True, (110, 200, 100))
        surf.blit(t, t.get_rect(centerx=500, top=16))

        sub = self.info_font.render(
            "Hex garden strategy — quantum wave interference", True, (115, 165, 110)
        )
        surf.blit(sub, sub.get_rect(centerx=500, top=54))
        pygame.draw.line(surf, (45, 68, 40), (55, 78), (945, 78), 1)

        # ── LEFT COLUMN  (x=60, descriptions capped ~36 chars) ────────
        lx, y = 60, 90

        # — Objective ——————————————————————————————————————————
        surf.blit(self.menu_font.render("OBJECTIVE", True, (90, 200, 90)), (lx, y))
        y += H
        for line in [
            "Bloom 80% of tiles before stress hits 100.",
            "You get 2 moves per season, then weeds grow.",
            "High stress = weeds spread faster.",
        ]:
            surf.blit(self.info_font.render(line, True, (175, 200, 170)), (lx + 8, y))
            y += LH
        y += GAP

        # — Actions ————————————————————————————————————————————
        surf.blit(self.menu_font.render("ACTIONS", True, (80, 155, 200)), (lx, y))
        y += H

        # (keyword_color or None, keyword, description)
        # None → full-width continuation (slightly dimmer, starts at lx+8)
        # All description strings kept ≤36 chars to fit before right column
        act_rows = [
            ((220, 200, 90), "SCAN",  "Reveal what's in a tile."),
            (None,           "",      "  1 move used, Stress +10."),
            ((220, 200, 90), "TEND",  "Apply Rain/Compost/Sun."),
            (None,           "",      "  Known type: must match exactly."),
            (None,           "",      "  Unknown: 1-in-3 lucky chance."),
            ((220, 200, 90), "GUARD", "Protect tile for 2 seasons."),
            (None,           "",      "  Weeds can't enter guarded tiles."),
            ((220, 200, 90), "REST",  "Lower Stress by 5."),
        ]
        for kc, kw, body in act_rows:
            if kw:
                surf.blit(self.info_font.render(kw,   True, kc),              (lx + 8,      y))
                surf.blit(self.info_font.render(body, True, (175, 200, 170)), (lx + 8 + KW, y))
            else:
                surf.blit(self.info_font.render(body, True, (148, 170, 145)), (lx + 8, y))
            y += LH

        # ── RIGHT COLUMN  (x=545, all lines kept ≤44 chars) ───────────
        rx, y2 = 545, 90

        # — Plant types ————————————————————————————————————————
        surf.blit(self.menu_font.render("PLANT  TYPES", True, (200, 175, 80)), (rx, y2))
        y2 += H

        plants = [
            (FRUIT_DOT,  "Fruit",     "Rain"),
            (VEGGIE_DOT, "Vegetable", "Compost"),
            (FLOWER_DOT, "Flower",    "Sun"),
        ]
        for dot_c, pname, care in plants:
            pygame.draw.circle(surf, dot_c,           (rx + 14, y2 + 10), 9)
            pygame.draw.circle(surf, (190, 210, 185), (rx + 14, y2 + 10), 9, 1)
            surf.blit(
                self.info_font.render(f"  {pname:<11} needs  {care}", True, (175, 200, 170)),
                (rx + 26, y2)
            )
            y2 += LH
        y2 += GAP

        # — Quantum waves ——————————————————————————————————————
        surf.blit(self.menu_font.render("QUANTUM  WAVES", True, (170, 120, 230)), (rx, y2))
        y2 += H

        # None = 12px spacer between sub-sections
        # All lines ≤44 chars from rx+8 so they don't overflow at 1000px
        q_rows = [
            ((175, 200, 170), "Each Tend gets a random phase: + or -"),
            None,
            ((200, 160, 240), "BOOST  (same phase as neighbour):"),
            ((175, 200, 170), "  Nearby tile may bloom for free!"),
            None,
            ((200, 160, 240), "CANCEL  (opposite phase):"),
            ((175, 200, 170), "  50% chance your Tend action fails."),
        ]
        for row in q_rows:
            if row is None:
                y2 += 12
            else:
                color, text = row
                surf.blit(self.info_font.render(text, True, color), (rx + 8, y2))
                y2 += LH
        y2 += GAP

        # — Win & Lose —————————————————————————————————————————
        surf.blit(self.menu_font.render("WIN  &  LOSE", True, (220, 140, 80)), (rx, y2))
        y2 += H

        for color, text in [
            ((100, 210, 100), "WIN:  Bloom 80%+ of all tiles."),
            ((220, 100, 90),  "LOSE: Soil stress reaches 100."),
            ((220, 100, 90),  "LOSE: Every tile turns to weeds."),
            ((190, 190, 130), "Tip:  Guard your bloomed tiles!"),
        ]:
            surf.blit(self.info_font.render(text, True, color), (rx + 8, y2))
            y2 += LH

        # ── Play button ───────────────────────────────────────────────
        pygame.draw.line(surf, (45, 68, 40), (55, 644), (945, 644), 1)

        tip = self.info_font.render(
            "Good luck, gardener. The earth is waiting.", True, (100, 145, 95)
        )
        surf.blit(tip, tip.get_rect(centerx=500, top=652))

        mp    = pygame.mouse.get_pos()
        hover = self.play_rect.collidepoint(mp)
        btn_c = (60, 155, 55) if hover else (42, 120, 42)
        pygame.draw.rect(surf, btn_c,          self.play_rect, border_radius=6)
        pygame.draw.rect(surf, (85, 185, 80),  self.play_rect, 2, border_radius=6)
        bt = self.title_font.render(">> PLAY", True, (220, 248, 215))
        surf.blit(bt, bt.get_rect(center=self.play_rect.center))

    # ── game screen methods ───────────────────────────────────────────

    def draw_title(self, surf, st):
        surf.blit(self.title_font.render("QUANTUM GARDEN", True, INK), (GARDEN_X - 20, 55))
        pygame.draw.line(surf, FAINT,
                         (GARDEN_X - 20, 87),
                         (GARDEN_X + int(COLS * HEX_W) + 20, 87), 1)
        surf.blit(self.info_font.render(f"Season {st['turn']}", True, INK),
                  (GARDEN_X - 20, 97))
        mv_clr = ACCENT if st["moves"] > 0 else WARN
        surf.blit(self.info_font.render(f"Moves: {st['moves']}", True, mv_clr),
                  (GARDEN_X + 140, 97))

    def draw_grid(self, surf, garden):
        for r in range(ROWS):
            for c in range(COLS):
                t       = garden.grid[r][c]
                cx, cy  = hex_center(r, c)

                # Tile background
                if t.safe():             fill = GUARDED
                elif t.state == EMPTY:   fill = SOIL
                elif t.state == BLOOMED: fill = BLOOM
                else:                    fill = SEED   # SEEDED — now earthy brown

                pts = hex_points(cx, cy, HEX_R - 2)
                pygame.draw.polygon(surf, fill, pts)

                # Border
                if t.state == SEEDED:
                    border_clr, border_w = INK, 2
                elif t.state == BLOOMED:
                    border_clr, border_w = ACCENT, 2
                else:
                    border_clr, border_w = FAINT, 1
                pygame.draw.polygon(surf, border_clr, pts, border_w)

                # Content — dots now clearly Red / Green / Blue on brown SEED bg
                if t.state == SEEDED:
                    if t.known:
                        dot_clr = PLANT_DOT.get(t.plant, FAINT)
                        pygame.draw.circle(surf, dot_clr, (cx, cy), 13)
                        pygame.draw.circle(surf, INK,     (cx, cy), 13, 2)
                    else:
                        pygame.draw.circle(surf, INK, (cx, cy), 11, 2)
                elif t.state == BLOOMED:
                    pygame.draw.circle(surf, ACCENT,          (cx, cy), 13)
                    pygame.draw.circle(surf, (200, 240, 190), (cx, cy), 5)

                # Guard shield with remaining-turns counter
                if t.safe():
                    sx, sy = cx + HEX_R - 18, cy - HEX_R + 10
                    shield = [
                        (sx,     sy - 7), (sx + 8, sy - 7),
                        (sx + 8, sy + 2), (sx + 4, sy + 8), (sx, sy + 2),
                    ]
                    pygame.draw.polygon(surf, (50, 100, 200), shield)
                    pygame.draw.polygon(surf, INK, shield, 1)
                    gt = self.tiny_font.render(str(t.guard), True, (255, 255, 255))
                    surf.blit(gt, (sx + 2, sy - 4))

    def draw_stress(self, surf, stress):
        grid_bottom = GARDEN_Y + int(ROWS * HEX_R * 1.5) + HEX_R + 15
        grid_width  = int(COLS * HEX_W) + int(HEX_W / 2)

        surf.blit(self.info_font.render("Soil Stress", True, INK), (GARDEN_X - 20, grid_bottom))

        dot_y  = grid_bottom + 24
        dots   = 20
        dot_r  = 7
        gap    = grid_width / dots
        filled = int((stress / STRESS_MAX) * dots)

        for i in range(dots):
            dx = int(GARDEN_X - 20 + i * gap + gap / 2)
            if i < filled:
                clr = WARN if stress > 60 else ((200, 170, 60) if stress > 30 else ACCENT)
                pygame.draw.circle(surf, clr,   (dx, dot_y), dot_r)
            else:
                pygame.draw.circle(surf, FAINT, (dx, dot_y), dot_r, 1)

        surf.blit(
            self.info_font.render(f"{stress}/{STRESS_MAX}", True, INK),
            (GARDEN_X - 20 + grid_width + 10, dot_y - 8)
        )

    def draw_menu(self, surf, active, show_care):
        surf.blit(self.title_font.render("Actions", True, INK), (self.menu_x, 120))
        pygame.draw.line(surf, FAINT, (self.menu_x, 150), (self.menu_x + 180, 150), 1)

        y  = self.menu_y
        mp = pygame.mouse.get_pos()

        for item in self.menu_items:
            hover     = pygame.Rect(self.menu_x, y, 250, 28).collidepoint(mp)
            is_active = active == item["key"]
            clr    = ACCENT if is_active else (HIGHLIGHT if hover else INK)
            prefix = "> " if is_active else "  "
            surf.blit(self.menu_font.render(prefix + item["label"], True, clr), (self.menu_x, y))
            surf.blit(self.tiny_font.render(item["hint"], True, FAINT),         (self.menu_x + 14, y + 18))
            y += 44

        if show_care:
            y += 18
            surf.blit(self.info_font.render("Choose care:", True, FAINT), (self.menu_x, y))
            y += 24
            for item in self.care_items:
                hover = pygame.Rect(self.menu_x, y, 250, 26).collidepoint(mp)
                clr   = HIGHLIGHT if hover else INK
                pygame.draw.circle(surf, item["dot"], (self.menu_x + 16, y + 10), 7)
                pygame.draw.circle(surf, INK,         (self.menu_x + 16, y + 10), 7, 1)
                surf.blit(self.menu_font.render(f"  {item['label']}", True, clr),
                          (self.menu_x + 26, y - 2))
                y += 32

    def draw_stats(self, surf, st):
        x, y = self.menu_x, 500
        pygame.draw.line(surf, FAINT, (x, y), (x + 180, y), 1)
        y += 12
        for line in [
            f"Bloomed:  {st['bloomed']}",
            f"Growing:  {st['seeded']}",
            f"Empty:    {st['empty']}",
        ]:
            surf.blit(self.info_font.render(line, True, INK), (x, y))
            y += 20
        y += 8
        pct = int((st["bloomed"] / st["total"]) * 100) if st["total"] > 0 else 0
        clr = ACCENT if pct >= int(WIN_GOAL * 100) else INK
        surf.blit(self.info_font.render(f"Progress: {pct}% / {int(WIN_GOAL * 100)}%", True, clr), (x, y))

    def draw_end_turn(self, surf):
        mp    = pygame.mouse.get_pos()
        hover = self.end_rect.collidepoint(mp)
        clr   = HIGHLIGHT if hover else INK
        txt   = self.menu_font.render("Next Season >>", True, clr)
        surf.blit(txt, (self.end_rect.x, self.end_rect.y))
        uy = self.end_rect.y + txt.get_height() + 2
        pygame.draw.line(surf, clr,
                         (self.end_rect.x, uy),
                         (self.end_rect.x + txt.get_width(), uy), 1)

    def draw_msg(self, surf):
        if self.msg_life > 0:
            self.msg_life -= 1
            grid_bottom = GARDEN_Y + int(ROWS * HEX_R * 1.5) + HEX_R + 90
            surf.blit(self.info_font.render(self.msg, True, INK), (GARDEN_X - 20, grid_bottom))

    def draw_end_screen(self, surf, won):
        ov = pygame.Surface((SCREEN_W, SCREEN_H), pygame.SRCALPHA)
        ov.fill((245, 242, 235, 225))
        surf.blit(ov, (0, 0))

        if won:
            t1 = self.title_font.render("Garden Restored.", True, ACCENT)
            t2 = self.info_font.render("The soil lives again.", True, INK)
        else:
            t1 = self.title_font.render("Garden Withered.", True, WARN)
            t2 = self.info_font.render("The land could not recover.", True, INK)

        surf.blit(t1, t1.get_rect(center=(SCREEN_W // 2, 340)))
        surf.blit(t2, t2.get_rect(center=(SCREEN_W // 2, 380)))

        mp    = pygame.mouse.get_pos()
        hover = self.retry_rect.collidepoint(mp)
        clr   = HIGHLIGHT if hover else INK
        rt    = self.menu_font.render("[ Try Again ]", True, clr)
        surf.blit(rt, rt.get_rect(center=self.retry_rect.center))