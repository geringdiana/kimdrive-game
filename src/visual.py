import math

import pygame

from src.settings import (
    BOOST_MAX_ENERGY,
    BOOST_SPEED_MULTIPLIER,
    DARK_VIOLET,
    FINAL_RUSH_THRESHOLD,
    FONT_BIG,
    FONT_MED,
    FONT_SCRIPT_SUB,
    FONT_SCRIPT_TITLE,
    FONT_SMALL,
    HEIGHT,
    HOT_PASTEL_PINK,
    MAX_SPEED,
    PASTEL_GOLD,
    PASTEL_LAVENDER,
    PASTEL_MINT,
    PASTEL_PINK,
    START_SPEED,
    TARGET_SCORE,
    WHITE,
    WIDTH,
    load_bg,
    load_portrait,
    load_sprite,
)


class VisualUI:
    def __init__(self):
        self.road_img = load_bg("assets/images/road_bg.png")
        self.menu_bg = load_bg("assets/images/menu_bg.png")
        self.win_bg = load_bg("assets/images/win_bg.png")
        self.lose_bg = load_bg("assets/images/lose_bg.png")

        self.kim_menu = load_portrait("assets/images/kim_menu.png", 610)
        self.kim_win = load_portrait("assets/images/kim_win.png", 610)
        self.kim_lose = load_portrait("assets/images/kim_lose.png", 610)

        self.hud_heart = load_sprite("assets/images/bonus_heart.png", (30, 30), clean_white=True)
        self.hud_ticket = load_sprite("assets/images/bonus_ticket.png", (40, 28), clean_white=True)
        self.rush_glow = pygame.Surface((WIDTH, HEIGHT), pygame.SRCALPHA)

    def draw_scrolling_road(self, surface, total_scroll):
        y = int(total_scroll) % HEIGHT
        surface.blit(self.road_img, (0, y - HEIGHT))
        surface.blit(self.road_img, (0, y))

    def draw_text_centered(self, surface, text, font, color, center_x, y, max_width=None):
        surf = font.render(text, True, color)
        if max_width and surf.get_width() > max_width:
            scale = max_width / float(surf.get_width())
            surf = pygame.transform.smoothscale(
                surf,
                (int(surf.get_width() * scale), int(surf.get_height() * scale))
            )

        shadow = font.render(text, True, DARK_VIOLET)
        if max_width and shadow.get_width() > max_width:
            shadow = pygame.transform.smoothscale(shadow, surf.get_size())

        rect = surf.get_rect(centerx=center_x, top=y)
        surface.blit(shadow, (rect.x + 2, rect.y + 2))
        surface.blit(surf, rect)

    def draw_button(self, surface, text, rect, mouse_pos, base_col=PASTEL_PINK, hover_col=HOT_PASTEL_PINK):
        is_hover = rect.collidepoint(mouse_pos)
        col = hover_col if is_hover else base_col

        pygame.draw.rect(surface, DARK_VIOLET, rect.inflate(6, 6), border_radius=18)
        pygame.draw.rect(surface, col, rect, border_radius=15)
        pygame.draw.rect(surface, WHITE, rect, width=2, border_radius=15)

        txt = FONT_MED.render(text, True, DARK_VIOLET)
        surface.blit(txt, txt.get_rect(center=rect.center))
        return is_hover

    def draw_glass_card(self, surface, rect, border_col, alpha=195):
        box = pygame.Surface((rect.width, rect.height), pygame.SRCALPHA)
        pygame.draw.rect(box, (36, 22, 56, alpha), (0, 0, rect.width, rect.height), border_radius=24)
        pygame.draw.rect(box, border_col, (0, 0, rect.width, rect.height), width=2, border_radius=24)
        surface.blit(box, rect.topleft)

    def _draw_speedometer_gauge(self, surface, x, y, width, height, speed):
        cx, cy = x + 16, y + height // 2 + 3
        r = 13

        pygame.draw.arc(surface, PASTEL_LAVENDER, (cx - r, cy - r, r * 2, r * 2), 0, math.pi, 3)

        top_speed = MAX_SPEED * BOOST_SPEED_MULTIPLIER
        ratio = max(0.0, min(1.0, (speed - START_SPEED) / (top_speed - START_SPEED)))
        needle_angle = math.pi * (1.0 - ratio)
        nx = cx + int(math.cos(needle_angle) * (r - 2))
        ny = cy - int(math.sin(needle_angle) * (r - 2))

        pygame.draw.line(surface, HOT_PASTEL_PINK, (cx, cy), (nx, ny), 3)
        pygame.draw.circle(surface, WHITE, (cx, cy), 3)

        bar_x = x + 40
        bar_w = width - 40
        bar_rect = pygame.Rect(bar_x, y, bar_w, height)
        pygame.draw.rect(surface, (24, 14, 40), bar_rect, border_radius=10)
        pygame.draw.rect(surface, PASTEL_LAVENDER, bar_rect, width=2, border_radius=10)

        fill_w = max(14, int((bar_w - 6) * ratio))
        if ratio < 0.45:
            fill_col = PASTEL_MINT
        elif ratio < 0.78:
            fill_col = PASTEL_GOLD
        else:
            fill_col = HOT_PASTEL_PINK

        fill_rect = pygame.Rect(bar_x + 3, y + 3, fill_w, height - 6)
        pygame.draw.rect(surface, fill_col, fill_rect, border_radius=7)

        for step in range(1, 5):
            tick_x = bar_x + int(bar_w * (step / 5.0))
            pygame.draw.line(surface, DARK_VIOLET, (tick_x, y + 3), (tick_x, y + height - 4), 2)

    def draw_hud(
        self,
        surface,
        lives,
        max_lives,
        time_left,
        score,
        target_score,
        speed,
        boost_energy,
        is_boosting,
        combo=1,
        is_final_rush=False
    ):
        if is_final_rush:
            pulse = int(75 + 65 * math.sin(pygame.time.get_ticks() * 0.015))
            self.rush_glow.fill((0, 0, 0, 0))
            pygame.draw.rect(self.rush_glow, (*HOT_PASTEL_PINK, pulse), (0, 0, WIDTH, HEIGHT), width=18)
            surface.blit(self.rush_glow, (0, 0))
            self.draw_text_centered(
                surface,
                "ФИНАЛЬНЫЙ РЫВОК!",
                FONT_MED,
                HOT_PASTEL_PINK,
                WIDTH // 2,
                22
            )

        self.draw_glass_card(surface, pygame.Rect(20, 20, 315, 118), PASTEL_PINK, 205)
        lbl_lives = FONT_MED.render("ЖИЗНИ:", True, PASTEL_PINK)
        surface.blit(lbl_lives, (38, 32))

        for i in range(max_lives):
            hx = 132 + i * 35
            if i < lives:
                surface.blit(self.hud_heart, (hx, 30))
            else:
                dim = self.hud_heart.copy()
                dim.set_alpha(55)
                surface.blit(dim, (hx, 30))

        surface.blit(self.hud_ticket, (38, 78))
        time_col = HOT_PASTEL_PINK if time_left <= FINAL_RUSH_THRESHOLD else PASTEL_GOLD
        time_txt = FONT_MED.render(f"ВРЕМЯ: {max(0, int(time_left))} сек", True, time_col)
        surface.blit(time_txt, (90, 80))

        if combo > 1:
            combo_rect = pygame.Rect(20, 146, 185, 38)
            self.draw_glass_card(surface, combo_rect, PASTEL_GOLD, 220)
            c_txt = FONT_MED.render(f"COMBO x{combo}!", True, PASTEL_GOLD)
            surface.blit(c_txt, c_txt.get_rect(center=combo_rect.center))

        border_col = HOT_PASTEL_PINK if is_boosting else PASTEL_MINT
        self.draw_glass_card(surface, pygame.Rect(WIDTH - 335, 20, 315, 146), border_col, 205)

        score_label = f"ОЧКИ x2: {score} / {target_score}" if is_boosting else f"ОЧКИ: {score} / {target_score}"
        score_col = PASTEL_GOLD if is_boosting else PASTEL_MINT
        score_txt = FONT_MED.render(score_label, True, score_col)
        surface.blit(score_txt, (WIDTH - 315, 30))

        self._draw_speedometer_gauge(surface, WIDTH - 315, 72, 275, 22, speed)

        boost_lbl = FONT_SMALL.render("BOOST:", True, PASTEL_GOLD if is_boosting else PASTEL_PINK)
        surface.blit(boost_lbl, (WIDTH - 315, 108))

        b_rect = pygame.Rect(WIDTH - 235, 110, 195, 18)
        pygame.draw.rect(surface, (24, 14, 40), b_rect, border_radius=8)
        pygame.draw.rect(surface, HOT_PASTEL_PINK, b_rect, width=2, border_radius=8)

        b_fill = int((b_rect.width - 4) * (boost_energy / BOOST_MAX_ENERGY))
        if b_fill > 4:
            b_col = PASTEL_GOLD if is_boosting else HOT_PASTEL_PINK
            pygame.draw.rect(
                surface,
                b_col,
                (b_rect.x + 2, b_rect.y + 2, b_fill, b_rect.height - 4),
                border_radius=6
            )
    def draw_menu(self, surface, mouse_pos, show_help, buttons, high_score):
        surface.blit(self.menu_bg, (0, 0))

        bob_y = int(math.sin(pygame.time.get_ticks() * 0.004) * 5)
        surface.blit(self.kim_menu, self.kim_menu.get_rect(bottomright=(WIDTH - 65, HEIGHT - 10 + bob_y)))

        card = pygame.Rect(65, 70, 500, 445)
        self.draw_glass_card(surface, card, PASTEL_PINK, 195)

        self.draw_text_centered(surface, "Kim Drive", FONT_SCRIPT_TITLE, PASTEL_PINK, card.centerx, 92, max_width=450)
        self.draw_text_centered(surface, "Neon Sunset Gala", FONT_SCRIPT_SUB, PASTEL_MINT, card.centerx, 165, max_width=450)
        self.draw_text_centered(surface, f"Лучший рекорд: {high_score}", FONT_SMALL, PASTEL_GOLD, card.centerx, 205, max_width=450)

        self.draw_button(surface, "СТАРТ ГОНКИ", buttons["start"], mouse_pos)
        self.draw_button(surface, "ПРАВИЛА И УПРАВЛЕНИЕ", buttons["help"], mouse_pos, PASTEL_LAVENDER, PASTEL_MINT)
        self.draw_button(surface, "ВЫХОД", buttons["exit"], mouse_pos)

        if show_help:
            help_rect = pygame.Rect(65, 530, 620, 172)
            self.draw_glass_card(surface, help_rect, PASTEL_MINT, 230)
            max_line_w = help_rect.width - 36
            lines = [
                ("Стрелки / A, D — рулить | SHIFT / W — Glam Boost (x2 очки!)", WHITE),
                ("ПРОБЕЛ / ЛКМ — стрелять по папарацци (серия даёт COMBO!)", HOT_PASTEL_PINK),
                ("VIP-билет: +6 сек и заряд Boost | Сердце: +1 жизнь | P: Пауза", PASTEL_GOLD),
                (f"Цель: доехать до финиша и набрать от {TARGET_SCORE} очков!", PASTEL_MINT),
            ]
            for idx, (txt, col) in enumerate(lines):
                line_surf = FONT_SMALL.render(txt, True, col)
                if line_surf.get_width() > max_line_w:
                    scale = max_line_w / float(line_surf.get_width())
                    line_surf = pygame.transform.smoothscale(
                        line_surf,
                        (int(line_surf.get_width() * scale), int(line_surf.get_height() * scale))
                    )
                surface.blit(line_surf, (help_rect.x + 18, 544 + idx * 38))

    def draw_pause(self, surface, mouse_pos, buttons):
        dim = pygame.Surface((WIDTH, HEIGHT), pygame.SRCALPHA)
        dim.fill((25, 14, 42, 130))
        surface.blit(dim, (0, 0))

        card = pygame.Rect(WIDTH // 2 - 240, HEIGHT // 2 - 170, 480, 340)
        self.draw_glass_card(surface, card, PASTEL_GOLD, 225)

        self.draw_text_centered(surface, "Пауза", FONT_SCRIPT_TITLE, PASTEL_GOLD, card.centerx, card.y + 24, max_width=420)
        self.draw_text_centered(surface, "Гонка приостановлена", FONT_SCRIPT_SUB, PASTEL_LAVENDER, card.centerx, card.y + 92, max_width=420)

        self.draw_button(surface, "ПРОДОЛЖИТЬ", buttons["pause_resume"], mouse_pos, PASTEL_MINT, PASTEL_GOLD)
        self.draw_button(surface, "ВЫЙТИ В ГЛАВНОЕ МЕНЮ", buttons["pause_menu"], mouse_pos, PASTEL_PINK, HOT_PASTEL_PINK)

    def draw_win(self, surface, score, high_score, is_new_record, mouse_pos, buttons):
        surface.blit(self.win_bg, (0, 0))
        surface.blit(self.kim_win, self.kim_win.get_rect(bottomright=(WIDTH - 65, HEIGHT - 10)))

        card = pygame.Rect(65, 100, 560, 445)
        self.draw_glass_card(surface, card, PASTEL_GOLD, 195)

        self.draw_text_centered(surface, "Ты на Гала-вечере!", FONT_SCRIPT_TITLE, PASTEL_GOLD, card.centerx, 122, max_width=510)
        self.draw_text_centered(surface, f"Итоговый счёт: {score}", FONT_BIG, PASTEL_PINK, card.centerx, 202, max_width=510)
        rec_text = f"НОВЫЙ РЕКОРД: {high_score}!" if is_new_record else f"Лучший рекорд: {high_score}"
        rec_col = PASTEL_MINT if is_new_record else PASTEL_GOLD
        self.draw_text_centered(surface, rec_text, FONT_MED, rec_col, card.centerx, 255, max_width=510)
        self.draw_text_centered(surface, "Папарацци позади, красная дорожка твоя!", FONT_SMALL, WHITE, card.centerx, 298, max_width=510)

        self.draw_button(surface, "НАЧАТЬ ЗАНОВО", buttons["restart"], mouse_pos, PASTEL_GOLD, PASTEL_PINK)
        self.draw_button(surface, "В ГЛАВНОЕ МЕНЮ", buttons["to_menu"], mouse_pos, PASTEL_LAVENDER, PASTEL_MINT)

    def draw_gameover(self, surface, reason, score, high_score, is_new_record, mouse_pos, buttons):
        surface.blit(self.lose_bg, (0, 0))
        surface.blit(self.kim_lose, self.kim_lose.get_rect(bottomleft=(25, HEIGHT - 10)))

        card = pygame.Rect(WIDTH // 2 - 260, 110, 520, 445)
        self.draw_glass_card(surface, card, HOT_PASTEL_PINK, 205)

        self.draw_text_centered(surface, "Опоздала на показ", FONT_SCRIPT_TITLE, HOT_PASTEL_PINK, card.centerx, 132, max_width=480)
        self.draw_text_centered(surface, reason, FONT_SCRIPT_SUB, PASTEL_LAVENDER, card.centerx, 210, max_width=480)
        self.draw_text_centered(surface, f"Набрано очков: {score}", FONT_BIG, WHITE, card.centerx, 260, max_width=480)
        rec_text = f"НОВЫЙ РЕКОРД: {high_score}!" if is_new_record else f"Лучший рекорд: {high_score}"
        rec_col = PASTEL_MINT if is_new_record else PASTEL_GOLD
        self.draw_text_centered(surface, rec_text, FONT_MED, rec_col, card.centerx, 312, max_width=480)

        self.draw_button(surface, "НАЧАТЬ ЗАНОВО", buttons["lose_restart"], mouse_pos, HOT_PASTEL_PINK, PASTEL_GOLD)
        self.draw_button(surface, "В ГЛАВНОЕ МЕНЮ", buttons["lose_to_menu"], mouse_pos, PASTEL_LAVENDER, PASTEL_MINT)



