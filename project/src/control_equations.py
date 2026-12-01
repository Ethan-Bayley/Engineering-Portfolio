"""Render the control equations for pages 11 and 13 (2026-11-29) as transparent PNGs, typeset like LaTeX.

    python project/src/control_equations.py      # writes project/assets/diagrams/equations/<name>.png

Every equation is taken from the robot code (Pinkbacks branch Isaac): SwerveDrivetrain.command,
SwerveSteeringController, Shooter.update and ShooterInterpolationMap. Page 13's look-ahead and lookup table follow
the team's page (user, 2026-11-28). Pictures, so PowerPoint never swaps a Greek letter for a fallback font.
Drawn at 600 dpi; the build places each one at its natural size (pixels x 72 / 600 pt).
"""
from pathlib import Path

import matplotlib
matplotlib.use("Agg")
import matplotlib.pyplot as plt  # noqa: E402

matplotlib.rcParams["mathtext.fontset"] = "cm"
ROOT = Path(__file__).resolve().parents[2]
OUT = ROOT / "project" / "assets" / "diagrams" / "equations"
INK = "#171616"
DPI = 600
SIZE = 12

EQUATIONS = {
    # page 11: swerve
    "sw_frame": r"$\hat\theta=\theta+\omega\,t_{\mathrm{lag}}\qquad"
                r"v_x=v_{x}^{F}\cos\hat\theta+v_{y}^{F}\sin\hat\theta,\quad v_y=-v_{x}^{F}\sin\hat\theta+v_{y}^{F}\cos\hat\theta$",
    "sw_pod": r"$v_{i,x}=v_x-\omega\,r_{i,y}\qquad v_{i,y}=v_y+\omega\,r_{i,x}$",
    "sw_pod2": r"$s_i=\sqrt{v_{i,x}^{2}+v_{i,y}^{2}}\qquad \phi_i=\mathrm{atan2}(v_{i,y},\,v_{i,x})$",
    "sw_flip": r"$|\phi_i-\phi_{\mathrm{meas}}|>90^{\circ}\ \Rightarrow\ \phi_i\leftarrow\phi_i+180^{\circ},\ \ s_i\leftarrow-s_i$",
    "sw_gate": r"$s_{\mathrm{applied}}=s_i\cos e_i\quad(|e_i|\leq45^{\circ},\ \mathrm{else}\ 0)$",
    "sw_ff": r"$V=k_S\,\mathrm{sgn}(s)+k_V\,s+k_A\,a\qquad P=V\,/\,V_{\mathrm{batt}}$",
    "sw_steer": r"$u=k_P\,e+k_D\,\dot e+k_S\,\mathrm{sgn}(e)+k_V\,\dot\phi_{\mathrm{target}}$",
    # page 11: flywheel
    "fw_ref": r"$r_{k+1}=\min\left(r^{*},\ r_k+a_{\max}\,\Delta t\right)$",
    "fw_u": r"$u=\dfrac{12}{V_{\mathrm{batt}}}\left(k_S+k_V\,r+k_A\,\dot r\right)+k_P\,e+k_I\!\int e\,dt$",
    "fw_boost": r"$u_{\mathrm{boost}}=\left(\dfrac{k_A}{T}-k_P-k_V\right)\left(e_{\mathrm{pred}}-10\ \mathrm{rpm}\right)$",
    # page 13: aim (team's version)
    "aim_p": r"$\vec p_{\,+0.4}=\vec p+\vec v\,(0.4\ \mathrm{s})$",
    "aim_a": r"$\vec a=\vec p_{\,+0.4}-\vec g\qquad \theta_{\mathrm{aim}}=\mathrm{atan2}(a_y,\,a_x)$",
    "aim_w": r"$\omega_{\mathrm{cmd}}=\omega_{ff}+k_P(\theta_{\mathrm{aim}}-\theta)+k_D(\omega_{ff}-\omega)$",
    "aim_ff": r"$\omega_{ff}=d\theta_{\mathrm{aim}}/dt$",
    "aim_table": r"$t=\dfrac{d-d_i}{d_{i+1}-d_i}\qquad "
                 r"\mathrm{rpm}=\mathrm{rpm}_i+t\,(\mathrm{rpm}_{i+1}-\mathrm{rpm}_i),\ \ d=|\vec a|$",
}


def render(name, tex, size=SIZE):
    fig = plt.figure(figsize=(0.01, 0.01))
    fig.text(0, 0, tex, fontsize=size, color=INK)
    out = OUT / f"{name}.png"
    fig.savefig(out, dpi=DPI, transparent=True, bbox_inches="tight", pad_inches=0.02)
    plt.close(fig)
    return out


if __name__ == "__main__":
    OUT.mkdir(parents=True, exist_ok=True)
    for k, v in EQUATIONS.items():
        print(render(k, v))
