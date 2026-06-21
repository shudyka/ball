import pygame
import math
import random
from classes import Ball
from engine import Arena

pygame.init()
screen = pygame.display.set_mode((1000, 1000))
pygame.display.set_caption("Ball Fight")
font = pygame.font.SysFont(None, 60)

# Initialize Arena
arena = Arena(left=50, top=50, right=750, bottom=750)

num_balls = 10
ball_radius = 30
spawned_positions = []  # Keep track of where we've already put balls

for _ in range(num_balls):
    valid_position = False

    # Keep rolling random coordinates until we find an empty spot
    while not valid_position:
        # Pick a spot safely inside the bounds (padding by the radius so they don't spawn in walls)
        start_x = random.randint(50 + ball_radius, 750 - ball_radius)
        start_y = random.randint(50 + ball_radius, 750 - ball_radius)

        valid_position = True

        # Check this new spot against every ball we've already placed
        for px, py in spawned_positions:
            dist = math.hypot(start_x - px, start_y - py)
            # If distance is less than two radiuses (plus a 5px buffer), they overlap!
            if dist < (ball_radius * 2) + 5:
                valid_position = False
                break  # Break the inner loop to roll coordinates again

    # If we made it here, the position is safe. Save it.
    spawned_positions.append((start_x, start_y))

    # Generate the rest of the stats
    start_vx = random.uniform(-0.5, 0.5)
    start_vy = random.uniform(-0.5, 0.5)
    k_len = 30 if random.choice([True, False]) else 0

    new_ball = Ball(
        x=start_x, y=start_y, radius=ball_radius, hp=500, dmg=10,
        vx=start_vx, vy=start_vy, hits=0, angle=0, spin=1,
        last_hit=0, knife_length=k_len, last_damaged=0
    )
    arena.add_ball(new_ball)

running = True
while running:
    for event in pygame.event.get():
        if event.type == pygame.QUIT:
            running = False

    # --- GAME LOGIC ---
    current_time = pygame.time.get_ticks()
    arena.update(current_time)

    # --- DRAWING ---
    screen.fill((30, 30, 30))
    pygame.draw.rect(screen, (200, 200, 200), (50, 50, 700, 700), 3)

    for idx, ball in enumerate(arena.balls):
        if ball.is_dead():
            continue

        # Draw Ball
        pygame.draw.circle(screen, (200, 200, 200), (int(ball.x), int(ball.y)), int(ball.radius), 3)
        label = font.render(str(idx), True, (200, 200, 200))
        screen.blit(label, (int(ball.x) - label.get_width() // 2, int(ball.y) - label.get_height() // 2))

        # Draw Knife
        if ball.knife_length > 0:
            knife_x = ball.x + math.cos(ball.angle) * ball.radius
            knife_y = ball.y + math.sin(ball.angle) * ball.radius
            tip_x = ball.x + math.cos(ball.angle) * (ball.radius + ball.knife_length)
            tip_y = ball.y + math.sin(ball.angle) * (ball.radius + ball.knife_length)
            pygame.draw.line(screen, (200, 200, 200), (int(knife_x), int(knife_y)), (int(tip_x), int(tip_y)), 20)

        # Hp bars
        bar_width = 50
        bar_height = 6

        # Calculate percentage (assuming 250 is the max starting HP)
        hp_percent = max(0, ball.hp) / 500

        # Position the bar slightly above the ball
        bar_x = int(ball.x - bar_width / 2)
        bar_y = int(ball.y - ball.radius - 15)

        # Draw the red background (missing health)
        pygame.draw.rect(screen, (200, 50, 50), (bar_x, bar_y, bar_width, bar_height))

        # Draw the green foreground (current health)
        if hp_percent > 0:
            current_bar_width = int(bar_width * hp_percent)
            pygame.draw.rect(screen, (50, 200, 50), (bar_x, bar_y, current_bar_width, bar_height))

    # UI Stats (hardcoded for the first two balls just for this test phase)
    if len(arena.balls) >= 2:
        # HP
        screen.blit(font.render(f"HP 0: {arena.balls[0].hp:.0f}", True, (200, 200, 200)), (10, 800))
        screen.blit(font.render(f"HP 1: {arena.balls[1].hp:.0f}", True, (200, 200, 200)), (300, 800))
        # DMG
        screen.blit(font.render(f"Dmg 0: {arena.balls[0].dmg:.0f}", True, (200, 200, 200)), (10, 900))
        screen.blit(font.render(f"Dmg 1: {arena.balls[1].dmg:.0f}", True, (200, 200, 200)), (300, 900))


    pygame.display.flip()

pygame.quit()