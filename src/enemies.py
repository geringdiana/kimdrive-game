import random

import pygame

from src.settings import (
    BIKE_BASE_EXTRA_SPEED,
    BIKE_PROGRESS_EXTRA_SPEED,
    BONUS_SPAWN_INTERVAL,
    DARK_VIOLET,
    EXPLOSION_FADE_SPEED,
    EXPLOSION_PARTICLE_COUNT,
    FONT_MED,
    HEIGHT,
    HOT_PASTEL_PINK,
    LANE_OFFSET,
    PASTEL_GOLD,
    PASTEL_MINT,
    POPUP_FADE_SPEED,
    POPUP_RISE_SPEED,
    ROAD_LEFT,
    ROAD_RIGHT,
    SPAWN_INTERVAL_DECAY,
    SPAWN_INTERVAL_MIN,
    SPAWN_INTERVAL_START,
    load_sprite,
)


class FloatingText(pygame.sprite.Sprite):
    """Чёткие всплывающие неоновые очки и бонусы в точке события."""

    def __init__(self, x, y, text, color=PASTEL_GOLD):
        super().__init__()
        self.x = float(x)
        self.y = float(y)
        self.alpha = 255.0

        txt_surf = FONT_MED.render(text, True, color)
        outline_surf = FONT_MED.render(text, True, DARK_VIOLET)
        w = txt_surf.get_width() + 4
        h = txt_surf.get_height() + 4

        self.image = pygame.Surface((w, h), pygame.SRCALPHA)
        for ox, oy in ((0, 2), (4, 2), (2, 0), (2, 4)):
            self.image.blit(outline_surf, (ox, oy))
        self.image.blit(txt_surf, (2, 2))
        self.rect = self.image.get_rect(center=(int(self.x), int(self.y)))

    def update(self, dt):
        self.y -= POPUP_RISE_SPEED * dt
        self.alpha -= POPUP_FADE_SPEED * dt
        if self.alpha <= 0:
            self.kill()
            return
        self.image.set_alpha(int(self.alpha))
        self.rect.center = (int(self.x), int(self.y))


class ExplosionParticle(pygame.sprite.Sprite):
    def __init__(self, x, y):
        super().__init__()
        self.x = float(x)
        self.y = float(y)
        self.vx = random.uniform(-240.0, 240.0)
        self.vy = random.uniform(-240.0, 240.0)
        self.radius = random.randint(6, 10)
        self.alpha = 255.0
        self.color = random.choice([PASTEL_GOLD, HOT_PASTEL_PINK, PASTEL_MINT])

        d = self.radius * 2
        self.image = pygame.Surface((d, d), pygame.SRCALPHA)
        pygame.draw.circle(self.image, self.color, (self.radius, self.radius), self.radius)
        self.rect = self.image.get_rect(center=(int(self.x), int(self.y)))

    def update(self, dt):
        self.x += self.vx * dt
        self.y += self.vy * dt
        self.alpha -= EXPLOSION_FADE_SPEED * dt
        if self.alpha <= 0:
            self.kill()
            return
        self.image.set_alpha(int(self.alpha))
        self.rect.center = (int(self.x), int(self.y))
class Enemy(pygame.sprite.Sprite):
    def __init__(self, kind, image, lane_x, extra_speed=0.0):
        super().__init__()
        self.kind = kind
        self.image = image
        self.rect = self.image.get_rect(center=(lane_x, -90))
        self.extra_speed = extra_speed
        self.y_float = float(self.rect.y)

    def update(self, road_speed):
        self.y_float += road_speed + self.extra_speed
        self.rect.y = int(self.y_float)
        if self.rect.top > HEIGHT + 60:
            self.kill()


class Bonus(pygame.sprite.Sprite):
    def __init__(self, kind, image, lane_x):
        super().__init__()
        self.kind = kind
        self.image = image
        self.rect = self.image.get_rect(center=(lane_x, -70))
        self.y_float = float(self.rect.y)

    def update(self, road_speed):
        self.y_float += road_speed
        self.rect.y = int(self.y_float)
        if self.rect.top > HEIGHT + 60:
            self.kill()


class TrafficManager:
    def __init__(self):
        self.bike_img = load_sprite(
            "assets/images/enemy_bike.png", (68, 140), clean_white=True, rotate_deg=180
        )
        self.obs_img = load_sprite("assets/images/obstacle.png", (120, 52), clean_white=True)
        self.heart_img = load_sprite("assets/images/bonus_heart.png", (48, 48), clean_white=True)
        self.ticket_img = load_sprite("assets/images/bonus_ticket.png", (66, 46), clean_white=True)

        road_center = (ROAD_LEFT + ROAD_RIGHT) // 2
        self.lanes = [road_center - LANE_OFFSET, road_center, road_center + LANE_OFFSET]

        self.enemies = pygame.sprite.Group()
        self.bonuses = pygame.sprite.Group()
        self.explosions = pygame.sprite.Group()
        self.popups = pygame.sprite.Group()
        self.spawn_timer = 0.0
        self.bonus_timer = 0.0

    def _is_spot_free(self, test_rect):
        padded = test_rect.inflate(35, 130)
        for enemy in self.enemies:
            if padded.colliderect(enemy.rect):
                return False
        for bonus in self.bonuses:
            if padded.colliderect(bonus.rect):
                return False
        return True

    def update(self, dt, road_speed, progress):
        self.spawn_timer += dt
        spawn_interval = max(
            SPAWN_INTERVAL_MIN, SPAWN_INTERVAL_START - progress * SPAWN_INTERVAL_DECAY
        )

        if self.spawn_timer >= spawn_interval:
            self.spawn_timer = 0.0
            num_to_spawn = 2 if (progress > 0.45 and random.random() < progress * 0.65) else 1
            chosen_lanes = random.sample(self.lanes, num_to_spawn)

            for lane_x in chosen_lanes:
                kind = random.choice(["bike", "bike", "obs"])
                img = self.bike_img if kind == "bike" else self.obs_img
                rect = img.get_rect(center=(lane_x, -90))
                if self._is_spot_free(rect):
                    extra_spd = (
                        (BIKE_BASE_EXTRA_SPEED + progress * BIKE_PROGRESS_EXTRA_SPEED)
                        if kind == "bike"
                        else 0.0
                    )
                    self.enemies.add(Enemy(kind, img, lane_x, extra_spd))

        self.bonus_timer += dt
        if self.bonus_timer >= BONUS_SPAWN_INTERVAL:
            self.bonus_timer = 0.0
            bkind = random.choice(["heart", "ticket", "ticket"])
            bimg = self.heart_img if bkind == "heart" else self.ticket_img

            shuffled_lanes = self.lanes[:]
            random.shuffle(shuffled_lanes)
            for bx in shuffled_lanes:
                brect = bimg.get_rect(center=(bx, -70))
                if self._is_spot_free(brect):
                    self.bonuses.add(Bonus(bkind, bimg, bx))
                    break

        self.enemies.update(road_speed)
        self.bonuses.update(road_speed)
        self.explosions.update(dt)
        self.popups.update(dt)

    def spawn_explosion(self, x, y):
        for _ in range(EXPLOSION_PARTICLE_COUNT):
            self.explosions.add(ExplosionParticle(x, y))

    def spawn_popup(self, x, y, text, color=PASTEL_GOLD):
        self.popups.add(FloatingText(x, y, text, color))

    def draw(self, surface):
        self.bonuses.draw(surface)
        self.enemies.draw(surface)
        self.explosions.draw(surface)
        self.popups.draw(surface)







