# run.py - Quantum Garden

import pygame
import sys
import random
from settings import *
from garden import Garden
from effects import flip_phase, wave_check, ripple_bloom, clear_waves
from display import Display


def try_tend(garden, r, c, care):
    """Tend a tile with wave interference logic. Returns a message string.

    FIX 1: Guard against non-seeded tiles — returns a clear message instead
            of silently doing nothing or crashing.
    FIX 2: Guard against moves_left <= 0 before manually decrementing in the
            cancel branch (previously could go to -1).
    FIX 3: Phase is only assigned when an action is actually used.
    FIX 4: garden._check() called after ripple_bloom so a chain-bloom win is
            detected immediately rather than on the next action.
    """
    tile = garden.at(r, c)

    # Guard: only seeded tiles can be tended
    if tile.state != SEEDED:
        return f"That tile is not seeded — nothing to tend!"

    # Guard: checked in game loop too, but be safe here as well
    if garden.moves_left <= 0:
        return "No moves left! Press Next Season."

    phase = flip_phase()
    wave  = wave_check(garden, r, c, phase)

    # Destructive interference — 50% chance of full failure
    if wave == "cancel" and random.random() < 0.5:
        garden.moves_left  -= 1
        garden.grid[r][c].phase = phase
        return f"Waves cancelled! ({phase})"

    ok = garden.do_tend(r, c, care)
    garden.grid[r][c].phase = phase   # set only after a real action attempt

    if ok:
        msg = f"Bloomed with {care}! ({phase})"
        if wave == "boost":
            extra = ripple_bloom(garden, r, c)
            if extra:
                garden._check()   # FIX: detect win immediately after chain bloom
                msg += " Chain bloom!"
        return msg
    else:
        if tile.known:
            return f"Wrong care! This {tile.plant} needs {PLANT_CARE.get(tile.plant, '?')}"
        return f"No match ({phase}) — try scanning first"


def run():
    pygame.init()
    screen = pygame.display.set_mode((SCREEN_W, SCREEN_H))
    pygame.display.set_caption("Quantum Garden")
    clock = pygame.time.Clock()

    garden    = Garden()
    disp      = Display()
    action    = None
    care_pick = None
    show_intro = True

    while True:
        for ev in pygame.event.get():
            if ev.type == pygame.QUIT:
                pygame.quit()
                sys.exit()

            if ev.type == pygame.MOUSEBUTTONDOWN and ev.button == 1:
                mp = pygame.mouse.get_pos()

                # ── Intro screen ──────────────────────────────────────
                if show_intro:
                    if disp.play_hit(mp):
                        show_intro = False
                    continue

                # ── End screen ────────────────────────────────────────
                if garden.lost or garden.won:
                    if disp.retry_hit(mp):
                        garden    = Garden()
                        action    = None
                        care_pick = None
                    continue

                # ── Menu buttons ──────────────────────────────────────
                clicked = disp.menu_hit(mp)
                if clicked:
                    if clicked == ACT_REST:
                        if garden.do_rest():
                            disp.flash("Soil rested. Stress -5")
                        else:
                            disp.flash("No moves left!")
                        action = None
                    elif clicked != action:
                        action    = clicked
                        care_pick = None
                    continue

                # ── Care submenu ──────────────────────────────────────
                if action == ACT_TEND:
                    cp = disp.care_hit(mp)
                    if cp:
                        care_pick = cp
                        continue

                # ── Next Season ───────────────────────────────────────
                if disp.end_hit(mp):
                    clear_waves(garden)
                    garden.next_turn()
                    action    = None
                    care_pick = None
                    disp.flash(f"Season {garden.turn} begins — weeds spread!")
                    continue

                # ── Tile click ────────────────────────────────────────
                pos = disp.tile_at(mp)
                if pos and action:

                    # FIX: give a clear message instead of silent fail / wrong output
                    if garden.moves_left <= 0:
                        disp.flash("No moves left! Press Next Season.")
                        continue

                    r, c = pos

                    if action == ACT_SCAN:
                        result = garden.do_scan(r, c)
                        if result:
                            disp.flash(f"It's a {result}! Stress +10")
                        else:
                            # FIX: give a helpful message based on actual tile state
                            t = garden.at(r, c)
                            if t.state != SEEDED:
                                disp.flash("Nothing to scan — tile is not seeded.")
                            elif t.known:
                                disp.flash(f"Already scanned! It's a {t.plant}.")
                            else:
                                disp.flash("Can't scan this tile.")
                        action = None

                    elif action == ACT_TEND:
                        if care_pick:
                            disp.flash(try_tend(garden, r, c, care_pick))
                            action    = None
                            care_pick = None
                        else:
                            disp.flash("Pick care type first (Rain / Compost / Sun)")

                    elif action == ACT_GUARD:
                        if garden.do_guard(r, c):
                            disp.flash(f"Tile protected for {GUARD_DUR} seasons")
                        else:
                            t = garden.at(r, c)
                            if t.safe():
                                disp.flash("Already guarded!")
                            else:
                                disp.flash("Can't guard this tile.")
                        action = None

        # ── Render ────────────────────────────────────────────────────
        screen.fill(BG)

        if show_intro:
            disp.draw_intro(screen)
        else:
            st = garden.info()
            disp.draw_title(screen, st)
            disp.draw_grid(screen, garden)
            disp.draw_stress(screen, garden.stress)
            disp.draw_menu(screen, action, action == ACT_TEND)
            disp.draw_stats(screen, st)
            disp.draw_end_turn(screen)
            disp.draw_msg(screen)

            if garden.lost or garden.won:
                disp.draw_end_screen(screen, garden.won)

        pygame.display.flip()
        clock.tick(TICK_RATE)


if __name__ == "__main__":
    run()