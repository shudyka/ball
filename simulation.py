from classes import Ball
from engine import Arena


# ── Core simulation (uses engine.py logic) ────────────────────────────────────

def simulate_fight(max_ticks: int = 200_000) -> dict:
    # Initialize Arena
    arena = Arena(left=50, top=50, right=750, bottom=750)

    # Create our two test subjects (starting speeds lowered slightly)
    ball_a = Ball(x=200, y=300, radius=43, hp=250, dmg=10, vx=0.1, vy=0.1, hits=0, angle=0, spin=1, last_hit=0,
                  knife_length=0, last_damaged=0)
    ball_b = Ball(x=400, y=300, radius=43, hp=250, dmg=10, vx=-0.1, vy=0.1, hits=0, angle=0, spin=1, last_hit=0,
                  knife_length=50, last_damaged=0)

    arena.add_ball(ball_a)
    arena.add_ball(ball_b)

    for tick in range(max_ticks):
        # The 'tick' acts as our current_time in milliseconds for the knife cooldown
        arena.update(tick)

        # ── Check for end condition ──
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
                a_hits=ball_a.hits, b_hits=ball_b.hits,  # Now grabbing hits directly from the ball objects
                a_dmg=ball_a.dmg, b_dmg=ball_b.dmg,
            )

    return dict(
        winner="Timeout", ticks=max_ticks,
        a_hp=ball_a.hp, b_hp=ball_b.hp,
        a_hits=ball_a.hits, b_hits=ball_b.hits,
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