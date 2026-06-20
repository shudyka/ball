import pygame
import math
from classes import Ball
from engine import Arena

pygame.init()
screen = pygame.display.set_mode((1000, 1000))
pygame.display.set_caption("Ball Fight")
font = pygame.font.SysFont(None, 60)

# Initialize Arena
arena = Arena(left=50, top=50, right=750, bottom=750)

# Create 2 balls (still doing 2 just to verify the refactor works)
ball_a = Ball(x=200, y=300, radius=43, hp=250, dmg=10, vx=0.2, vy=0.2, hits=0, angle=0, spin=1, last_hit=0,
              knife_length=0, last_damaged=0)
ball_b = Ball(x=400, y=300, radius=43, hp=250, dmg=10, vx=-0.2, vy=0.2, hits=0, angle=0, spin=1, last_hit=0,
              knife_length=50, last_damaged=0)

arena.add_ball(ball_a)
arena.add_ball(ball_b)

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
        label = font.render(str(idx), True, (200, 200, 200))  # Replaced "A" and "B" with index numbers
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
        hp_percent = max(0, ball.hp) / 250.0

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