"""
Ball Simulation

Models a ball thrown from a height that bounces along rough ground until it
starts to roll, then animates it.

Same model as ball_simulation.ipynb:
  - each bounce:  v_y after = e * v_y before
  - friction while sliding:  delta v_x = -mu (1 + e) v_y before
  - spin (solid sphere, I = 2/5 m R^2):  delta omega = 5/2 mu (1 + e) v_y before / R
  - friction stops once v_x = R * omega (the ball rolls)
  - rolling resistance then slows it at C_rr * g until it stops

Run with:  python ball_simulation.py
"""

import math

import matplotlib.pyplot as plt
from matplotlib.animation import FuncAnimation
from matplotlib.patches import Circle

g = 9.81  # gravity (m/s^2)

# Ready-made balls: radius R (m), restitution e, friction mu, rolling resistance C_rr.
# e and R come from each sport's official rules; mu and C_rr are rough guesses.
PRESETS = {
    "1": ("tennis ball on a hard court",  {"R": 0.0335, "R_c": 0.75, "F_r": 0.6, "C_rr": 0.02}),
    "2": ("basketball on a wooden floor", {"R": 0.12,   "R_c": 0.77, "F_r": 0.5, "C_rr": 0.01}),
    "3": ("table tennis ball on a table", {"R": 0.02,   "R_c": 0.9,  "F_r": 0.3, "C_rr": 0.01}),
}


def ask(prompt, default, low=None, high=None):
    """Ask for a number; pressing Enter uses the default."""
    while True:
        text = input(f"{prompt} [{default}]: ").strip()
        if text == "":
            return default
        try:
            value = float(text)
        except ValueError:
            print("Error: Please enter a valid number.")
            continue
        # low and high are strict limits (the value must lie between them)
        if (low is not None and value <= low) or (high is not None and value >= high):
            print(f"Error: must be between {low} and {high}. Try again.")
            continue
        return value


def bounce(vx, omega, vy_before, R, F_r, R_c):
    """
    What one bounce does to the horizontal velocity and the spin.

    The ground gives a vertical impulse (per unit mass) of J = (1 + e) v_y before.
    While the ball slides, friction gives a horizontal impulse of F_r * J, which
    slows the ball (delta v_x = -F_r J) and spins it up (delta omega = 5/2 F_r J / R).

    Together these cut the slip (v_x - R omega) by 7/2 F_r J. If that is more than
    the slip there is, the ball reaches rolling part way through the bounce, and
    angular momentum about the contact point gives v_x = (5 v_x + 2 R omega) / 7.
    """
    J = (1 + R_c) * vy_before
    slip = vx - R * omega

    if 3.5 * F_r * J >= slip:
        # enough friction to stop the sliding: the ball leaves the bounce rolling
        vx = (5 * vx + 2 * R * omega) / 7
        omega = vx / R
    else:
        # still sliding after the bounce: friction acts for the whole impact
        vx = vx - F_r * J
        omega = omega + 2.5 * F_r * J / R

    return vx, omega


def predicted_bounces(s, R, v, angle_deg, F_r, R_c):
    """
    The number of bounces before it stops skidding, straight from a formula
    (no loop over bounces). Returns (bounces, True) if it stops skidding, or
    (bounces, False) if the bounces die away first.

    The slip starts at u0 = v_x (no spin). While it skids, bounce k removes
    7/2 mu (1 + e) v1 e^(k-1) of slip, where v1 is the first impact speed,
    because each bounce lands at e times the speed of the one before.
    So after n bounces the total removed is a geometric series:

        D (1 - e^n) / (1 - e),   with D = 7/2 mu (1 + e) v1

    It stops skidding on the first n where this is at least u0, i.e.

        e^n <= q,   q = 1 - u0 (1 - e) / D,   so   n = ceil( ln q / ln e ).

    If q <= 0 even infinitely many bounces can't remove all the slip.
    """
    a_rad = math.radians(angle_deg)
    u0 = v * math.cos(a_rad)
    v1 = math.sqrt((v * math.sin(a_rad))**2 + 2 * g * s)
    D = 3.5 * F_r * (1 + R_c) * v1

    # the simulation stops counting once the bounces drop below 0.01 m/s:
    # the first n with v1 e^n < 0.01
    if v1 > 0.01:
        n_die = math.floor(math.log(0.01 / v1) / math.log(R_c)) + 1
    else:
        n_die = 1

    if u0 == 0:
        return 1, True  # no slip to remove
    q = 1 - u0 * (1 - R_c) / D if D > 0 else -1
    if q <= 0:
        return n_die, False  # never stops skidding while bouncing
    n = max(1, math.ceil(math.log(q) / math.log(R_c)))
    if n > n_die:
        return n_die, False  # the bounces die away first
    return n, True


