import math
import random
import itertools


class Arena:
    def __init__(self, left, top, right, bottom):
        self.left = left
        self.top = top
        self.right = right
        self.bottom = bottom
        self.balls = []

    def add_ball(self, ball):
        self.balls.append(ball)

    def update(self, current_time):
        # 1. Move balls, handle arena bounds, update spin, and clamp speeds
        for ball in self.balls:
            if ball.is_dead():
                continue

            ball.x += ball.vx
            ball.y += ball.vy
            ball.angle += 0.005 * ball.spin

            # Bounce off walls
            if ball.x - ball.radius <= self.left or ball.x + ball.radius >= self.right:
                ball.vx *= -1
            if ball.y - ball.radius <= self.top or ball.y + ball.radius >= self.bottom:
                ball.vy *= -1

            # Speed clamping
            max_speed = 0.5
            min_speed = 0.3
            speed = math.hypot(ball.vx, ball.vy)
            if speed > max_speed:
                ball.vx = (ball.vx / speed) * max_speed
                ball.vy = (ball.vy / speed) * max_speed
            elif speed > 0 and speed < min_speed:
                ball.vx = (ball.vx / speed) * min_speed
                ball.vy = (ball.vy / speed) * min_speed

        # 2. Handle collisions between all possible pairs
        active_balls = [b for b in self.balls if not b.is_dead()]

        for b1, b2 in itertools.combinations(active_balls, 2):
            # --- Body Collision ---
            dx = b2.x - b1.x
            dy = b2.y - b1.y
            distance = math.hypot(dx, dy)

            if distance < b1.radius + b2.radius:
                # Bounce away from each other
                b1.vx *= -1
                b1.vy *= -1
                b2.vx *= -1
                b2.vy *= -1

                # Add random jitter
                b1.vx += random.uniform(0.1, 0.2) - random.uniform(0.1, 0.2)
                b1.vy += random.uniform(0.1, 0.2) - random.uniform(0.1, 0.2)
                b2.vx += random.uniform(0.1, 0.2) - random.uniform(0.1, 0.2)
                b2.vy += random.uniform(0.1, 0.2) - random.uniform(0.1, 0.2)

                # Mutual combat
                if current_time - b2.last_damaged > 500:
                    b1.attack(b2)
                    b1.hits += 1
                    b1.hp += 0.15 * b1.dmg  # B1 lifesteal
                    b2.last_damaged = current_time

                if current_time - b1.last_damaged > 500:
                    b2.attack(b1)
                    b2.hits += 1
                    b2.hp += 0.15 * b2.dmg  # B2 lifesteal
                    b1.last_damaged = current_time

            # --- Knife Collisions ---
            # Helper function so we don't write the knife math twice
            def check_knife(attacker, target):
                if attacker.knife_length == 0:
                    return
                tip_x = attacker.x + math.cos(attacker.angle) * (attacker.radius + attacker.knife_length)
                tip_y = attacker.y + math.sin(attacker.angle) * (attacker.radius + attacker.knife_length)

                ix = target.x - tip_x
                iy = target.y - tip_y
                dist = math.hypot(ix, iy)

                if dist < target.radius and current_time - attacker.last_hit > 300:
                    nx, ny = (ix / dist, iy / dist) if dist > 0 else (0, 0)
                    target.vx += nx * 1.05
                    target.vy += ny * 1.05
                    attacker.spin *= -1
                    attacker.last_hit = current_time
                    #knife dmg
                    if current_time - target.last_damaged > 500:
                        attacker.attack(target)
                        attacker.hits += 1
                        target.last_damaged = current_time

            check_knife(b1, b2)  # Can b1 stab b2?
            check_knife(b2, b1)  # Can b2 stab b1?

        # 3. Update Damage Scaling
        for ball in active_balls:
            # Replicating your original logic: Knife wielders scale linearly, bare-fist scales exponentially
            if ball.knife_length == 0:
                ball.dmg = 5 * (2 ** ball.hits)
            else:
                ball.dmg = 20 + ball.hits * 5