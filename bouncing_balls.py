"""
Bouncing Ball Simulation

Models a ball thrown from a height that bounces along rough ground until it
starts to roll, then animates it.

Same model as bouncing_balls.ipynb:
  - each bounce:  v_y after = e * v_y before
  - friction while sliding:  delta v_x = -mu (1 + e) v_y before
  - spin (solid sphere, I = 2/5 m R^2):  delta omega = 5/2 mu (1 + e) v_y before / R
  - friction stops once v_x = R * omega (the ball rolls)

Run with:  python bouncing_balls.py
"""

import math

import matplotlib.pyplot as plt
from matplotlib.animation import FuncAnimation
from matplotlib.patches import Circle

g = 9.81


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
        if (low is not None and value <= low) or (high is not None and value >= high):
            print(f"Error: must be between {low} and {high}. Try again.")
            continue
        return value


def simulate(s, R, v, angle_deg, F_r, R_c):
    """
    Bounce by bounce, find when the ball starts to roll (same as the notebook).
    Returns a dictionary of results.
    """
    a_rad = math.radians(angle_deg)
    initial_v_x = v * math.cos(a_rad)
    initial_v_y = v * math.sin(a_rad)

    # first flight from height s: s + v_y t - g t^2 / 2 = 0
    t_first = (initial_v_y + math.sqrt(initial_v_y**2 + 2 * g * s)) / g
    v_y_impact = math.sqrt(initial_v_y**2 + 2 * g * s)

    current_vx = initial_v_x
    current_vy_before = v_y_impact
    current_omega = 0.0
    bounce_count = 0
    distance = initial_v_x * t_first

    while True:
        bounce_count += 1

        slip = current_vx - R * current_omega
        max_slip_change = 3.5 * F_r * (1 + R_c) * current_vy_before

        if max_slip_change >= slip:
            current_vx = (5 * current_vx + 2 * R * current_omega) / 7
            current_omega = current_vx / R
        else:
            delta_vx = F_r * (1 + R_c) * current_vy_before
            current_vx = current_vx - delta_vx
            current_omega += 2.5 * delta_vx / R

        current_vy = R_c * current_vy_before

        condition1 = abs(current_vx - R * current_omega) < 1e-9
        condition2 = current_vy < 0.01

        if condition1 or condition2:
            break
        distance += current_vx * (2 * current_vy / g)
        current_vy_before = current_vy

    # if the bounces died away first, it slides along the ground until v_x = R * omega
    slide_time = slide_distance = 0.0
    if not condition1:
        slip = current_vx - R * current_omega
        slide_time = slip / (3.5 * F_r * g)
        slide_distance = current_vx * slide_time - 0.5 * F_r * g * slide_time**2

    return {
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


def trajectory(s, R, v, angle_deg, F_r, R_c, dt=1 / 50, roll_time=1.5):
    """
    The full motion for the animation: every bounce until they die away,
    then any sliding left (constant friction) and a short roll.
    Returns lists of time, x, y (centre of the ball) and the spin angle.
    """
    a_rad = math.radians(angle_deg)
    vx = v * math.cos(a_rad)
    vy = v * math.sin(a_rad)
    omega = 0.0

    t, x, y, phi = 0.0, 0.0, s, 0.0
    T, X, Y, PHI = [], [], [], []

    def record():
        T.append(t)
        X.append(x)
        Y.append(y + R)
        PHI.append(phi)

    # bouncing
    while True:
        # time until this flight lands
        t_land = (vy + math.sqrt(vy**2 + 2 * g * y)) / g
        x0, y0, vy0, phi0, t0 = x, y, vy, phi, t
        steps = max(1, int(t_land / dt))
        for k in range(steps):
            tau = k * dt
            t = t0 + tau
            x = x0 + vx * tau
            y = y0 + vy0 * tau - 0.5 * g * tau**2
            phi = phi0 - omega * tau
            record()
        t = t0 + t_land
        x = x0 + vx * t_land
        y = 0.0
        phi = phi0 - omega * t_land
        vy_before = vy0 - g * t_land  # negative, moving down
        vy_before = abs(vy_before)

        # the bounce
        slip = vx - R * omega
        if 3.5 * F_r * (1 + R_c) * vy_before >= slip:
            vx = (5 * vx + 2 * R * omega) / 7
            omega = vx / R
        else:
            delta_vx = F_r * (1 + R_c) * vy_before
            vx -= delta_vx
            omega += 2.5 * delta_vx / R
        vy = R_c * vy_before

        if vy < 0.01:
            break

    # sliding along the ground (if not rolling yet), then rolling
    t_slide = max(0.0, (vx - R * omega) / (3.5 * F_r * g))
    t_end = t + t_slide + roll_time
    x0, phi0, t0, vx0, w0 = x, phi, t, vx, omega
    while t < t_end:
        t += dt
        tau = t - t0
        if tau <= t_slide:
            x = x0 + vx0 * tau - 0.5 * F_r * g * tau**2
            phi = phi0 - (w0 * tau + 0.5 * (2.5 * F_r * g / R) * tau**2)
        else:
            vx_roll = vx0 - F_r * g * t_slide
            x_slide = x0 + vx0 * t_slide - 0.5 * F_r * g * t_slide**2
            phi_slide = phi0 - (w0 * t_slide + 0.5 * (2.5 * F_r * g / R) * t_slide**2)
            x = x_slide + vx_roll * (tau - t_slide)
            phi = phi_slide - (vx_roll / R) * (tau - t_slide)
        y = 0.0
        record()

    return T, X, Y, PHI


def animate(s, R, v, angle_deg, F_r, R_c, result, save_as=None, step=1):
    T, X, Y, PHI = trajectory(s, R, v, angle_deg, F_r, R_c)

    fig, (top, zoom) = plt.subplots(
        2, 1, figsize=(9, 6), gridspec_kw={"height_ratios": [1, 1.3]}
    )
    fig.suptitle(
        f"h = {s:g} m, v = {v:g} m/s at {angle_deg:g}°, R = {R:g} m, "
        f"μ = {F_r:g}, e = {R_c:g}",
        fontsize=10,
    )

    # whole path
    top.plot(X, Y, color="lightgrey", lw=1)
    top.axhline(0, color="black", lw=1)
    top.axvline(result["distance"], color="tab:red", ls="--", lw=1)
    label = "stops sliding, v_x = Rω" if result["condition1"] else "bounces die away"
    top.text(result["distance"], max(Y) * 0.92,
             f"  {label}\n  ({result['bounces']} bounces, {result['distance']:.1f} m)",
             color="tab:red", fontsize=8, va="top")
    trail, = top.plot([], [], color="tab:blue", lw=1.5)
    dot, = top.plot([], [], "o", color="tab:blue", ms=6)
    top.set_xlim(0, max(X) * 1.02)
    top.set_ylim(0, max(Y) * 1.1)
    top.set_xlabel("x (m)")
    top.set_ylabel("height (m)")

    # close-up that follows the ball
    width = max(12 * R, 1.0)
    height = width * 0.45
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
        x, y, phi = X[i], Y[i], PHI[i]
        trail.set_data(X[: i + 1], Y[: i + 1])
        dot.set_data([x], [y])
        ball.center = (x, y)
        spoke.set_data([x, x + R * math.cos(phi)], [y, y + R * math.sin(phi)])
        zoom.set_xlim(x - width / 2, x + width / 2)
        bottom = max(-0.1 * height, y - height / 2)
        zoom.set_ylim(bottom, bottom + height)
        info.set_text(f"t = {T[i]:5.2f} s   x = {x:6.2f} m   height = {y - R:5.2f} m")
        return trail, dot, ball, spoke, info

    anim = FuncAnimation(fig, frame, frames=range(0, len(T), step), interval=20 * step, blit=False)
    fig.tight_layout()
    if save_as:
        anim.save(save_as, writer="pillow", fps=50 // step)
    else:
        plt.show()
    return anim


def main():
    print("Bouncing Balls (press Enter to use the value in brackets)\n")
    s = ask("starting height (m)", 5.0, low=-1e-12)
    R = ask("radius of ball (m)", 0.1, low=0)
    v = ask("starting velocity (m/s)", 10.0, low=0)
    angle_deg = ask("angle thrown at, up from the horizontal (deg)", 60.0, low=0, high=90)
    F_r = ask("coefficient of friction of the ground (between 0 and 1)", 0.05, low=0, high=1)
    R_c = ask("coefficient of restitution, e.g. a tennis ball is about 0.8 (between 0 and 1)",
              0.8, low=0, high=1)

    result = simulate(s, R, v, angle_deg, F_r, R_c)

    bounces = result["bounces"]
    print("\nResults:")
    print(f"First bounce after {result['t_first']:.4f} s, {result['x_first']:.4f} m along")
    plural = '' if bounces == 1 else 's'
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

    print("\nOpening the animation...")
    animate(s, R, v, angle_deg, F_r, R_c, result)


if __name__ == "__main__":
    main()