def simulate(s, R, v, angle_deg, F_r, R_c, C_rr):
    """
    Bounce by bounce, find when the ball starts to roll (same as the notebook).
    Returns a dictionary of results.
    """
    # split the starting velocity into horizontal and vertical parts
    a_rad = math.radians(angle_deg)
    initial_v_x = v * math.cos(a_rad)
    initial_v_y = v * math.sin(a_rad)

    # first flight from height s: solve s + v_y t - g t^2 / 2 = 0 (positive root)
    t_first = (initial_v_y + math.sqrt(initial_v_y**2 + 2 * g * s)) / g
    # speed it hits the ground at, from v^2 = u^2 + 2as
    v_y_impact = math.sqrt(initial_v_y**2 + 2 * g * s)

    current_vx = initial_v_x
    current_vy_before = v_y_impact
    current_omega = 0.0  # the ball starts with no spin
    bounce_count = 0
    distance = initial_v_x * t_first

    # go bounce by bounce until it stops sliding or the bounces die away
    while True:
        bounce_count += 1

        current_vx, current_omega = bounce(
            current_vx, current_omega, current_vy_before, R, F_r, R_c
        )
        current_vy = R_c * current_vy_before  # restitution

        condition1 = abs(current_vx - R * current_omega) < 1e-9  # v_x = R omega
        condition2 = current_vy < 0.01  # bounces too small to matter

        if condition1 or condition2:
            break

        # flight to the next bounce lasts 2 v_y / g, at constant v_x
        distance += current_vx * (2 * current_vy / g)
        current_vy_before = current_vy  # it lands at the speed it left at

    # if the bounces died away first, it slides along the ground until v_x = R omega.
    # sliding friction F_r g slows it and spins it up, so the slip falls at 7/2 F_r g
    slide_time = slide_distance = 0.0
    if not condition1:
        slip = current_vx - R * current_omega
        slide_time = slip / (3.5 * F_r * g)
        slide_distance = current_vx * slide_time - 0.5 * F_r * g * slide_time**2

    # --- coming to rest ---
    # carry on through any bounces left (once rolling they don't change v_x),
    # adding up the distance and time, until the bounces die away
    rest_x = distance
    rest_t = t_first
    vx, w, vyb, vy = current_vx, current_omega, current_vy_before, current_vy
    # time of the flights before the bounce where the loop stopped
    for k in range(1, bounce_count):
        rest_t += 2 * v_y_impact * R_c**k / g
    while vy >= 0.01:
        rest_x += vx * 2 * vy / g
        rest_t += 2 * vy / g
        vyb = vy
        vx, w = bounce(vx, w, vyb, R, F_r, R_c)
        vy = R_c * vyb

    # any sliding left once it is on the ground
    t_s = max(0.0, (vx - R * w) / (3.5 * F_r * g))
    rest_x += vx * t_s - 0.5 * F_r * g * t_s**2
    rest_t += t_s
    roll_speed = vx - F_r * g * t_s

    # rolling resistance slows it at C_rr g: stops after v / (C_rr g) seconds
    # and v^2 / (2 C_rr g) metres (with C_rr = 0 it would roll forever)
    if C_rr > 0:
        rest_x += roll_speed**2 / (2 * C_rr * g)
        rest_t += roll_speed / (C_rr * g)
    else:
        rest_x = rest_t = math.inf

    return {
        "roll_speed": roll_speed,
        "rest_distance": rest_x,
        "rest_time": rest_t,
        "slide_time": slide_time,
        "slide_distance": slide_distance,
        "t_first": t_first,
        "x_first": initial_v_x * t_first,
        "bounces": bounce_count,
        "distance": distance,
        "v_x": current_vx,
        "omega": current_omega,
        "v_y": current_vy,
        "condition1": condition1,
        "condition2": condition2,
    }


