import pygame
import math
import random
from classes import Ball

pygame.init()

screen = pygame.display.set_mode((600, 700))
pygame.display.set_caption("Ball Fight")

font = pygame.font.SysFont(None, 60)

angle = 0
arena_left, arena_right = 50, 550
arena_top, arena_bottom = 50, 550
ball_a = Ball(x=200, y=300, radius=43, hp=2500, dmg=10, vx=0.2, vy=0.2)
ball_b = Ball(x=400, y=300, radius=43, hp=2500, dmg=10, vx=-0.2, vy=0.2)
a_hits = 0
b_hits = 0
spin = 1
last_hit = 0

running = True
while running:
    for event in pygame.event.get():
        if event.type == pygame.QUIT:
            running = False
    ball_a.x += ball_a.vx
    ball_a.y += ball_a.vy
    ball_b.x += ball_b.vx
    ball_b.y += ball_b.vy
    knife_x = ball_b.x + math.cos(angle) * ball_b.radius
    knife_y = ball_b.y + math.sin(angle) * ball_b.radius
    knife_length = 50
    tip_x = ball_b.x + math.cos(angle) * (ball_b.radius + knife_length)
    tip_y = ball_b.y + math.sin(angle) * (ball_b.radius + knife_length)
    angle += 0.005 * spin
    current_time = pygame.time.get_ticks()
    #bounce off arena
    if ball_a.x - ball_a.radius <= arena_left or ball_a.x + ball_a.radius >= arena_right:
        ball_a.vx *= -1
    if ball_a.y - ball_a.radius <= arena_top or ball_a.y + ball_a.radius >= arena_bottom:
        ball_a.vy *= -1
    if ball_b.x - ball_b.radius <= arena_left or ball_b.x + ball_b.radius >= arena_right:
        ball_b.vx *= -1
    if ball_b.y - ball_b.radius <= arena_top or ball_b.y + ball_b.radius >= arena_bottom:
        ball_b.vy *= -1

    #bounce off each other
    dx = ball_b.x - ball_a.x
    dy = ball_b.y - ball_a.y
    ix = ball_a.x - tip_x
    iy = ball_a.y - tip_y
    dist = math.hypot(ix, iy)
    nx = ix / dist
    ny = iy / dist
    distance = math.hypot(dx, dy)
    if not ball_a.is_dead() and not ball_b.is_dead():
        if distance < ball_a.radius + ball_b.radius:
            ball_a.vx *= -1
            ball_a.vy *= -1
            ball_b.vx *= -1
            ball_b.vy *= -1
            ball_a.vx = ball_a.vx + random.uniform(0.1, 0.2) - random.uniform(0.1, 0.2)
            ball_a.vy = ball_a.vy + random.uniform(0.1, 0.2) - random.uniform(0.1, 0.2)
            ball_b.vx = ball_b.vx + random.uniform(0.1, 0.2) - random.uniform(0.1, 0.2)
            ball_b.vy = ball_b.vy + random.uniform(0.1, 0.2) - random.uniform(0.1, 0.2)
            ball_b.attack(ball_a)
            ball_a.attack(ball_b)
            a_hits += 1
            ball_b.hp += 0.15 * ball_b.dmg
            b_hits += 1
        if dist < ball_a.radius and current_time - last_hit > 300:
            ball_a.vx += nx * 1.05
            ball_a.vy += ny * 1.05
            spin *= -1
            last_hit = pygame.time.get_ticks()

    ball_a.dmg = 5 * (2 ** a_hits)
    ball_b.dmg = 20 + b_hits * 5

    #max speed
    max_speed = 1.5
    speed_a = math.hypot(ball_a.vx, ball_a.vy)
    speed_b = math.hypot(ball_b.vx, ball_b.vy)
    if speed_a > max_speed:
        ball_a.vx = ball_a.vx / speed_a * max_speed
        ball_a.vy = ball_a.vy / speed_a * max_speed
    if speed_b > max_speed:
        ball_b.vx = ball_b.vx / speed_b * max_speed
        ball_b.vy = ball_b.vy / speed_b * max_speed
    # min speed
    min_speed = 0.3
    if speed_a < min_speed:
        ball_a.vx = ball_a.vx / speed_a * min_speed
        ball_a.vy = ball_a.vy / speed_a * min_speed
    if speed_b < min_speed:
        ball_b.vx = ball_b.vx / speed_b * min_speed
        ball_b.vy = ball_b.vy / speed_b * min_speed



    screen.fill((30, 30, 30))  # dark background
    # draw the square arena
    pygame.draw.rect(screen, (200, 200, 200), (50, 50, 500, 500), 3)



    # ball A
    if not ball_a.is_dead():
        pygame.draw.circle(screen, (200, 200, 200), (int(ball_a.x), int(ball_a.y)), int(ball_a.radius), 3)
        label_a = font.render("A", True, (200, 200, 200))
        screen.blit(label_a, (int(ball_a.x) - label_a.get_width() // 2, int(ball_a.y) - label_a.get_height() // 2))


    # ball B
    if not ball_b.is_dead():
        pygame.draw.circle(screen, (200, 200, 200), (int(ball_b.x), int(ball_b.y)), int(ball_b.radius), 3)
        label_b = font.render("B", True, (200, 200, 200))
        screen.blit(label_b, (int(ball_b.x) - label_b.get_width() // 2, int(ball_b.y) - label_b.get_height() // 2))
        #weapon

        pygame.draw.line(screen, (200, 200, 200), (int(knife_x), int(knife_y)), (int(tip_x), int(tip_y)), 20)


    #speed text
    speed_text_a = font.render(f"Speed A: {speed_a:.2f}", True, (200, 200, 200))
    screen.blit(speed_text_a, (10, 10))
    speed_text_b = font.render(f"Speed B: {speed_b:.2f}", True, (200, 200, 200))
    screen.blit(speed_text_b, (300, 10))

    #hp text
    hp_text_a = font.render(f"HP A: {ball_a.hp:.0f}", True, (200, 200, 200))
    screen.blit(hp_text_a, (10, 560))
    hp_text_b = font.render(f"HP B: {ball_b.hp:.0f}", True, (200, 200, 200))
    screen.blit(hp_text_b, (300, 560))

    #dmg text
    dmg_text_a = font.render(f"Dmg A: {ball_a.dmg:.0f}", True, (200, 200, 200))
    screen.blit(dmg_text_a, (10, 650))
    dmg_text_b = font.render(f"Dmg B: {ball_b.dmg:.0f}", True, (200, 200, 200))
    screen.blit(dmg_text_b, (300, 650))

    pygame.display.flip()

pygame.quit()