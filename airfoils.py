import numpy as np
import matplotlib.pyplot as plt
import casadi as ca
import neuralfoil as nf
import aerosandbox as asb
from scipy.ndimage import gaussian_filter1d

class Airfoil :

    def __init__(self, airfoil, aoa_max = np.full(22, 8.9)) :

        # Data for the interpolations
        self.name = airfoil
        aoa = np.linspace(-5, 24, 50)
        reynolds = np.linspace(300, 100000, 50)
        aoa_grid, Re_grid = np.meshgrid(aoa, reynolds)
        Re = np.array([2000, 5000, 8500, 12000, 15500, 19000, 22500, 26000, 29500, 33000, 36500, 40000, 43500, 47000, 50500, 54000, 57500, 61000, 64500, 68000, 71500, 80000])
        aero = nf.get_aero_from_airfoil(airfoil=asb.Airfoil(airfoil), alpha=aoa_grid.flatten(), Re=Re_grid.flatten(), model_size="xxxlarge")

        # Interpolation of the lift and drag coefficient curves

        CD = aero["CD"].reshape(aoa_grid.shape)
        CL = aero["CL"].reshape(aoa_grid.shape)
        sigma_val = 2
        CD = gaussian_filter1d(CD, sigma=sigma_val, axis=0)     # Avoids overly abrupt regime changes (smoother in reality) without erasing them altogether
        CL = gaussian_filter1d(CL, sigma=sigma_val, axis=0)
        CD_int = ca.interpolant("CD_int", "bspline", [aoa.tolist(), reynolds.tolist()], CD.T.ravel(order="F").tolist())
        CL_int = ca.interpolant("CL_int", "bspline", [aoa.tolist(), reynolds.tolist()], CL.T.ravel(order="F").tolist())

        self.Cl = lambda i, Re: CL_int(ca.horzcat(i, Re + 0*i).T).T
        self.Cd = lambda i, Re: CD_int(ca.horzcat(i, Re + 0*i).T).T

        # Interpolation of the stall angle of attack

        self.aoa_max = ca.interpolant("aoa_max", "bspline", [Re], aoa_max)    # Constant 8.9° by default (not ideal, but the list of stall angles is always supplied in practice)

def plot_Cl(airfoil, ax, n = 22, style = "-") :

    aoa = np.linspace(0,16,50)
    colors = plt.cm.turbo(np.linspace(0, 1, n))

    # Done in several steps so that, by default, we get the same Re as those needed to give an airfoil's stall angles (sloppy, but the Re spacing wasn't constant)

    ax.plot(aoa, airfoil.Cl(aoa, 2000), label = f"Re = 2000 {airfoil.name}", color = colors[0], linestyle = style)
    for i in range(0,n-2) :
        ax.plot(aoa, airfoil.Cl(aoa, 5000+i*int(70000/n)), label = f"Re = {5000+int(70000/n)*i} {airfoil.name}", color = colors[i+1], linestyle = style)
    ax.plot(aoa, airfoil.Cl(aoa, 80000), label = f"Re = 80000 {airfoil.name}", color = colors[-1], linestyle = style)

    ax.set_xlabel("Angle of attack (deg)")
    ax.set_ylabel("Cl")
    ax.set_title("Lift coefficient (Cl) vs. angle of attack for different Reynolds numbers")
    ax.legend()
    ax.grid()

def plot_Cd(airfoil, ax, n = 22) :

    aoa = np.linspace(0,16,50)
    colors = plt.cm.turbo(np.linspace(0, 1, n))

    ax.plot(aoa, airfoil.Cd(aoa, 2000), label = f"Re = 2000", color = colors[0])
    for i in range(0,n-2) :
        ax.plot(aoa, airfoil.Cd(aoa, 5000+i*int(70000/n)), label = f"Re = {5000+int(70000/n)*i}", color = colors[i+1])
    ax.plot(aoa, airfoil.Cd(aoa, 80000), label = f"Re = 80000", color = colors[-1])

    ax.set_xlabel("Angle of attack (deg)")
    ax.set_ylabel("Cd")
    ax.set_title("Drag coefficient (Cd) vs. angle of attack for different Reynolds numbers")
    ax.legend()
    ax.grid()

if __name__ == "__main__" :

    ag11 = Airfoil("ag11")
    clarky = Airfoil("clarky")
    sd7043 = Airfoil("sd7043")

    fig, ax = plt.subplots()

    plot_Cl(sd7043, ax, 8)
    plot_Cl(clarky, ax, 8, "--")
    plt.show()