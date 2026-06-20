import math
import random
from classes import Ball


# ── Core simulation (no pygame) ────────────────────────────────────────────────

def simulate_fight(max_ticks: int = 200_000) -> dict:
    arena_left, arena_right = 50, 550
    arena_top, arena_bottom = 50, 550

    ball_a = Ball(x=200, y=300, radius=43, hp=2500, dmg=10, vx=0.2,  vy=0.2)
    ball_b = Ball(x=400, y=300, radius=43, hp=2500, dmg=10, vx=-0.2, vy=0.2)

    a_hits = 0
    b_hits = 0
    spin    = 1
    angle   = 0.0
    last_knife_hit = 0   # replaces pygame.time.get_ticks()

    for tick in range(max_ticks):
        # ── move ──────────────────────────────────────────────────────────────
        ball_a.x += ball_a.vx;  ball_a.y += ball_a.vy
        ball_b.x += ball_b.vx;  ball_b.y += ball_b.vy

        # ── knife tip ─────────────────────────────────────────────────────────
        knife_length = 50
        tip_x = ball_b.x + math.cos(angle) * (ball_b.radius + knife_length)
        tip_y = ball_b.y + math.sin(angle) * (ball_b.radius + knife_length)
        knife_x = ball_b.x + math.cos(angle) * ball_b.radius
        knife_y = ball_b.y + math.sin(angle) * ball_b.radius
        angle += 0.005 * spin

        # ── arena bounce ──────────────────────────────────────────────────────
        if ball_a.x - ball_a.radius <= arena_left  or ball_a.x + ball_a.radius >= arena_right:
            ball_a.vx *= -1
        if ball_a.y - ball_a.radius <= arena_top   or ball_a.y + ball_a.radius >= arena_bottom:
            ball_a.vy *= -1
        if ball_b.x - ball_b.radius <= arena_left  or ball_b.x + ball_b.radius >= arena_right:
            ball_b.vx *= -1
        if ball_b.y - ball_b.radius <= arena_top   or ball_b.y + ball_b.radius >= arena_bottom:
            ball_b.vy *= -1

        # ── combat ────────────────────────────────────────────────────────────
        dx = ball_b.x - ball_a.x
        dy = ball_b.y - ball_a.y
        distance = math.hypot(dx, dy)

        ix = ball_a.x - tip_x
        iy = ball_a.y - tip_y
        dist = math.hypot(ix, iy)

        if not ball_a.is_dead() and not ball_b.is_dead():
            # ball-to-ball collision
            if distance < ball_a.radius + ball_b.radius:
                ball_a.vx *= -1;  ball_a.vy *= -1
                ball_b.vx *= -1;  ball_b.vy *= -1
                ball_a.vx += random.uniform(0.1, 0.2) - random.uniform(0.1, 0.2)
                ball_a.vy += random.uniform(0.1, 0.2) - random.uniform(0.1, 0.2)
                ball_b.vx += random.uniform(0.1, 0.2) - random.uniform(0.1, 0.2)
                ball_b.vy += random.uniform(0.1, 0.2) - random.uniform(0.1, 0.2)
                ball_b.attack(ball_a)
                ball_a.attack(ball_b)
                a_hits += 1
                ball_b.hp += 0.15 * ball_b.dmg   # B heals on collision
                b_hits += 1

            # knife-stab: cooldown of 300 ticks (same logic as 300 ms at ~1 tick/ms)
            if dist < ball_a.radius and tick - last_knife_hit > 300:
                nx = ix / dist if dist > 0 else 0
                ny = iy / dist if dist > 0 else 0
                ball_a.vx += nx * 1.05
                ball_a.vy += ny * 1.05
                spin *= -1
                last_knife_hit = tick

        # ── damage scaling ────────────────────────────────────────────────────
        ball_a.dmg = 5 * (2 ** a_hits)
        ball_b.dmg = 20 + b_hits * 5

        # ── speed clamp ───────────────────────────────────────────────────────
        max_speed = 1.5
        min_speed = 0.3
        for ball in (ball_a, ball_b):
            speed = math.hypot(ball.vx, ball.vy)
            if speed == 0:
                continue
            if speed > max_speed:
                ball.vx = ball.vx / speed * max_speed
                ball.vy = ball.vy / speed * max_speed
            elif speed < min_speed:
                ball.vx = ball.vx / speed * min_speed
                ball.vy = ball.vy / speed * min_speed

        # ── check for end ─────────────────────────────────────────────────────
        a_dead = ball_a.is_dead()
        b_dead = ball_b.is_dead()
        if a_dead or b_dead:
            if a_dead and b_dead:
                winner = "Draw"
            elif a_dead:
                winner = "B"
            else:
                winner = "A"
            return dict(
                winner=winner, ticks=tick,
                a_hp=max(0, ball_a.hp), b_hp=max(0, ball_b.hp),
                a_hits=a_hits, b_hits=b_hits,
                a_dmg=ball_a.dmg,  b_dmg=ball_b.dmg,
            )

    return dict(
        winner="Timeout", ticks=max_ticks,
        a_hp=ball_a.hp, b_hp=ball_b.hp,
        a_hits=a_hits, b_hits=b_hits,
        a_dmg=ball_a.dmg, b_dmg=ball_b.dmg,
    )