def trajectory(s, R, v, angle_deg, F_r, R_c, C_rr, dt=1 / 50, rest_time=1.0):
    """
    The full motion for the animation: every bounce until they die away,
    then any sliding left (constant friction), then rolling until rolling
    resistance stops it (and a moment at rest).
    Returns lists of time, x, y (centre of the ball) and the spin angle.
    """
    a_rad = math.radians(angle_deg)
    vx = v * math.cos(a_rad)
    vy = v * math.sin(a_rad)
    omega = 0.0

    # t = time, (x, y) = bottom of the ball, phi = how far it has turned
    t, x, y, phi = 0.0, 0.0, s, 0.0
    T, X, Y, PHI = [], [], [], []

    def record():
        T.append(t)
        X.append(x)
        Y.append(y + R)  # store the centre of the ball
        PHI.append(phi)

    # bouncing
    while True:
        # time until this flight lands (same root as the first flight)
        t_land = (vy + math.sqrt(vy**2 + 2 * g * y)) / g
        x0, y0, vy0, phi0, t0 = x, y, vy, phi, t

        # positions through the flight, one every dt seconds
        steps = max(1, int(t_land / dt))
        for k in range(steps):
            tau = k * dt
            t = t0 + tau
            x = x0 + vx * tau
            y = y0 + vy0 * tau - 0.5 * g * tau**2
            phi = phi0 - omega * tau  # minus: clockwise when moving right
            record()

        # move to the exact landing point
        t = t0 + t_land
        x = x0 + vx * t_land
        y = 0.0
        phi = phi0 - omega * t_land
        vy_before = abs(vy0 - g * t_land)  # speed coming down

        # the bounce
        vx, omega = bounce(vx, omega, vy_before, R, F_r, R_c)
        vy = R_c * vy_before

        if vy < 0.01:
            break

    # after bouncing: slide (if not rolling yet), then roll until it stops
    t_slide = max(0.0, (vx - R * omega) / (3.5 * F_r * g))
    vx_roll = vx - F_r * g * t_slide
    # rolling resistance: slows at a = C_rr g; with C_rr = 0, just show 3 s of rolling
    a_roll = C_rr * g
    t_roll = vx_roll / a_roll if a_roll > 0 else 3.0
    t_end = t + t_slide + t_roll + rest_time
    x0, phi0, t0, vx0, w0 = x, phi, t, vx, omega
    alpha = 2.5 * F_r * g / R  # angular acceleration from friction while sliding

    while t < t_end:
        t += dt
        tau = t - t0
        if tau <= t_slide:
            # sliding: v_x falls at F_r g, omega grows at alpha
            x = x0 + vx0 * tau - 0.5 * F_r * g * tau**2
            phi = phi0 - (w0 * tau + 0.5 * alpha * tau**2)
        else:
            # rolling: v_x = R omega, slowing at a_roll until it stops
            x_slide = x0 + vx0 * t_slide - 0.5 * F_r * g * t_slide**2
            phi_slide = phi0 - (w0 * t_slide + 0.5 * alpha * t_slide**2)
            r = min(tau - t_slide, t_roll)  # time spent rolling (stops at t_roll)
            rolled = vx_roll * r - 0.5 * a_roll * r**2
            x = x_slide + rolled
            phi = phi_slide - rolled / R
        y = 0.0
        record()

    return T, X, Y, PHI


