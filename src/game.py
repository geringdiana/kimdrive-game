import json

import pygame

from src.enemies import TrafficManager
from src.player import PlayerCar
from src.settings import (
    BASE_DIR,
    BOOST_GAIN_HEART,
    BOOST_GAIN_SHOOT,
    BOOST_GAIN_TICKET,
    BOOST_SCORE_MULTIPLIER,
    BOOST_SPEED_MULTIPLIER,
    DISTANCE_SCORE_RATE,
    FINAL_RUSH_THRESHOLD,
    FPS,
    HEIGHT,
    HOT_PASTEL_PINK,
    INVULN_DURATION,
    MAX_COMBO_MULTIPLIER,
    MAX_SPEED,
    PASTEL_GOLD,
    PASTEL_MINT,
    PASTEL_PINK,
    RUSH_STAGE_DURATION,
    SCORE_HEART_BONUS,
    SCORE_RAM_BIKE,
    SCORE_SHOOT_BIKE,
    SCORE_TICKET_BONUS,
    SPEED_GROWTH_RATE,
    START_SPEED,
    START_TIME_SEC,
    TARGET_SCORE,
    TIME_TICKET_BONUS,
    WIDTH,
)
from src.sounds import SoundManager
from src.visual import VisualUI


class Game:
    def __init__(self):
        self.screen = pygame.display.set_mode((WIDTH, HEIGHT))
        pygame.display.set_caption("Kim Drive: Neon Sunset Gala")
        self.clock = pygame.time.Clock()

        self.sounds = SoundManager()
        self.ui = VisualUI()

        self.highscore_file = BASE_DIR / "data" / "highscore.json"
        self.high_score = self._load_high_score()
        self.is_new_record = False

        self.state = "MENU"
        self.show_help = False
        self.lose_reason = ""

        self.buttons = {
            "start": pygame.Rect(140, 245, 350, 62),
            "help": pygame.Rect(140, 325, 350, 62),
            "exit": pygame.Rect(140, 405, 350, 62),
            "pause_resume": pygame.Rect(WIDTH // 2 - 175, HEIGHT // 2 - 20, 350, 62),
            "pause_menu": pygame.Rect(WIDTH // 2 - 175, HEIGHT // 2 + 60, 350, 62),
            "restart": pygame.Rect(170, 355, 350, 62),
            "to_menu": pygame.Rect(170, 435, 350, 58),
            "lose_restart": pygame.Rect(WIDTH // 2 - 175, 365, 350, 62),
            "lose_to_menu": pygame.Rect(WIDTH // 2 - 175, 445, 350, 58),
        }

        self.player_group = pygame.sprite.GroupSingle()
        self.reset_race()

    def _load_high_score(self):
        try:
            if self.highscore_file.exists():
                data = json.loads(self.highscore_file.read_text(encoding="utf-8"))
                return int(data.get("high_score", 0))
        except (OSError, ValueError, json.JSONDecodeError):
            pass
        return 0

    def _save_high_score(self):
        if self.score > self.high_score:
            self.high_score = self.score
            self.is_new_record = True
            try:
                self.highscore_file.parent.mkdir(parents=True, exist_ok=True)
                self.highscore_file.write_text(
                    json.dumps({"high_score": self.high_score}, indent=2),
                    encoding="utf-8"
                )
            except OSError:
                pass

    def reset_race(self):
        self.player = PlayerCar()
        self.player_group.add(self.player)
        self.traffic = TrafficManager()
        self.total_scroll = 0.0
        self.elapsed_time = 0.0
        self.speed = START_SPEED
        self.score = 0
        self.target_score = TARGET_SCORE
        self.time_left = START_TIME_SEC
        self.score_accum = 0.0
        self.combo = 1
        self.is_new_record = False

    def run(self):
        running = True
        while running:
            dt = min(self.clock.tick(FPS) / 1000.0, 0.05)
            mouse_pos = pygame.mouse.get_pos()

            for event in pygame.event.get():
                if event.type == pygame.QUIT:
                    running = False

                if event.type == pygame.MOUSEBUTTONDOWN and event.button == 1:
                    if self.state == "MENU":
                        if self.buttons["start"].collidepoint(mouse_pos):
                            self.reset_race()
                            self.state = "PLAY"
                        elif self.buttons["help"].collidepoint(mouse_pos):
                            self.show_help = not self.show_help
                        elif self.buttons["exit"].collidepoint(mouse_pos):
                            running = False

                    elif self.state == "PLAY":
                        self.player.shoot(self.sounds)

                    elif self.state == "PAUSE":
                        if self.buttons["pause_resume"].collidepoint(mouse_pos):
                            self.state = "PLAY"
                        elif self.buttons["pause_menu"].collidepoint(mouse_pos):
                            self.state = "MENU"

                    elif self.state == "WIN":
                        if self.buttons["restart"].collidepoint(mouse_pos):
                            self.reset_race()
                            self.state = "PLAY"
                        elif self.buttons["to_menu"].collidepoint(mouse_pos):
                            self.state = "MENU"

                    elif self.state == "GAMEOVER":
                        if self.buttons["lose_restart"].collidepoint(mouse_pos):
                            self.reset_race()
                            self.state = "PLAY"
                        elif self.buttons["lose_to_menu"].collidepoint(mouse_pos):
                            self.state = "MENU"

                if event.type == pygame.KEYDOWN:
                    if event.key == pygame.K_ESCAPE:
                        if self.state == "PLAY":
                            self.state = "PAUSE"
                        elif self.state == "PAUSE":
                            self.state = "PLAY"
                        else:
                            running = False
                    elif event.key == pygame.K_p and self.state in ("PLAY", "PAUSE"):
                        self.state = "PAUSE" if self.state == "PLAY" else "PLAY"
                    elif event.key == pygame.K_SPACE and self.state == "PLAY":
                        self.player.shoot(self.sounds)

            if self.state == "MENU":
                self.ui.draw_menu(self.screen, mouse_pos, self.show_help, self.buttons, self.high_score)

            elif self.state == "PLAY":
                self.update_play(dt)
                self.draw_play()

            elif self.state == "PAUSE":
                self.draw_play()
                self.ui.draw_pause(self.screen, mouse_pos, self.buttons)

            elif self.state == "WIN":
                self.ui.draw_win(
                    self.screen, self.score, self.high_score,
                    self.is_new_record, mouse_pos, self.buttons
                )

            elif self.state == "GAMEOVER":
                self.ui.draw_gameover(
                    self.screen, self.lose_reason, self.score,
                    self.high_score, self.is_new_record, mouse_pos, self.buttons
                )

            pygame.display.flip()

        pygame.quit()
    def update_play(self, dt):
        keys = pygame.key.get_pressed()
        self.player_group.update(dt, keys)

        self.elapsed_time += dt
        base_speed = min(MAX_SPEED, START_SPEED + self.elapsed_time * SPEED_GROWTH_RATE)
        self.speed = base_speed * (BOOST_SPEED_MULTIPLIER if self.player.is_boosting else 1.0)
        self.total_scroll += self.speed
        self.time_left -= dt

        progress = min(1.0, self.elapsed_time / RUSH_STAGE_DURATION)

        score_mult = BOOST_SCORE_MULTIPLIER if self.player.is_boosting else 1.0
        self.score_accum += self.speed * dt * DISTANCE_SCORE_RATE * score_mult
        if self.score_accum >= 1.0:
            add = int(self.score_accum)
            self.score += add
            self.score_accum -= add

        self.traffic.update(dt, self.speed, progress)

        hits = pygame.sprite.groupcollide(self.player.shots, self.traffic.enemies, True, False)
        for enemies_hit in hits.values():
            for enemy in enemies_hit:
                if enemy.kind == "bike":
                    pts = SCORE_SHOOT_BIKE * self.combo
                    self.traffic.spawn_explosion(enemy.rect.centerx, enemy.rect.centery)
                    label = f"+{pts} (x{self.combo})" if self.combo > 1 else f"+{pts}"
                    self.traffic.spawn_popup(enemy.rect.centerx, enemy.rect.centery, label, PASTEL_GOLD)
                    enemy.kill()
                    self.score += pts
                    self.combo = min(MAX_COMBO_MULTIPLIER, self.combo + 1)
                    self.player.add_boost(BOOST_GAIN_SHOOT)
                    self.sounds.play_bonus()
                else:
                    self.combo = 1
                break

        hitbox = self.player.get_hitbox()

        for enemy in list(self.traffic.enemies):
            if hitbox.colliderect(enemy.rect.inflate(-16, -16)):
                if self.player.is_boosting and enemy.kind == "bike":
                    pts = SCORE_RAM_BIKE * self.combo
                    self.traffic.spawn_explosion(enemy.rect.centerx, enemy.rect.centery)
                    self.traffic.spawn_popup(enemy.rect.centerx, enemy.rect.centery, f"+{pts}!", HOT_PASTEL_PINK)
                    enemy.kill()
                    self.score += pts
                    self.combo = min(MAX_COMBO_MULTIPLIER, self.combo + 1)
                    self.sounds.play_bonus()
                elif self.player.invuln_timer <= 0:
                    enemy.kill()
                    self.player.lives -= 1
                    self.player.invuln_timer = INVULN_DURATION
                    self.combo = 1
                    self.traffic.spawn_popup(self.player.x, self.player.y - 40, "-1 ЖИЗНЬ", HOT_PASTEL_PINK)
                    self.sounds.play_crash()

        for bonus in list(self.traffic.bonuses):
            if hitbox.colliderect(bonus.rect):
                if bonus.kind == "heart":
                    self.player.lives = min(self.player.max_lives, self.player.lives + 1)
                    self.score += SCORE_HEART_BONUS
                    self.player.add_boost(BOOST_GAIN_HEART)
                    self.traffic.spawn_popup(bonus.rect.centerx, bonus.rect.centery, "+1 ЖИЗНЬ", PASTEL_PINK)
                else:
                    self.time_left += TIME_TICKET_BONUS
                    self.score += SCORE_TICKET_BONUS
                    self.player.add_boost(BOOST_GAIN_TICKET)
                    self.traffic.spawn_popup(bonus.rect.centerx, bonus.rect.centery, "+6 СЕК", PASTEL_MINT)
                self.sounds.play_bonus()
                bonus.kill()

        if self.player.lives <= 0:
            self._save_high_score()
            self.lose_reason = "Папарацци зажали на трассе!"
            self.sounds.play_lose()
            self.state = "GAMEOVER"
        elif self.time_left <= 0:
            self._save_high_score()
            if self.score >= self.target_score:
                self.sounds.play_win()
                self.state = "WIN"
            else:
                self.lose_reason = f"Не хватило очков для входа ({self.score} / {self.target_score})!"
                self.sounds.play_lose()
                self.state = "GAMEOVER"

    def draw_play(self):
        self.ui.draw_scrolling_road(self.screen, self.total_scroll)
        self.traffic.draw(self.screen)
        self.player.draw(self.screen)
        is_final_rush = 0 < self.time_left <= FINAL_RUSH_THRESHOLD
        self.ui.draw_hud(
            self.screen,
            self.player.lives,
            self.player.max_lives,
            self.time_left,
            self.score,
            self.target_score,
            self.speed,
            self.player.boost_energy,
            self.player.is_boosting,
            self.combo,
            is_final_rush
        )



