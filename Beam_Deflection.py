
import numpy as np
import matplotlib.pyplot as plt
from matplotlib.widgets import Slider, Button

# original beam properties
l = 4
b = 0.2
h = 0.3
e = 30

# regression results
beta0 = -0.20839
beta1 = 0.11107
r2 = 0.85041

# beam calculations
def inertia(b, h):
    return b * h**3 / 12

def deflection(p, l, b, h, e):
    i = inertia(b, h)
    return (p * 1000 * l**3) / (48 * e * 1e9 * i) * 1000

# create graphs
fig, (ax1, ax2) = plt.subplots(1, 2, figsize=(14, 8))

fig.suptitle("Armageda - Beam Deflection Analysis",
             fontsize=20, fontweight="bold")

plt.subplots_adjust(bottom=0.40, top=0.87, wspace=0.35)

# sliders
force = Slider(plt.axes([0.22, 0.30, 0.60, 0.025]),
               "Force (kN)", 0, 30, valinit=15)

length = Slider(plt.axes([0.22, 0.25, 0.60, 0.025]),
                "Length (m)", 2, 6, valinit=l)

width = Slider(plt.axes([0.22, 0.20, 0.60, 0.025]),
               "Width (m)", 0.1, 0.5, valinit=b)

height = Slider(plt.axes([0.22, 0.15, 0.60, 0.025]),
                "Height (m)", 0.1, 0.6, valinit=h)

elasticity = Slider(plt.axes([0.22, 0.10, 0.60, 0.025]),
                    "Elasticity (GPa)", 20, 40, valinit=e)

def update(val):

    p = force.val
    l = length.val
    b = width.val
    h = height.val
    e = elasticity.val

    i = inertia(b, h)

    theoretical = deflection(p, l, b, h, e)
    predicted = beta0 + beta1 * p

    limit = l * 1000 / 360

    # beam shape
    x = np.linspace(0, l, 401)
    a = np.minimum(x, l - x)

    y = -(p * 1000 * a * (3*l**2 - 4*a**2))
    y = y / (48 * e * 1e9 * i) * 1000

    # beam diagram
    ax1.clear()

    ax1.plot(x, y, color="royalblue", linewidth=5)

    ax1.axhline(0, color="gray", linestyle="--")

    ax1.plot([0, l], [0, 0], "^",
             color="black", markersize=12)

    scale = max(5, theoretical * 1.4)

    ax1.set_xlim(-0.3, l + 0.3)
    ax1.set_ylim(-scale, scale * 0.5)

    if p > 0:
        ax1.annotate(
            f"{p:.1f} kN",
            xy=(l/2, -theoretical),
            xytext=(l/2, scale * 0.3),
            ha="center",
            color="red",
            arrowprops=dict(color="red", arrowstyle="->")
        )

    ax1.set_title("Beam Deflection")
    ax1.set_xlabel("Beam length (m)")
    ax1.set_ylabel("Vertical displacement (mm)")
    ax1.grid(alpha=0.25)

    status = "WITHIN LIMIT" if theoretical <= limit else "EXCEEDS LIMIT"

    ax1.text(
        0.03, 0.04,
        f"Theoretical deflection: {theoretical:.3f} mm\n"
        f"Deflection limit: {limit:.3f} mm\n"
        f"Status: {status}",
        transform=ax1.transAxes,
        fontsize=10,
        color="green" if theoretical <= limit else "red",
        bbox=dict(facecolor="white", alpha=0.9)
    )

    # regression graph
    ax2.clear()

    loads = np.linspace(0, 30, 100)

    theory_line = deflection(loads, l, b, h, e)
    regression_line = beta0 + beta1 * loads

    ax2.plot(
        loads, theory_line,
        color="royalblue",
        linestyle="--",
        label="Theoretical model"
    )

    ax2.plot(
        loads, regression_line,
        color="orange",
        label="Original regression model"
    )

    ax2.scatter(p, theoretical, color="royalblue", s=80)
    ax2.scatter(p, predicted, color="orange", s=80)

    ax2.set_title("Applied Force vs. Deflection")
    ax2.set_xlabel("Applied force (kN)")
    ax2.set_ylabel("Deflection (mm)")
    ax2.legend(loc="upper left")
    ax2.grid(alpha=0.25)

    ax2.text(
        0.97, 0.04,
        f"Original regression:\n"
        f"y = {beta0} + {beta1}x\n"
        f"R² = {r2}\n"
        f"Predicted: {predicted:.3f} mm",
        transform=ax2.transAxes,
        ha="right",
        fontsize=10,
        bbox=dict(facecolor="white", alpha=0.9)
    )

    fig.canvas.draw_idle()

# connect sliders
for slider in [force, length, width, height, elasticity]:
    slider.on_changed(update)

# reset button
reset = Button(
    plt.axes([0.44, 0.025, 0.12, 0.04]),
    "Reset"
)

def reset_values(event):
    for slider in [force, length, width, height, elasticity]:
        slider.reset()

reset.on_clicked(reset_values)

update(None)
plt.show()
