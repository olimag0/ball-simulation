# Ball Bounce Model

![Animation of the ball bouncing until it rolls](ball_simulation.gif)

A Python model of a ball thrown from a height that bounces along rough ground until it starts to roll.

Given the starting height, launch speed and angle, the ball's radius, the coefficient of friction of the ground, the coefficient of restitution and the rolling resistance, it works out:

- the time and distance to the first bounce
- how the vertical speed decays at each bounce
- how friction slows the ball and spins it up at each bounce
- the bounce on which the ball stops skidding and starts to roll, along with its speed, spin and the distance travelled by then
- where rolling resistance finally brings it to rest
- the number of bounces directly from a formula, as a check on the simulation

The notebook shows each step symbolically with SymPy before the numbers are substituted, so you can follow the working.

## The model

- **Flight:** projectile motion under gravity, $g = 9.81\ \text{m/s}^2$, with no air resistance.
- **Bounce:** $v_{y,\text{after}} = e\, v_{y,\text{before}}$, so the normal impulse per unit mass is $(1+e)\,v_{y,\text{before}}$.
- **Friction:** while the ball skids, Coulomb friction gives $\Delta v_x = -\mu(1+e)\,v_{y,\text{before}}$.
- **Spin:** the ball is a solid sphere with $I = \tfrac{2}{5}mR^2$, so $\Delta\omega = \tfrac{5}{2}\,\mu(1+e)\,v_{y,\text{before}}/R$.
- **Rolling:** friction stops acting once $v_x = R\omega$, meaning the bottom of the ball no longer skids over the ground. If a bounce has more friction than it needs to get there, angular momentum about the contact point is conserved, which gives $v_x = (5v_x + 2R\omega)/7$.
- If the bounces die away (below $0.01\ \text{m/s}$) before the ball stops skidding, it slides along the ground under friction $\mu g$ until $v_x = R\omega$.
- **Coming to rest:** once the bounces have died away and it is rolling, rolling resistance slows it at a constant $C_{rr}\,g$. It stops after $u^2 / (2C_{rr}g)$ metres and $u/(C_{rr}g)$ seconds. With $C_{rr} = 0$ it rolls forever.
- **Assumptions:** no air resistance (this matters most for a light table tennis ball, which in reality would stop much sooner), the ball starts with no spin, it is a solid sphere, each impact is instantaneous, and rolling resistance only acts once the ball is on the ground.

## How many bounces? A formula

The simulation goes bounce by bounce, but the bounce count also comes straight from a geometric series.

- The ball starts with no spin, so its slip (how fast its bottom skids over the ground) is $u_0 = v_{0x}$.
- Each bounce lands at $e$ times the speed of the one before, so while the ball skids, bounce $k$ removes $D\,e^{k-1}$ of slip, where $D = \tfrac{7}{2}\mu(1+e)\,v_1$ and $v_1$ is the first impact speed.
- After $n$ bounces the slip removed is $D\,(1-e^n)/(1-e)$. Setting this $\ge u_0$ and solving for $n$ (dividing by $\ln e < 0$ flips the inequality) gives

$$n = \left\lceil \frac{\ln q}{\ln e} \right\rceil, \qquad q = 1 - \frac{u_0\,(1-e)}{D}$$

- If $q \le 0$, the ball never stops skidding while it bounces, because the series can only ever add up to $D/(1-e)$. It is still skidding when the bounces die away.

`test_formula.py` checks this formula against the simulation for 20,000 random throws, and they agree every time. The test fails if any throw disagrees.

## Comparing balls

![Tennis ball, basketball and table tennis ball thrown the same way](compare_balls.png)

`compare_balls.py` throws the three ready-made balls in exactly the same way. The bouncier table tennis ball keeps bouncing for longer. With realistic friction, all three stop skidding on their first bounce. The rolling distances are much longer than real life because the model has no air resistance.

## Typical values in real life

The coefficient of restitution comes from the governing bodies' drop tests, using $e = \sqrt{\text{rebound height} / \text{drop height}}$:

| Ball | Radius $R$ | Restitution $e$ | Where $e$ comes from |
|---|---|---|---|
| Tennis ball | 3.3 – 3.4 cm | 0.73 – 0.76 | ITF: dropped 254 cm onto concrete, rebounds 135 – 147 cm |
| Basketball | 11.9 – 12.4 cm | 0.73 – 0.80 | FIBA: dropped 1800 mm, rebounds 1200 – 1400 mm to the top of the ball (about 960 – 1160 mm to the bottom) |
| Table tennis ball | 2.0 cm | 0.89 – 0.93 | ITTF: dropped 305 mm onto steel, rebounds 240 – 265 mm |

Friction depends a lot on the surface, so treat these as a rough guide only:

| Surface | Friction $\mu$ (rough) |
|---|---|
| Rubber or felt ball on a hard court or concrete | 0.5 – 0.8 |
| Grass | 0.3 – 0.5 |
| Polished wooden floor | 0.2 – 0.4 |
| Ice | about 0.05 |

Rolling resistance is small and also depends on the surface (again a rough guide):

| Surface | Rolling resistance $C_{rr}$ (rough) |
|---|---|
| Hard, smooth floor | 0.001 – 0.01 |
| Carpet or short grass | 0.02 – 0.1 |

The default $\mu = 0.05$ is low, like ice, so you can watch the spin build up over a few bounces. With realistic values the ball usually stops skidding on its first bounce. Real tennis balls, basketballs and table tennis balls are hollow, which gives $I \approx \tfrac{2}{3}mR^2$ instead of $\tfrac{2}{5}mR^2$. This model treats every ball as solid.

## Running it

```bash
pip install -r requirements.txt
```

**Plain Python, with the animation:**

```bash
python ball_simulation.py
```

Choose a ready-made ball (a tennis ball, basketball or table tennis ball) or enter your own values. Press Enter to use the defaults. It prints the results, checks the bounce count against the formula, and opens the animation.

**The other scripts:**

```bash
python compare_balls.py     # the three balls on one graph
python test_formula.py      # formula vs simulation, 20,000 random throws
```

**Notebook, with the maths step by step:**

```bash
jupyter notebook ball_simulation.ipynb
```

Both use the same example values: a height of 5 m, a radius of 0.1 m, 10 m/s at 60°, $\mu = 0.05$, $e = 0.8$ and $C_{rr} = 0.05$. With these values the ball stops skidding on its 2nd bounce, about 19.3 m along, and comes to rest about 62.9 m from the start after 20.2 s.

## Background

Originally written for a group project of four at Cardiff University (2025). I wrote all of the code myself.
