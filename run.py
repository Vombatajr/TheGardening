# run.py - Quantum Garden

import pygame
import sys
import random
from settings import *
from garden import Garden
from effects import flip_phase, wave_check, ripple_bloom, clear_waves
from display import Display


def try_tend(garden, disp, r, c, care):
    """Tend with wave interference."""
    tile = garden.at(r, c)
    phase = flip_phase()
    wave = wave_check(garden, r, c, phase)

    if wave == "cancel" and random.random() < 0.5:
        garden.moves_left -= 1
        garden.grid[r][c].phase = phase
        return f"Waves cancelled! ({phase})"

    ok = garden.do_tend(r, c, care)
    garden.grid[r][c].phase = phase

    if ok:
        msg = f"Bloomed with {care}! ({phase})"
        if wave == "boost":
            extra = ripple_bloom(garden, r, c)
            if extra:
                msg += " Chain bloom!"
        return msg
    else:
        if tile.known:
            return f"Wrong! Needs {PLANT_CARE.get(tile.plant, '?')}"
        return f"No match ({phase})"


def run():
    pygame.init()
    screen = pygame.display.set_mode((SCREEN_W, SCREEN_H))
    pygame.display.set_caption("Quantum Garden")
    clock = pygame.time.Clock()

    garden = Garden()
    disp = Display()
    action = None
    care_pick = None

    while True:
        for ev in pygame.event.get():
            if ev.type == pygame.QUIT:
                pygame.quit()
                sys.exit()

            if ev.type == pygame.MOUSEBUTTONDOWN and ev.button == 1:
                mp = pygame.mouse.get_pos()

                # End screen
                if garden.lost or garden.won:
                    if disp.retry_hit(mp):
                        garden = Garden()
                        action = None
                        care_pick = None
                    continue

                # Menu click
                clicked = disp.menu_hit(mp)
                if clicked:
                    if clicked == ACT_REST:
                        if garden.do_rest():
                            disp.flash("Soil rested. Stress -5")
                        else:
                            disp.flash("No moves left")
                        action = None
                    else:
                        action = clicked
                        care_pick = None
                    continue

                # Care submenu
                if action == ACT_TEND:
                    cp = disp.care_hit(mp)
                    if cp:
                        care_pick = cp
                        continue

                # End turn
                if disp.end_hit(mp):
                    clear_waves(garden)
                    garden.next_turn()
                    action = None
                    care_pick = None
                    disp.flash(f"Season {garden.turn} begins")
                    continue

                # Tile click
                pos = disp.tile_at(mp)
                if pos and action:
                    r, c = pos

                    if action == ACT_SCAN:
                        result = garden.do_scan(r, c)
                        if result:
                            disp.flash(f"Found: {result}  (stress +10)")
                        else:
                            disp.flash("Nothing to scan")
                        action = None

                    elif action == ACT_TEND:
                        if care_pick:
                            msg = try_tend(garden, disp, r, c, care_pick)
                            disp.flash(msg)
                            action = None
                            care_pick = None
                        else:
                            disp.flash("Pick care type first")

                    elif action == ACT_GUARD:
                        if garden.do_guard(r, c):
                            disp.flash(f"Guarded for {GUARD_DUR} seasons")
                        else:
                            disp.flash("Can't guard this")
                        action = None

        # Render
        screen.fill(BG)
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
