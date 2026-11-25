import math
import os
import random
import sys

_DIR = os.path.dirname(os.path.abspath(__file__))
if _DIR not in sys.path:
    sys.path.insert(0, _DIR)

import pygame
from settings import (
    get_font, CYAN, GOLD, GREEN, RED, ORANGE, WHITE, GRAY,
    DARK_GRAY, COLOR_PANEL_BG, COLOR_PANEL_BORDER
)


class HitResult:
    def __init__(self, hit, ring="none", points=0, reaction_ms=0):
        self.hit = hit
        self.ring = ring
        self.points = points
        self.reaction_ms = reaction_ms


class BaseTarget:
    """High-visibility target base class with pop-in, aura, and countdown arc."""
    def __init__(self, x, y, radius, lifetime=1.1):
        self.x = float(x)
        self.y = float(y)
        self.radius = float(radius)
        self.lifetime = float(lifetime)
        self.elapsed = 0.0
        self.spawn_ticks = pygame.time.get_ticks()
        self.is_alive = True
        self.target_type = "standard"
        self.spawn_anim_duration = 0.16
        self.pulse_phase = random.uniform(0, math.pi * 2)

    def update(self, dt, bounds=None):
        self.elapsed += dt
        self.pulse_phase += dt * 5.0
        if self.elapsed >= self.lifetime:
            self.is_alive = False

    def get_remaining_ratio(self):
        return max(0.0, 1.0 - (self.elapsed / self.lifetime))

    def get_scale(self):
        if self.elapsed < self.spawn_anim_duration:
            progress = self.elapsed / self.spawn_anim_duration
            return min(1.0, 0.4 + 0.6 * math.sin(progress * math.pi / 2))
        return 1.0

    def check_hit(self, pos):
        dist = math.hypot(pos[0] - self.x, pos[1] - self.y)
        effective_r = self.radius * self.get_scale()
        reaction = pygame.time.get_ticks() - self.spawn_ticks

        if dist <= effective_r * 0.33:
            self.is_alive = False
            return HitResult(True, "bullseye", points=10, reaction_ms=reaction)
        elif dist <= effective_r * 0.68:
            self.is_alive = False
            return HitResult(True, "mid", points=5, reaction_ms=reaction)
        elif dist <= effective_r:
            self.is_alive = False
            return HitResult(True, "outer", points=2, reaction_ms=reaction)
        return HitResult(False)

    def draw_countdown_ring(self, surface, r, color):
        ratio = self.get_remaining_ratio()
        if ratio <= 0:
            return

        ring_r = int(r + 7)
        rect = pygame.Rect(int(self.x - ring_r), int(self.y - ring_r), ring_r * 2, ring_r * 2)

        try:
            pygame.draw.arc(surface, (35, 42, 60), rect, 0, math.pi * 2, 4)
        except Exception:
            pass

        if ratio < 0.30:
            warn_color = RED if int(self.pulse_phase * 2) % 2 == 0 else ORANGE
            arc_color = warn_color
        else:
            arc_color = color

        start_angle = math.pi / 2
        stop_angle = start_angle + ratio * (2 * math.pi)
        try:
            pygame.draw.arc(surface, arc_color, rect, start_angle, stop_angle, 4)
        except Exception:
            pass

    def draw_glow_aura(self, surface, r, glow_color):
        glow_size = int(r * 2.8)
        glow_surf = pygame.Surface((glow_size, glow_size), pygame.SRCALPHA)
        center = glow_size // 2
        pygame.draw.circle(glow_surf, (*glow_color, 28), (center, center), int(r + 14))
        pygame.draw.circle(glow_surf, (*glow_color, 45), (center, center), int(r + 8))
        surface.blit(glow_surf, (int(self.x - center), int(self.y - center)))


