"""
Compare Balls

Throws the three ready-made balls from ball_simulation.py in exactly the same
way and draws their paths on one graph, so you can see how the type of ball
changes the bounces and where it stops.

Run with:  python compare_balls.py
"""

import matplotlib.pyplot as plt

from ball_simulation import PRESETS, simulate, trajectory

# the same throw for every ball
s = 1.0          # starting height (m)
v = 8.0          # starting speed (m/s)
angle_deg = 45   # angle up from the horizontal (deg)

fig, ax = plt.subplots(figsize=(10, 4))

for name, p in PRESETS.values():
    R, R_c, F_r, C_rr = p["R"], p["R_c"], p["F_r"], p["C_rr"]

    # the results (bounces, where it stops) and the path to draw
    result = simulate(s, R, v, angle_deg, F_r, R_c, C_rr)
    T, X, Y, PHI = trajectory(s, R, v, angle_deg, F_r, R_c, C_rr, rest_time=0)
    bottom = [y - R for y in Y]  # plot the bottom of the ball

    line, = ax.plot(X, bottom, lw=1.5,
                    label=f"{name}: e = {R_c}, μ = {F_r}, stops at {result['rest_distance']:.1f} m")
    # a dot where each ball comes to rest, in the same colour as its path
    ax.plot(X[-1], 0, "o", color=line.get_color())

ax.axhline(0, color="black", lw=1)
ax.set_xlabel("x (m)")
ax.set_ylabel("height (m)")
ax.set_title(f"Three balls thrown from {s:g} m at {v:g} m/s, {angle_deg:g}° up "
             "(no air resistance, so they roll much further than real balls would)")
ax.legend(fontsize=8)
fig.tight_layout()

fig.savefig("compare_balls.png", dpi=100)  # saved for the README
plt.show()
