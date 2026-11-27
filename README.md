# Drone propeller optimisation (hover)

Blade-element optimisation of a small quadcopter propeller (chord and pitch distributions) for hovering flight, with airfoil polars computed by NeuralFoil. Built for the MECAERO course project at Mines Paris – PSL, where teams of 16 designed and built an optimised drone. I was in the aerodynamics team and in charge of the optimisation code.

> **Status:** archived. The model does not match the experiments well (see [Results and limitations](#results-and-limitations)).

## Problem

For a given airfoil, number of blades and number of radial sections, find the pitch angle and chord of each section, and the rotation speed, that **minimise the mechanical power** needed to produce a thrust of `m·g/4` per rotor (hover, 4 rotors).

| Parameter | Value |
|---|---|
| Tip radius / root radius | 0.06 m / 0.006 m |
| Drone mass | 1.2 kg (4 rotors) |
| Rotation speed | 500 – 1200 rad/s |
| Chord | 2 mm – 1.8 cm |
| Sections | 20 or 27 |
| Blades | 3 or 4 |
| Airfoils | Clark Y, AG11, SD7043 |

## Model

- **Blade element momentum theory** with Prandtl tip-loss factor and tangential induced velocity (swirl): axial momentum and angular momentum balance on each annulus.
- **Decision variables** (4N + 1): pitch, chord, axial induced velocity and tangential induced velocity for each of the N sections, plus the rotation speed (scaled by 1/1000).
- **Objective:** total power, plus a smoothing penalty on the second differences of pitch and chord.
- **Constraints:** thrust equals `m·g/4`; angle of attack below the stall angle (which depends on the Reynolds number); momentum balances; Reynolds number between 400 and 10⁵ on every section.
- **Airfoil polars:** Cl and Cd computed with [NeuralFoil](https://github.com/peterdsharpe/NeuralFoil) (`xxxlarge`) on an (angle of attack, Reynolds) grid, smoothed with a Gaussian filter along the angle of attack, and interpolated with B-splines as CasADi functions so that the optimiser gets exact derivatives.
- **Solver:** [CasADi](https://web.casadi.org/) + IPOPT.

## Files

| File | Content |
|---|---|
| `airfoils.py` | `Airfoil` class: NeuralFoil polars, CasADi interpolants for Cl, Cd and the stall angle, plotting helpers |
| `propeller_optimisation.py` | Propeller classes, BEM equations, optimisation problem, theory-vs-experiment sweep, definitions of the propellers I designed |
| `experiments/` | Test-bench CSV files, one per propeller, named after the propeller (columns: `Motor Optical Speed (RPM)`, `Thrust (N)`, `Torque (N·m)`) |

## Usage

```bash
pip install numpy scipy pandas matplotlib casadi neuralfoil aerosandbox
python propeller_optimisation.py
```

By default this sweeps the rotation speed for the `sd7043_v1_4blades` propeller and plots thrust, power and thrust/power coefficients. Pass `experiment=True` to `theory_vs_experiment` to overlay the measurements from `experiments/`.

To run an optimisation:

```python
from propeller_optimisation import *

skeleton = PropellerSkeleton(R, r0, 4, 27, "sd7043", aoa_max_sd7043)
optimize_propeller(skeleton)
```

`PropellerSkeleton` holds the geometry split into sections; `Propeller` adds a pitch and chord distribution to a skeleton. Airfoil names are those known to `aerosandbox`.

## Results and limitations

- **Time constraint.** This was a course project with a fixed deadline and a limited number of test-bench sessions, so several things were left unfinished: the discrepancy with the experiments was not fully investigated, the numerical robustness of the sweeps was not improved, and the code was not structured beyond what the project needed.
- The optimisation converges for the configurations I tested, but the result depends on the initial guess and on the smoothing weights.
- **Theory and experiment do not agree.** On my first comparison (AG11, 3 blades), the measured thrust was about half of the predicted one (about 1.6 N against 3.6 N at 16 000 rpm), while the power was close at high speed. Later versions (Clark Y, SD7043, stall angle depending on Reynolds number) got closer without matching. The test bench barely reaches 15 000 rpm.
- Hypotheses I did not have time to settle: Cl overestimated and Cd underestimated by NeuralFoil at these low Reynolds numbers (~2·10⁴), earlier stall than predicted, laminar separation and reattachment effects, and deformation of the thin printed blades.
- The theoretical rotation-speed sweep stops when IPOPT fails to converge, which happens at high speeds for some propellers, and some plots are not robust.
- Propellers are defined directly in the `__main__` block; a proper database would be cleaner.