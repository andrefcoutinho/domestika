import pygame
import settings

class HUD:
    def __init__(self):
        self.font_sm = pygame.font.SysFont("arial", settings.UI_FONT_SIZE_SMALL, bold=True)
        self.font_md = pygame.font.SysFont("arial", settings.UI_FONT_SIZE_MEDIUM, bold=True)

    def draw(self, surface, player, level_num: int, boss=None, boss_name="BOSS"):
        # Semi-transparent HUD background bar
        bar_surf = pygame.Surface((settings.WIDTH, settings.HUD_HEIGHT), pygame.SRCALPHA)
        bar_surf.fill((0, 0, 0, 160))
        surface.blit(bar_surf, (0, 0))

        # --- HP bar ---
        hp_ratio  = max(0, player.hp / settings.PLAYER_MAX_HP)
        bar_x, bar_y, bar_w, bar_h = 10, 10, 160, 18
        # Background
        pygame.draw.rect(surface, (60, 10, 10), (bar_x, bar_y, bar_w, bar_h), border_radius=4)
        # Fill
        fill_color = (220, 40, 40) if hp_ratio > 0.3 else (255, 100, 0)
        pygame.draw.rect(surface, fill_color,
                         (bar_x, bar_y, int(bar_w * hp_ratio), bar_h), border_radius=4)
        # Border
        pygame.draw.rect(surface, (200, 200, 200), (bar_x, bar_y, bar_w, bar_h), 2, border_radius=4)
        # HP label
        hp_label = self.font_sm.render(f"HP {player.hp}", True, settings.WHITE)
        surface.blit(hp_label, (bar_x + bar_w + 6, bar_y))

        # --- Lives (small orange circles) ---
        for i in range(player.lives):
            cx = 10 + i * 26
            cy = bar_y + bar_h + 10
            pygame.draw.circle(surface, (230, 110, 0), (cx + 10, cy), 8)
            pygame.draw.circle(surface, (255, 180, 50), (cx + 7, cy - 3), 3)  # shine

        # --- Level name ---
        theme = settings.LEVEL_THEMES.get(level_num, {})
        lvl_text = self.font_sm.render(
            f"LEVEL {level_num} — {theme.get('name', '')}",
            True, theme.get("accent", settings.WHITE)
        )
        surface.blit(lvl_text, lvl_text.get_rect(centerx=settings.WIDTH // 2, y=14))

        # --- Score ---
        score_text = self.font_sm.render(f"SCORE {player.score:06d}", True, settings.YELLOW)
        surface.blit(score_text, score_text.get_rect(right=settings.WIDTH - 10, y=14))

        # --- Boss HP bar (if boss provided) ---
        if boss is not None:
            self._draw_boss_bar(surface, boss, boss_name)

    def _draw_boss_bar(self, surface, boss, boss_name="BOSS"):
        bw, bh = 400, 22
        bx = (settings.WIDTH - bw) // 2
        by = settings.HEIGHT - bh - 10
        ratio = max(0, boss.hp / boss.max_hp)

        # Bar colors per boss
        if boss_name == "CELL":
            bar_color  = (60, 200, 60) if ratio > 0.5 else (255, 50, 50)
            lbl_color  = (140, 255, 140)
            bdr_color  = (100, 220, 100)
        elif boss_name == "FRIEZA":
            bar_color  = (200, 50, 220) if ratio > 0.5 else (255, 50, 50)
            lbl_color  = (220, 150, 255)
            bdr_color  = (200, 150, 220)
        else:  # Beerus
            bar_color  = (200, 140, 20) if ratio > 0.5 else (255, 50, 50)
            lbl_color  = (255, 210, 80)
            bdr_color  = (220, 180, 60)

        pygame.draw.rect(surface, (20, 10, 30), (bx, by, bw, bh), border_radius=5)
        pygame.draw.rect(surface, bar_color,
                         (bx, by, int(bw * ratio), bh), border_radius=5)
        pygame.draw.rect(surface, bdr_color, (bx, by, bw, bh), 2, border_radius=5)

        label = self.font_sm.render(boss_name, True, lbl_color)
        surface.blit(label, label.get_rect(centerx=settings.WIDTH//2, bottom=by - 2))