def animate(s, R, v, angle_deg, F_r, R_c, C_rr, result, save_as=None, step=1):
    """Two panels: the whole path on top, and a close-up following the ball."""
    T, X, Y, PHI = trajectory(s, R, v, angle_deg, F_r, R_c, C_rr)

    fig, (top, zoom) = plt.subplots(
        2, 1, figsize=(9, 6), gridspec_kw={"height_ratios": [1, 1.3]}
    )
    fig.suptitle(
        f"h = {s:g} m, v = {v:g} m/s at {angle_deg:g}°, R = {R:g} m, "
        f"μ = {F_r:g}, e = {R_c:g}, C_rr = {C_rr:g}",
        fontsize=10,
    )

    # top panel: the whole path of the bottom of the ball, so bounces touch the ground
    Yb = [y - R for y in Y]
    top.plot(X, Yb, color="lightgrey", lw=1)
    top.axhline(0, color="black", lw=1)
    top.axvline(result["distance"], color="tab:red", ls="--", lw=1)
    label = "stops skidding (spin matches speed, v_x = Rω)" if result["condition1"] else "bounces die away"
    top.text(result["distance"], max(Yb) * 0.92,
             f"  {label}\n  ({result['bounces']} bounce{'' if result['bounces'] == 1 else 's'}, "
             f"{result['distance']:.1f} m)",
             color="tab:red", fontsize=8, va="top")
    # and a line where it comes to rest
    if math.isfinite(result["rest_distance"]):
        top.axvline(result["rest_distance"], color="tab:green", ls="--", lw=1)
        top.text(result["rest_distance"], max(Yb) * 0.6,
                 f"comes to rest  \n{result['rest_distance']:.1f} m  ",
                 color="tab:green", fontsize=8, va="top", ha="right")
    trail, = top.plot([], [], color="tab:blue", lw=1.5)
    dot, = top.plot([], [], "o", color="tab:blue", ms=6)
    top.set_xlim(0, max(X) * 1.02)
    top.set_ylim(0, max(max(Yb) * 1.1, 0.1))
    top.set_xlabel("x (m)")
    top.set_ylabel("height (m)")

    # bottom panel: a window around the ball, drawn to scale,
    # with a white line on the ball so you can see it spin
    # about 12 ball-widths, but never more than a third of the whole path
    # (and always at least wide enough to fit the ball)
    width = max(4 * R, min(max(12 * R, 1.0), max(X) / 3))
    height = max(width * 0.45, 2.6 * R)  # tall enough to fit the ball
    zoom.axhline(0, color="black", lw=2)
    zoom.set_aspect("equal")
    zoom.set_xlabel("close-up, following the ball")
    zoom.set_yticks([])
    ball = Circle((0, 0), R, fc="tab:blue", ec="navy", lw=1.5)
    zoom.add_patch(ball)
    spoke, = zoom.plot([], [], color="white", lw=2)
    info = zoom.text(0.01, 0.95, "", transform=zoom.transAxes, va="top",
                     fontsize=9, family="monospace")

    def frame(i):
        # move everything to where the ball is at frame i
        x, y, phi = X[i], Y[i], PHI[i]
        trail.set_data(X[: i + 1], Yb[: i + 1])
        dot.set_data([x], [Yb[i]])
        ball.center = (x, y)
        spoke.set_data([x, x + R * math.cos(phi)], [y, y + R * math.sin(phi)])
        zoom.set_xlim(x - width / 2, x + width / 2)
        bottom = max(-0.1 * height, y - height / 2)
        zoom.set_ylim(bottom, bottom + height)
        info.set_text(f"t = {T[i]:5.2f} s   x = {x:6.2f} m   height = {y - R:5.2f} m")
        return trail, dot, ball, spoke, info

    anim = FuncAnimation(fig, frame, frames=range(0, len(T), step),
                         interval=20 * step, blit=False)
    fig.tight_layout()
    if save_as:
        anim.save(save_as, writer="pillow", fps=50 // step)
    else:
        plt.show()
    return anim


def main():
    print("Ball Simulation (press Enter to use the value in brackets)\n")

    # choose a ready-made ball, or type in your own values
    print("Choose a ball:")
    for key, (name, _) in PRESETS.items():
        print(f"  {key}: {name}")
    print("  4: your own values (Enter = the example from the README)")
    choice = input("ball [4]: ").strip() or "4"

    s = ask("starting height (m)", 5.0, low=-1e-12)
    v = ask("starting velocity (m/s)", 10.0, low=0)
    angle_deg = ask("angle thrown at, up from the horizontal (deg)", 60.0, low=0, high=90)

    if choice in PRESETS:
        name, values = PRESETS[choice]
        R, R_c, F_r, C_rr = values["R"], values["R_c"], values["F_r"], values["C_rr"]
        print(f"Using a {name}: R = {R} m, e = {R_c}, mu = {F_r}, C_rr = {C_rr}")
    else:
        R = ask("radius of ball (m)", 0.1, low=0)
        # a radius over 1 m is a ball more than 2 m across: check it was meant
        while R > 1:
            if input(f"That's a ball {2 * R:g} m across. Are you sure? (y/n): ").strip().lower() == "y":
                break
            R = ask("radius of ball (m)", 0.1, low=0)
        F_r = ask("coefficient of friction of the ground (between 0 and 1)", 0.05, low=0, high=1)
        R_c = ask("coefficient of restitution, e.g. a tennis ball is about 0.75 (between 0 and 1)",
                  0.8, low=0, high=1)
        C_rr = ask("coefficient of rolling resistance, 0 means it never stops (between 0 and 1)",
                   0.05, low=-1e-12, high=1)

    result = simulate(s, R, v, angle_deg, F_r, R_c, C_rr)

    # print the results
    bounces = result["bounces"]
    plural = '' if bounces == 1 else 's'
    print("\nResults:")
    print(f"First bounce after {result['t_first']:.4f} s, {result['x_first']:.4f} m along")
    if result["condition1"]:
        print(f"Ball starts rolling after {bounces} bounce{plural}")
        print(f"Distance travelled before rolling: {result['distance']:.4f} m")
    else:
        print(f"The bounces die away after {bounces} bounce{plural}")
        print(f"Distance travelled while bouncing: {result['distance']:.4f} m")
    print(f"Final horizontal velocity: {result['v_x']:.4f} m/s")
    print(f"Final angular velocity: {result['omega']:.4f} rad/s")
    print(f"Final vertical velocity: {result['v_y']:.4f} m/s")
    if result["condition1"]:
        print("Rolling condition met: v_x = R·w (it has stopped sliding, "
              "so any bounces left keep this speed and spin)")
    if result["condition2"]:
        vx_roll = result["v_x"] - F_r * g * result["slide_time"]
        print("The bounces died away (vertical velocity less than 0.01 m/s) before it stopped sliding")
        print(f"It then slides another {result['slide_distance']:.4f} m along the ground "
              f"and rolls at {vx_roll:.4f} m/s")

    # check the bounce count against the formula (no loop needed)
    n_formula, rolls = predicted_bounces(s, R, v, angle_deg, F_r, R_c)
    agree = "agrees" if (n_formula, rolls) == (result["bounces"], result["condition1"]) else "DISAGREES"
    print(f"Formula predicts {n_formula} bounce{'' if n_formula == 1 else 's'} ({agree} with the simulation)")

    if math.isfinite(result["rest_distance"]):
        print(f"Rolling resistance stops it {result['rest_distance']:.4f} m from the start, "
              f"after {result['rest_time']:.4f} s")
    else:
        print("With no rolling resistance it keeps rolling forever")

    print("\nOpening the animation...")
    animate(s, R, v, angle_deg, F_r, R_c, C_rr, result)


if __name__ == "__main__":
    main()
