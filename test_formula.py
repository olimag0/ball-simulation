"""
Checks that the bounce-count formula gives the same answer as the
bounce-by-bounce simulation, for 20,000 random throws.

Run with:  python test_formula.py
"""

import random

from ball_simulation import predicted_bounces, simulate

random.seed(1)  # the same random throws every time
mismatches = 0

for _ in range(20000):
    # a random throw: height, radius, speed, angle, friction, restitution
    s = random.uniform(0, 10)
    R = random.uniform(0.01, 0.5)
    v = random.uniform(0.5, 20)
    angle_deg = random.uniform(1, 89)
    F_r = random.uniform(0.01, 0.99)
    R_c = random.uniform(0.05, 0.95)

    result = simulate(s, R, v, angle_deg, F_r, R_c, C_rr=0.05)
    formula = predicted_bounces(s, R, v, angle_deg, F_r, R_c)

    if formula != (result["bounces"], result["condition1"]):
        mismatches += 1
        print("Mismatch:", s, R, v, angle_deg, F_r, R_c, formula, result["bounces"])

print(f"{mismatches} mismatches out of 20000 random throws")

# fail loudly if the formula and the simulation ever disagree
assert mismatches == 0, f"{mismatches} throws where the formula and simulation disagree"
