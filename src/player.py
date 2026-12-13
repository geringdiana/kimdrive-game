import random

import pygame

from src.settings import (
    BOOST_DRAIN_RATE,
    BOOST_MAX_ENERGY,
    BOOST_PASSIVE_REGEN,
    BOOST_REENABLE_THRESHOLD,
    BOOST_START_ENERGY,
    HEIGHT,
    HOT_PASTEL_PINK,
    PASTEL_GOLD,
    PASTEL_LAVENDER,
    PASTEL_MINT,
    PASTEL_PINK,
    PLAYER_MAX_LIVES,
    PLAYER_ROAD_MARGIN,
    PLAYER_SPEED_X,
    PLAYER_START_LIVES,
    PLAYER_START_Y_OFFSET,
    PLAYER_TILT_ANGLE,
    ROAD_LEFT,
    ROAD_RIGHT,
    SHOOT_COOLDOWN,
    SHOT_SPEED,
    WHITE,
    WIDTH,
    load_sprite,
)


class ExhaustParticle(pygame.sprite.Sprite):
    def __init__(self, x, y, is_boost=False):
        super().__init__()
        self.x = float(x + random.uniform(-5, 5))
        self.y = float(y)
        self.vx = random.uniform(-0.4, 0.4)
        self.vy = 6.5 if is_boost else 4.5
        self.radius = random.randint(6, 10) if is_boost else random.randint(5, 8)
        self.alpha = 220
        palette = (
            [HOT_PASTEL_PINK, PASTEL_GOLD, WHITE]
            if is_boost
            else [PASTEL_PINK, PASTEL_LAVENDER, PASTEL_MINT]
        )
        color = random.choice(palette)
        d = self.radius * 2
        self.image = pygame.Surface((d, d), pygame.SRCALPHA)
        pygame.draw.circle(self.image, color, (self.radius, self.radius), self.radius)
        self.rect = self.image.get_rect(center=(int(self.x), int(self.y)))

    def update(self):
        self.x += self.vx
        self.y += self.vy
        self.alpha -= 8
        if self.alpha <= 0:
            self.kill()
            return
        self.image.set_alpha(max(0, self.alpha))
        self.rect.center = (int(self.x), int(self.y))


class NeonShot(pygame.sprite.Sprite):
    def __init__(self, x, y):
        super().__init__()
        self.image = pygame.Surface((24, 44), pygame.SRCALPHA)
        pygame.draw.rect(self.image, HOT_PASTEL_PINK, (0, 0, 24, 44), border_radius=10)
        pygame.draw.rect(self.image, WHITE, (6, 6, 12, 32), border_radius=6)
        self.rect = self.image.get_rect(center=(x, y - 4))
        self.speed = SHOT_SPEED

    def update(self):
        self.rect.y -= self.speed
        if self.rect.bottom < 0:
            self.kill()
class PlayerCar(pygame.sprite.Sprite):
    def __init__(self):
        super().__init__()
        self.base_img = load_sprite(
            "assets/images/kim_car.png", (105, 195), clean_white=False, rotate_deg=180
        )
        self.image = self.base_img
        self.x = WIDTH // 2
        self.y = HEIGHT - PLAYER_START_Y_OFFSET
        self.rect = self.image.get_rect(center=(self.x, self.y))
        self.angle = 0

        self.lives = PLAYER_START_LIVES
        self.max_lives = PLAYER_MAX_LIVES
        self.invuln_timer = 0.0
        self.shoot_cooldown = 0.0

        self.boost_energy = BOOST_START_ENERGY
        self.max_boost = BOOST_MAX_ENERGY
        self.is_boosting = False
        self.boost_depleted = False

        self.shots = pygame.sprite.Group()
        self.particles = pygame.sprite.Group()

    def add_boost(self, amount):
        self.boost_energy = min(self.max_boost, self.boost_energy + amount)
        if self.boost_energy >= BOOST_REENABLE_THRESHOLD:
            self.boost_depleted = False

    def update(self, dt, keys):
        move_x = 0
        if keys[pygame.K_LEFT] or keys[pygame.K_a]:
            move_x = -PLAYER_SPEED_X
            self.angle = PLAYER_TILT_ANGLE
        elif keys[pygame.K_RIGHT] or keys[pygame.K_d]:
            move_x = PLAYER_SPEED_X
            self.angle = -PLAYER_TILT_ANGLE
        else:
            self.angle = 0

        want_boost = (
            keys[pygame.K_LSHIFT]
            or keys[pygame.K_RSHIFT]
            or keys[pygame.K_w]
            or keys[pygame.K_UP]
        )

        if want_boost and not self.boost_depleted and self.boost_energy > 0.0:
            self.is_boosting = True
            self.boost_energy = max(0.0, self.boost_energy - BOOST_DRAIN_RATE * dt)
            if self.boost_energy == 0.0:
                self.is_boosting = False
                self.boost_depleted = True
        else:
            self.is_boosting = False
            self.boost_energy = min(
                self.max_boost, self.boost_energy + BOOST_PASSIVE_REGEN * dt
            )
            if self.boost_energy >= BOOST_REENABLE_THRESHOLD:
                self.boost_depleted = False

        min_x = ROAD_LEFT + PLAYER_ROAD_MARGIN
        max_x = ROAD_RIGHT - PLAYER_ROAD_MARGIN
        self.x = max(min_x, min(max_x, self.x + move_x))

        if self.angle == 0:
            self.image = self.base_img
        else:
            self.image = pygame.transform.rotozoom(self.base_img, self.angle, 1.0)
        self.rect = self.image.get_rect(center=(int(self.x), int(self.y)))

        if self.invuln_timer > 0:
            self.invuln_timer -= dt
        if self.shoot_cooldown > 0:
            self.shoot_cooldown -= dt

        if random.random() < (0.95 if self.is_boosting else 0.8):
            self.particles.add(ExhaustParticle(self.x - 24, self.y + 88, self.is_boosting))
            self.particles.add(ExhaustParticle(self.x + 24, self.y + 88, self.is_boosting))

        self.particles.update()
        self.shots.update()

    def shoot(self, sound_mgr):
        if self.shoot_cooldown <= 0:
            self.shots.add(NeonShot(self.x, self.y - 95))
            self.shoot_cooldown = SHOOT_COOLDOWN
            sound_mgr.play_shoot()

    def get_hitbox(self):
        return self.rect.inflate(-28, -32)

    def draw(self, surface):
        self.particles.draw(surface)
        self.shots.draw(surface)

        if self.invuln_timer <= 0 or int(self.invuln_timer * 10) % 2 == 0:
            surface.blit(self.image, self.rect)