class StandardTarget(BaseTarget):
    def __init__(self, x, y, radius, lifetime=1.1):
        super().__init__(x, y, radius, lifetime)
        self.target_type = "standard"

    def draw(self, surface):
        scale = self.get_scale()
        r = int(self.radius * scale)
        if r < 4:
            return

        x, y = int(self.x), int(self.y)

        # 1. Glow Aura
        self.draw_glow_aura(surface, r, CYAN)

        # 2. Outer bold rim (Crisp white + outer ring)
        pygame.draw.circle(surface, (255, 255, 255), (x, y), r + 3)
        pygame.draw.circle(surface, (255, 75, 45), (x, y), r)

        # 3. Middle ring (Radiant amber-gold)
        mid_r = max(2, int(r * 0.68))
        pygame.draw.circle(surface, (255, 215, 50), (x, y), mid_r)

        # 4. Bullseye ring (Emerald cyber green)
        bull_r = max(2, int(r * 0.33))
        pygame.draw.circle(surface, (30, 235, 120), (x, y), bull_r)

        # 5. Core pinpoint (Bright white dot)
        core_r = max(2, int(r * 0.12))
        pygame.draw.circle(surface, (255, 255, 255), (x, y), core_r)

        # 6. Countdown Ring
        self.draw_countdown_ring(surface, r, CYAN)

        # 7. Spawn ripple ring
        if self.elapsed < self.spawn_anim_duration:
            rip_ratio = self.elapsed / self.spawn_anim_duration
            rip_r = int(r + rip_ratio * 25)
            rip_alpha = int(220 * (1.0 - rip_ratio))
            rip_surf = pygame.Surface((rip_r * 2 + 4, rip_r * 2 + 4), pygame.SRCALPHA)
            pygame.draw.circle(rip_surf, (0, 230, 255, rip_alpha), (rip_r + 2, rip_r + 2), rip_r, 2)
            surface.blit(rip_surf, (x - rip_r - 2, y - rip_r - 2))


class MovingTarget(BaseTarget):
    def __init__(self, x, y, radius, lifetime=1.0, vx=2.6, vy=2.0):
        super().__init__(x, y, radius, lifetime)
        self.target_type = "moving"
        self.vx = vx if random.random() > 0.5 else -vx
        self.vy = vy if random.random() > 0.5 else -vy
        self.trail = []

    def update(self, dt, bounds=None):
        super().update(dt, bounds)
        self.x += self.vx * (dt * 60)
        self.y += self.vy * (dt * 60)

        self.trail.append((self.x, self.y))
        if len(self.trail) > 5:
            self.trail.pop(0)

        if bounds:
            min_x, max_x, min_y, max_y = bounds
            safe_margin = self.radius + 14
            if self.x - safe_margin < min_x:
                self.x = min_x + safe_margin
                self.vx = abs(self.vx)
            elif self.x + safe_margin > max_x:
                self.x = max_x - safe_margin
                self.vx = -abs(self.vx)

            if self.y - safe_margin < min_y:
                self.y = min_y + safe_margin
                self.vy = abs(self.vy)
            elif self.y + safe_margin > max_y:
                self.y = max_y - safe_margin
                self.vy = -abs(self.vy)

    def draw(self, surface):
        scale = self.get_scale()
        r = int(self.radius * scale)
        if r < 4:
            return

        x, y = int(self.x), int(self.y)

        # 1. Motion Trail
        for i, (tx, ty) in enumerate(self.trail):
            alpha = int(40 * ((i + 1) / len(self.trail)))
            tr_surf = pygame.Surface((r * 2, r * 2), pygame.SRCALPHA)
            pygame.draw.circle(tr_surf, (0, 225, 255, alpha), (r, r), int(r * 0.8))
            surface.blit(tr_surf, (int(tx - r), int(ty - r)))

        self.draw_glow_aura(surface, r, GOLD)

        pygame.draw.circle(surface, (230, 250, 255), (x, y), r + 3)
        pygame.draw.circle(surface, (255, 90, 40), (x, y), r)

        mid_r = max(2, int(r * 0.68))
        pygame.draw.circle(surface, (255, 210, 40), (x, y), mid_r)

        bull_r = max(2, int(r * 0.33))
        pygame.draw.circle(surface, (40, 235, 130), (x, y), bull_r)

        core_r = max(2, int(r * 0.12))
        pygame.draw.circle(surface, (255, 255, 255), (x, y), core_r)

        for angle in (0, math.pi / 2, math.pi, 3 * math.pi / 2):
            tx1 = x + math.cos(angle) * (r + 1)
            ty1 = y + math.sin(angle) * (r + 1)
            tx2 = x + math.cos(angle) * (r + 6)
            ty2 = y + math.sin(angle) * (r + 6)
            pygame.draw.line(surface, CYAN, (int(tx1), int(ty1)), (int(tx2), int(ty2)), 2)

        self.draw_countdown_ring(surface, r, GOLD)