# ── Statistics ─────────────────────────────────────────────────────────────────

def run_simulations(n: int = 100) -> None:
    print(f"\nRunning {n} simulations…", flush=True)
    results = [simulate_fight() for _ in range(n)]

    winners  = [r["winner"] for r in results]
    a_wins   = winners.count("A")
    b_wins   = winners.count("B")
    draws    = winners.count("Draw")
    timeouts = winners.count("Timeout")

    ticks_list = [r["ticks"] for r in results]
    avg_ticks  = sum(ticks_list) / n
    min_ticks  = min(ticks_list)
    max_ticks_ = max(ticks_list)

    a_win_res = [r for r in results if r["winner"] == "A"]
    b_win_res = [r for r in results if r["winner"] == "B"]

    def avg(lst): return sum(lst) / len(lst) if lst else 0

    W = 46
    print(f"\n{'═' * W}")
    print(f"  BALL FIGHT SIMULATION  ·  {n} rounds")
    print(f"{'═' * W}")
    print(f"  {'Winner':<14}  {'Count':>6}  {'%':>7}")
    print(f"  {'-'*14}  {'-'*6}  {'-'*7}")
    print(f"  {'A':<14}  {a_wins:>6}  {a_wins/n*100:>6.1f}%")
    print(f"  {'B':<14}  {b_wins:>6}  {b_wins/n*100:>6.1f}%")
    print(f"  {'Draw':<14}  {draws:>6}  {draws/n*100:>6.1f}%")
    print(f"  {'Timeout':<14}  {timeouts:>6}  {timeouts/n*100:>6.1f}%")

    print(f"\n  Fight duration (ticks @ ~60fps ≈ seconds/60)")
    print(f"  {'Avg':<10} {avg_ticks:>8.0f}")
    print(f"  {'Min':<10} {min_ticks:>8}")
    print(f"  {'Max':<10} {max_ticks_:>8}")

    if a_win_res:
        print(f"\n  When A wins ({len(a_win_res)} fights):")
        print(f"    Avg HP remaining : {avg([r['a_hp'] for r in a_win_res]):>8.0f}")
        print(f"    Avg hits landed  : {avg([r['a_hits'] for r in a_win_res]):>8.1f}")
        print(f"    Avg final DMG    : {avg([r['a_dmg'] for r in a_win_res]):>8.0f}")

    if b_win_res:
        print(f"\n  When B wins ({len(b_win_res)} fights):")
        print(f"    Avg HP remaining : {avg([r['b_hp'] for r in b_win_res]):>8.0f}")
        print(f"    Avg hits landed  : {avg([r['b_hits'] for r in b_win_res]):>8.1f}")
        print(f"    Avg final DMG    : {avg([r['b_dmg'] for r in b_win_res]):>8.0f}")

    # Hits histogram (buckets of 5)
    all_hits = [r["a_hits"] for r in results]   # a_hits == b_hits per collision
    bucket_size = 5
    if all_hits:
        lo = (min(all_hits) // bucket_size) * bucket_size
        hi = (max(all_hits) // bucket_size) * bucket_size + bucket_size
        print(f"\n  Hits-per-fight distribution (bucket={bucket_size}):")
        for start in range(lo, hi, bucket_size):
            count = sum(1 for h in all_hits if start <= h < start + bucket_size)
            bar   = "█" * count
            print(f"    {start:>3}–{start+bucket_size-1:<3}  {bar:<{n//5}} {count}")

    print(f"{'═' * W}\n")


if __name__ == "__main__":
    import sys
    n = int(sys.argv[1]) if len(sys.argv) > 1 else 100
    run_simulations(n)