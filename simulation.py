from classes import Ball
from engine import Arena
import random
import math

# ── Core simulation (uses engine.py logic) ────────────────────────────────────

def simulate_fight(max_ticks: int = 200_000) -> dict:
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
        k_len = 50 if random.choice([True, False]) else 0

        new_ball = Ball(
            x=start_x, y=start_y, radius=ball_radius, hp=250, dmg=10,
            vx=start_vx, vy=start_vy, hits=0, angle=0, spin=1,
            last_hit=0, knife_length=k_len, last_damaged=0
        )
        arena.add_ball(new_ball)

    for tick in range(max_ticks):
        arena.update(tick)

        # ── Check for end condition ──
        # Filter the list to only find balls that are still alive
        alive_balls = [b for b in arena.balls if not b.is_dead()]

        # If 1 or 0 balls are left, the battle royale is over!
        if len(alive_balls) <= 1:
            if len(alive_balls) == 0:
                winner_type = "Draw (Mutual Destruction)"
                final_hp = 0
            else:
                winner = alive_balls[0]
                winner_type = "Knife" if winner.knife_length > 0 else "Fists"
                final_hp = winner.hp

            return dict(
                winner=winner_type,
                ticks=tick,
                final_hp=final_hp
            )

    return dict(winner="Timeout", ticks=max_ticks, final_hp=0)
# ── Statistics ─────────────────────────────────────────────────────────────────

def run_simulations(n: int = 100) -> None:
    print(f"\nRunning {n} simulations…", flush=True)
    results = [simulate_fight() for _ in range(n)]

    winners    = [r["winner"] for r in results]
    knife_wins = winners.count("Knife")
    fists_wins = winners.count("Fists")
    draws      = winners.count("Draw (Mutual Destruction)")
    timeouts   = winners.count("Timeout")

    ticks_list = [r["ticks"] for r in results]
    avg_ticks  = sum(ticks_list) / n
    min_ticks  = min(ticks_list)
    max_ticks_ = max(ticks_list)

    knife_win_res = [r for r in results if r["winner"] == "Knife"]
    fists_win_res = [r for r in results if r["winner"] == "Fists"]

    def avg(lst): return sum(lst) / len(lst) if lst else 0

    W = 55
    print(f"\n{'═' * W}")
    print(f"  10-BALL BATTLE ROYALE SIMULATION  ·  {n} rounds")
    print(f"{'═' * W}")
    print(f"  {'Winner Type':<20}  {'Count':>6}  {'%':>7}")
    print(f"  {'-'*20}  {'-'*6}  {'-'*7}")
    print(f"  {'Knife Users':<20}  {knife_wins:>6}  {knife_wins/n*100:>6.1f}%")
    print(f"  {'Bare-Fist Users':<20}  {fists_wins:>6}  {fists_wins/n*100:>6.1f}%")
    print(f"  {'Mutual Destruction':<20}  {draws:>6}  {draws/n*100:>6.1f}%")
    print(f"  {'Timeout':<20}  {timeouts:>6}  {timeouts/n*100:>6.1f}%")

    print(f"\n  Fight duration (ticks @ ~60fps ≈ seconds/60)")
    print(f"  {'Avg':<10} {avg_ticks:>8.0f}")
    print(f"  {'Min':<10} {min_ticks:>8}")
    print(f"  {'Max':<10} {max_ticks_:>8}")

    if knife_win_res:
        print(f"\n  When a Knife User wins ({len(knife_win_res)} fights):")
        print(f"    Avg HP remaining : {avg([r['final_hp'] for r in knife_win_res]):>8.0f}")

    if fists_win_res:
        print(f"\n  When a Bare-Fist User wins ({len(fists_win_res)} fights):")
        print(f"    Avg HP remaining : {avg([r['final_hp'] for r in fists_win_res]):>8.0f}")

    # Final HP histogram (buckets of 25)
    all_hp = [r["final_hp"] for r in results if r["winner"] not in ("Timeout", "Draw (Mutual Destruction)")]
    bucket_size = 25
    if all_hp:
        lo = (min(all_hp) // bucket_size) * bucket_size
        hi = (max(all_hp) // bucket_size) * bucket_size + bucket_size
        print(f"\n  Winner Final HP distribution (bucket={bucket_size}):")
        for start in range(int(lo), int(hi), bucket_size):
            count = sum(1 for h in all_hp if start <= h < start + bucket_size)
            bar   = "█" * count
            # Use min() to prevent the bar from wrapping if n is very large
            print(f"    {start:>3.0f}–{start+bucket_size-1:<3.0f}  {bar:<{min(40, n//5)}} {count}")

    print(f"{'═' * W}\n")


if __name__ == "__main__":
    import sys
    n = int(sys.argv[1]) if len(sys.argv) > 1 else 100
    run_simulations(n)