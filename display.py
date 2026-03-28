# display.py - Minimalist hex rendering

import pygame
import math
from settings import *

# Hex geometry helpers
HEX_W = math.sqrt(3) * HEX_R
HEX_H = 2 * HEX_R


def hex_center(r, c):
    """Get pixel center of hex at grid position (r, c)."""
    x = GARDEN_X + c * HEX_W
    if r % 2 == 1:
        x += HEX_W / 2  # offset odd rows
    y = GARDEN_Y + r * (HEX_R * 1.5)
    return (int(x), int(y))


def hex_points(cx, cy, radius):
    """Get 6 vertices of a pointy-top hexagon."""
    pts = []
    for i in range(6):
        angle = math.radians(60 * i - 30)
        px = cx + radius * math.cos(angle)
        py = cy + radius * math.sin(angle)
        pts.append((px, py))
    return pts


def point_in_hex(mx, my, cx, cy, radius):
    """Check if point is inside hexagon (approximate with distance)."""
    dx = abs(mx - cx)
    dy = abs(my - cy)
    if dx > radius or dy > radius:
        return False
    return (dx * dx + dy * dy) <= radius * radius * 1.1


class Display:
    def __init__(self):
        pygame.font.init()
        self.title_font = pygame.font.SysFont("Courier New", 26, bold=True)
        self.menu_font = pygame.font.SysFont("Courier New", 20)
        self.info_font = pygame.font.SysFont("Courier New", 16)
        self.tiny_font = pygame.font.SysFont("Courier New", 13)
        self.hex_font = pygame.font.SysFont("Courier New", 18, bold=True)

        # Menu items - clean text, no brackets
        self.menu_items = [
            {"key": ACT_SCAN, "label": "Scan"},
            {"key": ACT_TEND, "label": "Tend"},
            {"key": ACT_GUARD, "label": "Guard"},
            {"key": ACT_REST, "label": "Rest"},
        ]
        # Care items with matching plant info
        self.care_items = [
            {"key": "Rain", "label": "Rain", "dot": FRUIT_DOT},
            {"key": "Compost", "label": "Compost", "dot": VEGGIE_DOT},
            {"key": "Sun", "label": "Sun", "dot": FLOWER_DOT},
        ]
        self.menu_x = 30
        self.menu_y = 170

        self.end_rect = pygame.Rect(30, 660, 250, 30)
        self.retry_rect = pygame.Rect(SCREEN_W // 2 - 100, 420, 200, 45)

        self.msg = ""
        self.msg_life = 0

    def flash(self, text, dur=90):
        self.msg = text
        self.msg_life = dur

    # --- Hit detection ---

    def menu_hit(self, mpos):
        mx, my = mpos
        if mx < self.menu_x or mx > self.menu_x + 250:
            return None
        y = self.menu_y
        for item in self.menu_items:
            r = pygame.Rect(self.menu_x, y, 250, 28)
            if r.collidepoint(mpos):
                return item["key"]
            y += 34
        return None

    def care_hit(self, mpos):
        mx, my = mpos
        if mx < self.menu_x or mx > self.menu_x + 250:
            return None
        y = self.menu_y + len(self.menu_items) * 34 + 55
        for item in self.care_items:
            r = pygame.Rect(self.menu_x, y, 250, 28)
            if r.collidepoint(mpos):
                return item["key"]
            y += 32
        return None

    def end_hit(self, mpos):
        return self.end_rect.collidepoint(mpos)

    def retry_hit(self, mpos):
        return self.retry_rect.collidepoint(mpos)

    def tile_at(self, mpos):
        """Find which hex tile was clicked."""
        mx, my = mpos
        best = None
        best_dist = float('inf')
        for r in range(ROWS):
            for c in range(COLS):
                cx, cy = hex_center(r, c)
                dist = (mx - cx) ** 2 + (my - cy) ** 2
                if dist < best_dist and point_in_hex(mx, my, cx, cy, HEX_R):
                    best_dist = dist
                    best = (r, c)
        return best

    # --- Rendering ---

    def draw_title(self, surf, st):
        t = self.title_font.render("QUANTUM GARDEN", True, INK)
        surf.blit(t, (GARDEN_X - 20, 55))

        pygame.draw.line(surf, FAINT, (GARDEN_X - 20, 87), (GARDEN_X + int(COLS * HEX_W) + 20, 87), 1)

        turn = self.info_font.render(f"Season {st['turn']}", True, INK)
        surf.blit(turn, (GARDEN_X - 20, 97))

        moves = self.info_font.render(f"Moves: {st['moves']}", True, ACCENT if st['moves'] > 0 else WARN)
        surf.blit(moves, (GARDEN_X + 140, 97))

    def draw_grid(self, surf, garden):
        """Draw hexagonal garden tiles with offset rows."""
        for r in range(ROWS):
            for c in range(COLS):
                t = garden.grid[r][c]
                cx, cy = hex_center(r, c)

                # Fill color
                if t.safe():
                    fill = GUARDED
                elif t.state == EMPTY:
                    fill = SOIL
                elif t.state == BLOOMED:
                    fill = BLOOM
                elif t.state == WITHERED:
                    fill = WILT
                elif t.state == SEEDED:
                    fill = SEED

                # Draw hex
                pts = hex_points(cx, cy, HEX_R - 2)
                pygame.draw.polygon(surf, fill, pts)

                # Border
                if t.state == SEEDED:
                    border_clr = INK
                    border_w = 2
                elif t.state == BLOOMED:
                    border_clr = ACCENT
                    border_w = 2
                elif t.state == WITHERED:
                    border_clr = (140, 130, 120)
                    border_w = 1
                else:
                    border_clr = FAINT
                    border_w = 1
                pygame.draw.polygon(surf, border_clr, pts, border_w)

                # Content
                if t.state == SEEDED:
                    if t.known:
                        # Colored dot showing type
                        dot_clr = PLANT_DOT.get(t.plant, FAINT)
                        pygame.draw.circle(surf, dot_clr, (cx, cy), 12)
                        pygame.draw.circle(surf, INK, (cx, cy), 12, 2)
                    else:
                        # Unknown - small empty circle
                        pygame.draw.circle(surf, INK, (cx, cy), 10, 2)

                elif t.state == BLOOMED:
                    # Filled green circle with inner dot
                    pygame.draw.circle(surf, ACCENT, (cx, cy), 13)
                    pygame.draw.circle(surf, (200, 240, 190), (cx, cy), 5)

                elif t.state == WITHERED:
                    # X marks
                    pygame.draw.line(surf, (130, 115, 100), (cx - 10, cy - 10), (cx + 10, cy + 10), 2)
                    pygame.draw.line(surf, (130, 115, 100), (cx + 10, cy - 10), (cx - 10, cy + 10), 2)

                # Guard indicator
                if t.safe():
                    gt = self.tiny_font.render(f"g{t.guard}", True, HIGHLIGHT)
                    surf.blit(gt, (cx - 10, cy - HEX_R + 5))

    def draw_stress(self, surf, stress):
        """Stress as dot row below the hex grid."""
        grid_bottom = GARDEN_Y + int(ROWS * HEX_R * 1.5) + HEX_R + 15
        grid_width = int(COLS * HEX_W) + int(HEX_W / 2)

        label = self.info_font.render("Soil Stress", True, INK)
        surf.blit(label, (GARDEN_X - 20, grid_bottom))

        dot_y = grid_bottom + 24
        dots = 20
        dot_r = 7
        gap = grid_width / dots
        filled = int((stress / STRESS_MAX) * dots)

        for i in range(dots):
            dx = int(GARDEN_X - 20 + i * gap + gap / 2)
            if i < filled:
                if stress > 60:
                    clr = WARN
                elif stress > 30:
                    clr = (200, 170, 60)
                else:
                    clr = ACCENT
                pygame.draw.circle(surf, clr, (dx, dot_y), dot_r)
            else:
                pygame.draw.circle(surf, FAINT, (dx, dot_y), dot_r, 1)

        val = self.info_font.render(f"{stress}/{STRESS_MAX}", True, INK)
        surf.blit(val, (GARDEN_X - 20 + grid_width + 10, dot_y - 8))

    def draw_menu(self, surf, active, show_care):
        """Text menu on the left."""
        hdr = self.title_font.render("Actions", True, INK)
        surf.blit(hdr, (self.menu_x, 120))
        pygame.draw.line(surf, FAINT, (self.menu_x, 150), (self.menu_x + 180, 150), 1)

        y = self.menu_y
        mp = pygame.mouse.get_pos()

        for item in self.menu_items:
            r = pygame.Rect(self.menu_x, y, 250, 28)
            hover = r.collidepoint(mp)
            is_active = (active == item["key"])

            if is_active:
                clr = ACCENT
                prefix = "> "
            elif hover:
                clr = HIGHLIGHT
                prefix = "  "
            else:
                clr = INK
                prefix = "  "

            txt = self.menu_font.render(prefix + item["label"], True, clr)
            surf.blit(txt, (self.menu_x, y))
            y += 34

        # Care submenu with colored dots
        if show_care:
            y += 18
            sub = self.info_font.render("Choose care:", True, FAINT)
            surf.blit(sub, (self.menu_x, y))
            y += 24
            for item in self.care_items:
                r = pygame.Rect(self.menu_x, y, 250, 26)
                hover = r.collidepoint(mp)
                clr = HIGHLIGHT if hover else INK

                # Colored dot matching the grid dots
                pygame.draw.circle(surf, item["dot"], (self.menu_x + 16, y + 10), 7)
                pygame.draw.circle(surf, INK, (self.menu_x + 16, y + 10), 7, 1)

                txt = self.menu_font.render(f"  {item['label']}", True, clr)
                surf.blit(txt, (self.menu_x + 26, y - 2))
                y += 32

    def draw_stats(self, surf, st):
        """Stats on the left panel."""
        x = self.menu_x
        y = 500

        pygame.draw.line(surf, FAINT, (x, y), (x + 180, y), 1)
        y += 12

        lines = [
            f"Bloomed:  {st['bloomed']}",
            f"Growing:  {st['seeded']}",
            f"Withered: {st['withered']}",
            f"Empty:    {st['empty']}",
        ]
        for line in lines:
            t = self.info_font.render(line, True, INK)
            surf.blit(t, (x, y))
            y += 20

        y += 8
        pct = int((st['bloomed'] / st['total']) * 100) if st['total'] > 0 else 0
        goal = self.info_font.render(f"Progress: {pct}% / {int(WIN_GOAL * 100)}%", True,
                                      ACCENT if pct >= int(WIN_GOAL * 100) else INK)
        surf.blit(goal, (x, y))

    def draw_end_turn(self, surf):
        mp = pygame.mouse.get_pos()
        hover = self.end_rect.collidepoint(mp)
        clr = HIGHLIGHT if hover else INK
        txt = self.menu_font.render("Next Season >>", True, clr)
        surf.blit(txt, (self.end_rect.x, self.end_rect.y))
        tw = txt.get_width()
        uy = self.end_rect.y + txt.get_height() + 2
        pygame.draw.line(surf, clr, (self.end_rect.x, uy), (self.end_rect.x + tw, uy), 1)

    def draw_msg(self, surf):
        if self.msg_life > 0:
            self.msg_life -= 1
            grid_bottom = GARDEN_Y + int(ROWS * HEX_R * 1.5) + HEX_R + 90
            t = self.info_font.render(self.msg, True, INK)
            surf.blit(t, (GARDEN_X - 20, grid_bottom))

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

        mp = pygame.mouse.get_pos()
        hover = self.retry_rect.collidepoint(mp)
        clr = HIGHLIGHT if hover else INK
        rt = self.menu_font.render("[ Try Again ]", True, clr)
        surf.blit(rt, rt.get_rect(center=self.retry_rect.center))