def spawn_safe_target(mode, current_radius, bounds, existing_targets):
    """Spawns targets safely within bounds with zero overlap."""
    min_x, max_x, min_y, max_y = bounds
    clearance = current_radius + 25

    best_x = random.randint(min_x + clearance, max_x - clearance)
    best_y = random.randint(min_y + clearance, max_y - clearance)

    min_dist_required = current_radius * 2 + 55
    for _ in range(40):
        cand_x = random.randint(min_x + clearance, max_x - clearance)
        cand_y = random.randint(min_y + clearance, max_y - clearance)
        overlap = False
        for tgt in existing_targets:
            if math.hypot(cand_x - tgt.x, cand_y - tgt.y) < min_dist_required:
                overlap = True
                break
        if not overlap:
            best_x, best_y = cand_x, cand_y
            break

    if mode == "precision":
        return StandardTarget(best_x, best_y, current_radius, lifetime=1.0)

    if random.random() < 0.35:
        return MovingTarget(
            best_x, best_y, current_radius, lifetime=1.0,
            vx=random.uniform(2.2, 3.6),
            vy=random.uniform(1.8, 3.0)
        )

    return StandardTarget(best_x, best_y, current_radius, lifetime=1.0)


class Particle:
    def __init__(self, x, y, color, speed_min=2.0, speed_max=5.5, size=4, lifetime=0.45):
        self.x = float(x)
        self.y = float(y)
        angle = random.uniform(0, 2 * math.pi)
        speed = random.uniform(speed_min, speed_max)
        self.vx = math.cos(angle) * speed
        self.vy = math.sin(angle) * speed
        self.color = color
        self.size = size
        self.max_lifetime = lifetime
        self.lifetime = lifetime
        self.drag = 0.93

    def update(self, dt):
        self.x += self.vx * (dt * 60)
        self.y += self.vy * (dt * 60)
        self.vx *= self.drag
        self.vy *= self.drag
        self.lifetime -= dt
        return self.lifetime > 0

    def draw(self, surface):
        if self.lifetime <= 0:
            return
        ratio = max(0.0, self.lifetime / self.max_lifetime)
        current_size = max(1.0, self.size * ratio)
        alpha = int(255 * ratio)
        s_size = int(current_size * 2) + 2
        surf = pygame.Surface((s_size, s_size), pygame.SRCALPHA)
        pygame.draw.circle(surf, (*self.color, alpha), (s_size // 2, s_size // 2), int(current_size))
        surface.blit(surf, (int(self.x - s_size // 2), int(self.y - s_size // 2)))


class FloatingText:
    def __init__(self, text, x, y, color, font, lifetime=0.75, vy=-1.8):
        self.text = text
        self.x = float(x)
        self.y = float(y)
        self.color = color
        self.font = font
        self.lifetime = lifetime
        self.max_lifetime = lifetime
        self.vy = vy

    def update(self, dt):
        self.y += self.vy * (dt * 60)
        self.lifetime -= dt
        return self.lifetime > 0

    def draw(self, surface):
        if self.lifetime <= 0:
            return
        alpha = int(255 * max(0.0, self.lifetime / self.max_lifetime))
        shadow = self.font.render(self.text, True, (10, 15, 25))
        shadow.set_alpha(alpha)
        surface.blit(shadow, shadow.get_rect(center=(int(self.x + 2), int(self.y + 2))))

        rendered = self.font.render(self.text, True, self.color)
        rendered.set_alpha(alpha)
        surface.blit(rendered, rendered.get_rect(center=(int(self.x), int(self.y))))


class ScreenShake:
    def __init__(self):
        self.intensity = 0.0
        self.duration = 0.0

    def trigger(self, intensity=7.0, duration=0.2):
        self.intensity = max(self.intensity, intensity)
        self.duration = max(self.duration, duration)

    def update(self, dt):
        if self.duration > 0:
            self.duration -= dt
            if self.duration <= 0:
                self.intensity = 0.0
            else:
                self.intensity *= 0.88

    def get_offset(self):
        if self.intensity <= 0.1:
            return 0, 0
        return int(random.uniform(-self.intensity, self.intensity)), int(random.uniform(-self.intensity, self.intensity))


class AimFXManager:
    def __init__(self):
        self.particles = []
        self.floating_texts = []
        self.shake = ScreenShake()

    def add_burst(self, x, y, color, count=16, speed_max=5.5):
        for _ in range(count):
            self.particles.append(Particle(x, y, color, 2.0, speed_max))

    def add_floating_text(self, text, x, y, color, font, lifetime=0.75):
        self.floating_texts.append(FloatingText(text, x, y, color, font, lifetime))

    def trigger_shake(self, intensity=6.0, duration=0.2):
        self.shake.trigger(intensity, duration)

    def update(self, dt):
        self.particles = [p for p in self.particles if p.update(dt)]
        self.floating_texts = [ft for ft in self.floating_texts if ft.update(dt)]
        self.shake.update(dt)

    def draw(self, surface):
        for p in self.particles:
            p.draw(surface)
        for ft in self.floating_texts:
            ft.draw(surface)

    def clear(self):
        self.particles.clear()
        self.floating_texts.clear()
        self.shake.intensity = 0
        self.shake.duration = 0


class Crosshair:
    def __init__(self):
        self.pos = (0, 0)
        self.recoil = 0.0
        self.color = CYAN

    def shoot(self, is_hit=True):
        self.recoil = 10.0
        self.color = GREEN if is_hit else RED

    def update(self, pos, dt):
        self.pos = pos
        if self.recoil > 0:
            self.recoil = max(0.0, self.recoil - dt * 45)
        if self.color != CYAN:
            self.color = CYAN

    def draw(self, surface):
        x, y = self.pos
        gap = int(6 + self.recoil)
        length = 8
        color = self.color

        pygame.draw.circle(surface, color, (x, y), gap + length, 1)
        pygame.draw.line(surface, color, (x, y - gap - length), (x, y - gap), 2)
        pygame.draw.line(surface, color, (x, y + gap), (x, y + gap + length), 2)
        pygame.draw.line(surface, color, (x - gap - length, y), (x - gap, y), 2)
        pygame.draw.line(surface, color, (x + gap, y), (x + gap + length, y), 2)
        pygame.draw.circle(surface, (255, 255, 255), (x, y), 2)


def draw_aim_hud(surface, width, score, hits, clicks, lives, max_lives,
                 time_val, mode_label, combo, streak, avg_reaction_ms):
    hud_h = 85
    pygame.draw.rect(surface, COLOR_PANEL_BG, (0, 0, width, hud_h))
    pygame.draw.line(surface, COLOR_PANEL_BORDER, (0, hud_h), (width, hud_h), 2)
    pygame.draw.line(surface, CYAN, (0, 0), (width, 0), 2)

    font = get_font(22, bold=True)
    small_font = get_font(15)

    surface.blit(small_font.render(f"PROTOCOL: {mode_label.upper()}", True, CYAN), (25, 12))

    surface.blit(small_font.render("SCORE", True, GRAY), (25, 34))
    surface.blit(font.render(str(score), True, WHITE), (25, 52))

    combo_color = GOLD if combo > 1.0 else WHITE
    surface.blit(small_font.render("COMBO", True, GRAY), (160, 34))
    surface.blit(font.render(f"x{combo:.1f} ({streak})", True, combo_color), (160, 52))

    acc = (hits / clicks * 100) if clicks > 0 else 0.0
    acc_c = GREEN if acc >= 80 else (GOLD if acc >= 60 else WHITE)
    surface.blit(small_font.render("ACCURACY", True, GRAY), (320, 34))
    surface.blit(font.render(f"{acc:.1f}%", True, acc_c), (320, 52))

    react_str = f"{int(avg_reaction_ms)}ms" if avg_reaction_ms > 0 else "--"
    surface.blit(small_font.render("AVG REACTION", True, GRAY), (490, 34))
    surface.blit(font.render(react_str, True, WHITE), (490, 52))

    time_color = RED if (time_val < 5.0 and time_val > 0) else WHITE
    surface.blit(small_font.render("TIME", True, GRAY), (680, 34))
    time_text = "--" if mode_label.lower() == "survival" else f"{max(0.0, time_val):.1f}s"
    surface.blit(font.render(time_text, True, time_color), (680, 52))

    if mode_label.lower() == "survival":
        surface.blit(small_font.render("CONDITION", True, GRAY), (840, 34))
        surface.blit(small_font.render("MISS = FAIL", True, RED), (840, 52))
    else:
        surface.blit(small_font.render("LIVES", True, GRAY), (840, 34))
        for i in range(max_lives):
            pip_rect = pygame.Rect(840 + i * 26, 62, 20, 13)
            if i < lives:
                pygame.draw.rect(surface, GREEN if lives > 1 else RED, pip_rect, border_radius=3)
            else:
                pygame.draw.rect(surface, DARK_GRAY, pip_rect, border_radius=3)
                pygame.draw.rect(surface, COLOR_PANEL_BORDER, pip_rect, width=1, border_radius=3)

