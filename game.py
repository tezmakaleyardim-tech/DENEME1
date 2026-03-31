import math
import random
import sys
from dataclasses import dataclass

import pygame

WIDTH, HEIGHT = 960, 640
FPS = 60

PLAYER_SPEED = 420
PLAYER_COOLDOWN = 0.18
ENEMY_FIRE_COOLDOWN = 1.2


@dataclass
class Bullet:
    x: float
    y: float
    vy: float
    owner: str
    radius: int = 4

    def update(self, dt: float) -> None:
        self.y += self.vy * dt

    def draw(self, screen: pygame.Surface) -> None:
        color = (120, 255, 255) if self.owner == "player" else (255, 90, 140)
        pygame.draw.circle(screen, color, (int(self.x), int(self.y)), self.radius)

    @property
    def rect(self) -> pygame.Rect:
        return pygame.Rect(self.x - self.radius, self.y - self.radius, self.radius * 2, self.radius * 2)


class Player:
    def __init__(self) -> None:
        self.rect = pygame.Rect(WIDTH // 2 - 22, HEIGHT - 90, 44, 36)
        self.cooldown = 0.0
        self.hp = 5

    def update(self, dt: float, keys: pygame.key.ScancodeWrapper) -> None:
        direction = 0
        if keys[pygame.K_LEFT] or keys[pygame.K_a]:
            direction -= 1
        if keys[pygame.K_RIGHT] or keys[pygame.K_d]:
            direction += 1
        self.rect.x += int(direction * PLAYER_SPEED * dt)
        self.rect.clamp_ip(pygame.Rect(18, 18, WIDTH - 36, HEIGHT - 36))
        self.cooldown = max(0.0, self.cooldown - dt)

    def shoot(self) -> Bullet | None:
        if self.cooldown > 0.0:
            return None
        self.cooldown = PLAYER_COOLDOWN
        return Bullet(self.rect.centerx, self.rect.top - 4, -520, "player")

    def draw(self, screen: pygame.Surface, glow: float) -> None:
        base_color = (80, 200 + int(40 * glow), 255)
        pygame.draw.polygon(
            screen,
            base_color,
            [
                (self.rect.centerx, self.rect.top),
                (self.rect.right, self.rect.bottom),
                (self.rect.left, self.rect.bottom),
            ],
        )
        pygame.draw.rect(screen, (255, 255, 255), self.rect, 2)


class Enemy:
    def __init__(self, x: int, y: int, wave_seed: int) -> None:
        self.base_x = x
        self.base_y = y
        self.rect = pygame.Rect(x, y, 34, 26)
        self.wave_seed = wave_seed
        self.t = random.random() * 4
        self.hp = 2
        self.fire_timer = random.uniform(0.2, ENEMY_FIRE_COOLDOWN)

    def update(self, dt: float, phase: float, speed_mult: float) -> None:
        self.t += dt * (0.9 + phase * 0.25)
        sway = math.sin(self.t * 2 + self.wave_seed) * 80
        drop = math.sin(self.t * 0.7 + self.wave_seed * 2.1) * 12
        self.rect.x = int(self.base_x + sway)
        self.rect.y = int(self.base_y + drop + phase * 12)
        self.fire_timer -= dt * speed_mult

    def can_fire(self) -> bool:
        return self.fire_timer <= 0

    def reset_fire(self) -> None:
        self.fire_timer = random.uniform(0.5, ENEMY_FIRE_COOLDOWN)

    def draw(self, screen: pygame.Surface, t: float) -> None:
        pulse = 140 + int(100 * (0.5 + 0.5 * math.sin(t * 6 + self.wave_seed)))
        color = (255, pulse, 70)
        pygame.draw.rect(screen, color, self.rect, border_radius=8)
        pygame.draw.rect(screen, (40, 20, 20), self.rect, 2, border_radius=8)


class RiftOrb:
    """Yeni mekanik: oyuncu SHIFT ile zaman yarığı açar, mermiler yavaşlar."""

    def __init__(self) -> None:
        self.energy = 100.0
        self.active = False
        self.x = WIDTH // 2
        self.y = HEIGHT // 2

    def update(self, dt: float, player_rect: pygame.Rect, pressed: bool) -> float:
        self.x = player_rect.centerx
        self.y = player_rect.centery - 120
        if pressed and self.energy > 2:
            self.active = True
            self.energy = max(0.0, self.energy - 35 * dt)
        else:
            self.active = False
            self.energy = min(100.0, self.energy + 18 * dt)
        return 0.45 if self.active else 1.0

    def draw(self, screen: pygame.Surface, t: float) -> None:
        if self.active:
            radius = 68 + int(math.sin(t * 8) * 5)
            pygame.draw.circle(screen, (90, 70, 220), (self.x, self.y), radius, 3)
            pygame.draw.circle(screen, (120, 180, 255), (self.x, self.y), radius // 2, 2)


def spawn_wave(index: int) -> list[Enemy]:
    enemies: list[Enemy] = []
    rows = 2 + index // 2
    cols = 6
    spacing_x = 120
    start_x = WIDTH // 2 - (cols // 2) * spacing_x
    for r in range(rows):
        for c in range(cols):
            enemies.append(Enemy(start_x + c * spacing_x, 70 + r * 70, wave_seed=index + c * 13 + r * 7))
    return enemies


def draw_starfield(screen: pygame.Surface, stars: list[tuple[int, int, int]], dt: float) -> None:
    screen.fill((7, 10, 24))
    for i, (x, y, speed) in enumerate(stars):
        ny = (y + int(speed * dt)) % HEIGHT
        stars[i] = (x, ny, speed)
        tone = 100 + speed // 2
        pygame.draw.circle(screen, (tone, tone, tone + 40), (x, ny), 1)


def main() -> None:
    pygame.init()
    screen = pygame.display.set_mode((WIDTH, HEIGHT))
    pygame.display.set_caption("GALAGA: Rift Vanguard (Taslak)")
    clock = pygame.time.Clock()
    font = pygame.font.SysFont("consolas", 22)
    big_font = pygame.font.SysFont("consolas", 44, bold=True)

    stars = [(random.randrange(0, WIDTH), random.randrange(0, HEIGHT), random.randrange(35, 180)) for _ in range(150)]

    player = Player()
    orb = RiftOrb()
    bullets: list[Bullet] = []
    enemies = spawn_wave(1)
    wave = 1
    score = 0
    time_alive = 0.0
    running = True

    while running:
        dt = clock.tick(FPS) / 1000
        time_alive += dt

        for event in pygame.event.get():
            if event.type == pygame.QUIT:
                running = False
            if event.type == pygame.KEYDOWN and event.key == pygame.K_SPACE:
                bullet = player.shoot()
                if bullet:
                    bullets.append(bullet)

        keys = pygame.key.get_pressed()
        player.update(dt, keys)
        time_scale = orb.update(dt, player.rect, keys[pygame.K_LSHIFT] or keys[pygame.K_RSHIFT])

        phase = min(6.0, wave * 0.4)
        for enemy in enemies:
            enemy.update(dt, phase, time_scale)
            if enemy.can_fire() and random.random() < 0.5:
                bullets.append(Bullet(enemy.rect.centerx, enemy.rect.bottom + 6, 300 * time_scale, "enemy", 5))
                enemy.reset_fire()

        for bullet in bullets:
            local_scale = time_scale if bullet.owner == "enemy" and orb.active else 1.0
            bullet.update(dt * local_scale)

        bullets = [b for b in bullets if -30 < b.y < HEIGHT + 30]

        for b in bullets[:]:
            if b.owner == "player":
                for e in enemies[:]:
                    if b.rect.colliderect(e.rect):
                        e.hp -= 1
                        if b in bullets:
                            bullets.remove(b)
                        if e.hp <= 0:
                            enemies.remove(e)
                            score += 100
                        break
            elif b.owner == "enemy" and b.rect.colliderect(player.rect):
                player.hp -= 1
                bullets.remove(b)
                if player.hp <= 0:
                    running = False

        if not enemies:
            wave += 1
            score += 500
            enemies = spawn_wave(wave)

        draw_starfield(screen, stars, dt * 120)
        orb.draw(screen, time_alive)

        for enemy in enemies:
            enemy.draw(screen, time_alive)

        for bullet in bullets:
            bullet.draw(screen)

        player.draw(screen, 1.0 if orb.active else 0.0)

        hud = font.render(f"SKOR: {score}   DALGA: {wave}   CAN: {player.hp}   RIFT: {int(orb.energy)}", True, (210, 230, 255))
        tip = font.render("SPACE: ates | SHIFT: zaman yarigi", True, (170, 190, 220))
        screen.blit(hud, (22, 16))
        screen.blit(tip, (22, HEIGHT - 34))
        pygame.display.flip()

    screen.fill((8, 5, 20))
    over = big_font.render("GOREV BITTI", True, (255, 90, 130))
    final_score = font.render(f"Toplam Skor: {score}", True, (255, 255, 255))
    screen.blit(over, (WIDTH // 2 - over.get_width() // 2, HEIGHT // 2 - 50))
    screen.blit(final_score, (WIDTH // 2 - final_score.get_width() // 2, HEIGHT // 2 + 12))
    pygame.display.flip()
    pygame.time.wait(2300)
    pygame.quit()
    sys.exit(0)


if __name__ == "__main__":
    main()
