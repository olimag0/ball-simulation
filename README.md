# Ball Bounce Model

![Animation of the ball bouncing until it rolls](bouncing_balls.gif)

A Python (SymPy) model of a ball thrown from a height that bounces along rough ground until it starts to roll.

Given the starting height, launch speed and angle, the ball's radius, the coefficient of friction of the ground and the coefficient of restitution, the notebook works out:

- the time and distance to the first bounce
- how the vertical speed decays at each bounce
- how friction slows the ball and spins it up at each bounce
- the bounce on which the ball stops sliding and starts to roll, along with its speed, spin and the distance travelled by then

Each step is shown symbolically with SymPy before the numbers are substituted, so you can follow the working.

## The model

- **Flight:** projectile motion under gravity, $g = 9.81\ \text{m/s}^2$, with no air resistance.
- **Bounce:** $v_{y,\text{after}} = e\, v_{y,\text{before}}$, so the normal impulse per unit mass is $(1+e)\,v_{y,\text{before}}$.
- **Friction:** while the ball slides, Coulomb friction gives $\Delta v_x = -\mu(1+e)\,v_{y,\text{before}}$.
- **Spin:** the ball is a solid sphere with $I = \tfrac{2}{5}mR^2$, so $\Delta\omega = \tfrac{5}{2}\,\mu(1+e)\,v_{y,\text{before}}/R$.
- **Rolling:** friction stops acting once $v_x = R\omega$. If a bounce has more friction than it needs to get there, angular momentum about the contact point is conserved, which gives $v_x = (5v_x + 2R\omega)/7$.
- If the bounces die away (below $0.01\ \text{m/s}$) before the ball stops sliding, it slides along the ground under friction $\mu g$ until $v_x = R\omega$.
- Assumptions: no air resistance, the ball starts with no spin, and each impact is instantaneous.

## Running it

```bash
pip install -r requirements.txt
```

**Plain Python, with the animation:**

```bash
python bouncing_balls.py
```

Enter your own values, or press Enter to use the defaults. It prints the results and opens the animation.

**Notebook, with the maths step by step:**

```bash
jupyter notebook bouncing_balls.ipynb
```

Both use the same example values: a height of 5 m, a radius of 0.1 m, 10 m/s at 60°, $\mu = 0.05$ and $e = 0.8$. With these values the ball stops sliding after 2 bounces, having travelled about 19.3 m.

## Background

Originally written for a group project at Cardiff University (2025).
