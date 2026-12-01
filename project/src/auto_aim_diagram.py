"""Draw the auto-aim vector diagram for page 13: the aim vector runs from the goal to where the robot will be 0.4 s
from now, and the robot turns so its rear-facing shooter points back along that line.

    python project/src/auto_aim_diagram.py      # writes project/assets/diagrams/auto_aim_vector.png

Redrawn 2026-11-29 (user: plainer, less "AI"): a top view of the field, the goal in the centre of the top wall, the
robot driving straight across at the same distance from the goal, and how its aim heading changes.
A sketch of the idea, not to scale: positions are made up to show the geometry, not measured.
"""
import math
from pathlib import Path

import matplotlib
matplotlib.use("Agg")
import matplotlib.pyplot as plt  # noqa: E402
from matplotlib import font_manager  # noqa: E402
from matplotlib.patches import Arc, Circle, FancyArrowPatch, Rectangle  # noqa: E402

ROOT = Path(__file__).resolve().parents[2]
FONTS = ROOT / "project" / "design" / "fonts"
for f in (FONTS / "Montserrat" / "Montserrat-Regular.ttf", FONTS / "Montserrat" / "Montserrat-Bold.ttf",
          FONTS / "Caveat" / "CaveatStatic-Bold.ttf"):
    font_manager.fontManager.addfont(str(f))
INK, YELLOW, GREY, TILE = "#171616", "#F5E660", "#8C8C8C", "#E6E6E6"
HAND = dict(family="Caveat Static", weight="bold", size=22, color=INK)
OUT = ROOT / "project" / "assets" / "diagrams" / "auto_aim_vector.png"


def robot(ax, x, y, heading, ghost=False):
    """Top view of the robot: a rounded square, the shooter as a yellow bar on the back edge."""
    t = matplotlib.transforms.Affine2D().rotate_deg_around(x, y, heading) + ax.transData
    ax.add_patch(Rectangle((x - 0.7, y - 0.7), 1.4, 1.4, transform=t, facecolor="white", edgecolor=INK,
                           lw=1.8, ls=(0, (4, 3)) if ghost else "-", zorder=4))
    ax.add_patch(Rectangle((x - 0.7, y - 0.45), 0.24, 0.9, transform=t, facecolor=YELLOW, edgecolor=INK, lw=1.2,
                           alpha=0.55 if ghost else 1, zorder=5))
    # small arrow showing the front
    ax.add_patch(FancyArrowPatch((x - 0.1, y), (x + 0.45, y), transform=t, arrowstyle="-|>", mutation_scale=10,
                                 lw=1.2, color=GREY if ghost else INK, zorder=5))


def main():
    """Goal in the centre of the top wall. The robot drives straight across at the same distance from the goal
    (user, 2026-11-29): the distance stays the same, only the heading it must aim along changes."""
    fig, ax = plt.subplots(figsize=(6.0, 5.4), dpi=300)
    W, H = 12, 10.4
    ax.set_xlim(-0.3, W + 0.3)
    ax.set_ylim(-0.3, H + 0.3)
    ax.set_aspect("equal")
    ax.axis("off")
    ax.add_patch(Rectangle((0, 0), W, H, facecolor="none", edgecolor=GREY, lw=2.0, zorder=1))   # field walls

    goal = (W / 2, H - 0.3)
    ax.add_patch(Rectangle((goal[0] - 0.9, H - 0.6), 1.8, 0.6, facecolor=YELLOW, edgecolor=INK, lw=1.6, zorder=3))
    ax.text(goal[0] + 1.15, H - 0.3, "goal", ha="left", va="center", **HAND)

    y = 2.4
    now, ahead = (W / 2 - 2.4, y), (W / 2 + 2.4, y)                  # same distance from the goal
    ang_now = math.degrees(math.atan2(goal[1] - now[1], goal[0] - now[0]))
    ang = math.degrees(math.atan2(goal[1] - ahead[1], goal[0] - ahead[0]))
    robot(ax, *now, ang_now + 180)
    robot(ax, *ahead, ang + 180, ghost=True)
    ax.text(now[0], y - 1.15, "robot now", ha="center", va="top", **HAND)
    ax.text(ahead[0], y - 1.15, "robot in 0.4 s", ha="center", va="top", **HAND)

    # velocity x 0.4 s, straight across
    ax.add_patch(FancyArrowPatch(now, ahead, arrowstyle="-|>", mutation_scale=13, lw=1.5, color=GREY,
                                 shrinkA=34, shrinkB=34, zorder=2))
    ax.text(W / 2, y + 0.22, "v × 0.4 s", ha="center", va="bottom", family="Montserrat", fontsize=10.5,
            color=GREY)

    # where it aims now (thin) and the aim vector to the robot 0.4 s ahead (bold)
    ax.plot([goal[0], now[0]], [goal[1], now[1]], color=GREY, lw=1.0, ls=(0, (2, 3)), zorder=1)
    ax.add_patch(FancyArrowPatch(goal, ahead, arrowstyle="-|>", mutation_scale=16, lw=2.2, color=INK,
                                 shrinkA=14, shrinkB=36, zorder=2))
    dx, dy = ahead[0] - goal[0], ahead[1] - goal[1]
    L = math.hypot(dx, dy)
    nx, ny = dy / L, -dx / L                                        # right-hand side of the arrow
    if nx < 0:
        nx, ny = -nx, -ny
    mx, my = goal[0] + dx * 0.5 + nx * 0.5, goal[1] + dy * 0.5 + ny * 0.5
    ax.text(mx, my, "aim vector", rotation=math.degrees(math.atan2(-dy, -dx)), rotation_mode="anchor",
            ha="center", va="center", **HAND)

    # how much the heading changes
    a0, a1 = math.degrees(math.atan2(now[1] - goal[1], now[0] - goal[0])), \
        math.degrees(math.atan2(dy, dx))
    ax.add_patch(Arc(goal, 3.2, 3.2, theta1=a0, theta2=a1, color=INK, lw=1.3, zorder=2))
    am = math.radians((a0 + a1) / 2)
    ax.text(goal[0] + 2.15 * math.cos(am), goal[1] + 2.15 * math.sin(am), r"$\Delta\theta_{aim}$", fontsize=13,
            color=INK, ha="center", va="center")

    OUT.parent.mkdir(parents=True, exist_ok=True)
    fig.savefig(OUT, transparent=True, bbox_inches="tight", pad_inches=0.05)
    print(OUT)


if __name__ == "__main__":
    main()
