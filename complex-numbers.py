# /// script
# requires-python = ">=3.12"
# dependencies = [
#     "marimo>=0.25.1",
#     "matplotlib",
#     "numpy",
# ]
# [tool.marimo.display]
# theme = "light"
# ///

import marimo

__generated_with = "0.25.2"
app = marimo.App(width="medium")


@app.cell(hide_code=True)
def header(mo):
    mo.md(r"""
    # Why Electrical Engineers Use Complex Numbers

    Provided as supplemental material for [Marshall Bruner](https://tinyurl.com/marshall-bruner-yt)'s [animated video on complex numbers](https://tinyurl.com/mb-complex-numbers-video).

    * [Website (MarshallBruner.com)](https://marshallbruner.com)
    * [GitHub](https://tinyurl.com/github-nb)
    * [YouTube](https://tinyurl.com/marshall-bruner-yt-nb)

    > Note that this is a marimo notebook (not Google Colab), so we have some extra features! The whole thing runs in your browser, so there's nothing to install and no server running the code. You can edit any cell and run it right here. Use the "App mode" button in the bottom right to hide the code and just see the notebook. When you switch back to edit mode, use the play button at the top to run everything.

    I'm actually going to have you editing more code in this one rather than all the sliders and stuff - I think it helps with understanding more.

    Resources that go deeper than the video or this notebook:

    - The Feynman Lectures, Vol. I, Chapter 23: Resonance (complex numbers for harmonic motion, driven oscillators, electrical impedance) - Feynman, Leighton, Sands (book) - https://www.feynmanlectures.caltech.edu/I_23.html
    - The Feynman Lectures, Vol. II, Chapter 22: AC Circuits (lumped elements as approximations of electromagnetic fields, complex impedance) - Feynman, Leighton, Sands (book) - https://www.feynmanlectures.caltech.edu/II_22.html
    - Vibrations and Waves, Chapter 1 (harmonic motion, complex exponentials, rotating vectors, LC oscillators) - MIT (course notes) - https://ocw.mit.edu/courses/8-03sc-physics-iii-vibrations-and-waves-fall-2016/8eb46d081c5ba4728cbbb369a03ba45e_MIT8_03SCF16_Text_Ch1.pdf
    - Simple AC Circuits (physical voltage-current relationships, phase, frequency dependence) - OpenStax (book) - https://openstax.org/books/university-physics-volume-2/pages/15-2-simple-ac-circuits
    - Euler's formula - 3blue1brown (video) - https://youtu.be/-j8PzkZ70Lg
    - Imaginary Numbers Are Real, Part 1 - Welch Labs (video) - https://www.youtube.com/watch?v=T647CGsuOVU
    - How do Complex Numbers relate to Real Signals? - Iain Explains (video) - https://www.youtube.com/watch?v=TLWE388JWGs
    """)
    return


@app.cell
def imports():
    import marimo as mo
    import matplotlib.pyplot as plt
    import numpy as np

    plt.style.use("ggplot")
    plt.rcParams.update({"figure.dpi": 110, "axes.labelsize": 12})

    AMBER = "#D98E04"
    BLUE = "#1E6FD9"
    GREEN = "#1B9E77"
    RED = "#D1495B"
    return AMBER, BLUE, GREEN, RED, mo, np, plt


@app.cell
def plane_helpers(np, plt):
    def complex_plane(reach=1.5, size=4.5):
        fig, ax = plt.subplots(figsize=(size, size))
        ax.set_xlim(-reach, reach)
        ax.set_ylim(-reach, reach)
        ax.set_aspect("equal")
        ax.axhline(0, color="black", linewidth=0.8)
        ax.axvline(0, color="black", linewidth=0.8)
        ax.set_xlabel("Real")
        ax.set_ylabel("Imaginary")
        return fig, ax

    def arrow(ax, z, color, label=None):
        ax.annotate(
            "",
            xy=(z.real, z.imag),
            xytext=(0, 0),
            arrowprops=dict(arrowstyle="-|>", color=color, lw=2.5),
        )
        if label is not None:
            direction = np.angle(z) if abs(z) > 0 else 0.0
            offset = 0.1 * max(abs(z), 1)
            ax.text(
                z.real + offset * np.cos(direction),
                z.imag + offset * np.sin(direction),
                label,
                color=color,
                fontsize=13,
                ha="center",
                va="center",
            )

    def circle(ax, radius=1.0):
        angle = np.linspace(0, 2 * np.pi, 200)
        ax.plot(
            radius * np.cos(angle),
            radius * np.sin(angle),
            color="gray",
            lw=1,
            ls="--",
        )

    return arrow, circle, complex_plane


@app.cell(hide_code=True)
def what_heading(mo):
    mo.md(r"""
    ## What a complex number is

    A complex number, $z$, is basically just another way to represent anything that oscillates. In the video I talked about sinusoidal signals going through a circuit, but it could be anything. It allows us to store the magnitude _and_ phase and reconstruct it later with a single point.

    \[
    \LARGE z = x + jy, \qquad j = \sqrt{-1}
    \]

    From $z$ you can get the magnitude and phase by the below operations:

    \[
    \LARGE
    \begin{aligned}
    \text{Magnitude: } \quad |z| &= \sqrt{x^2 + y^2} \\
    \text{Phase: } \quad \angle z &= \tan^{-1}\!\left(\frac{y}{x}\right)
    \end{aligned}
    \]

    Try changing `x` and `y` to see how it changes the magnitude and phase.
    """)
    return


@app.cell
def what_code(AMBER, arrow, complex_plane, mo, np):
    x = 3
    y = 4

    z = x + 1j * y

    _fig, _ax = complex_plane(reach=max(5, abs(x), abs(y)) + 1)
    arrow(_ax, z, AMBER, "z")
    _ax.plot([x, x], [0, y], color=AMBER, ls=":")
    _ax.plot([0, x], [y, y], color=AMBER, ls=":")

    mo.vstack(
        [
            mo.md(
                f"$\\LARGE z = {z.real:g} + j({z.imag:g})$"
                f"$\\LARGE \\qquad |z| = \\sqrt{{x^2 + y^2}} = {abs(z):.3f}$"
                f"$\\LARGE \\qquad \\angle z = \\tan^{{-1}}(y/x) = {np.degrees(np.angle(z)):.1f}^\\circ$"
            ),
            _fig,
        ]
    )
    return


@app.cell(hide_code=True)
def polar_heading(mo):
    mo.md(r"""
    ## Length and angle form

    Another way to represent $z$ better shows its phase component.

    \[
    \LARGE z = r\cos\theta + j\,r\sin\theta = r\,e^{j\theta}
    \]

    This is, of course, assuming the signal is a sinusoid, but that is what this whole video is based on. We can say that the signal has some amplitude, $r$, and phase, $\theta$, and write it in the expanded form or the complex exponential form which is probably more common.

    Using Euler's formula, you find that

    \[
    \LARGE e^{j\theta} = \cos{\theta} + j \sin{\theta}
    \]

    which is why you can represent it like this.

    Another famous observation is that

    \[
    \LARGE e^{j \pi} + 1 = 0
    \]

    Do you know why?
    """)
    return


@app.cell
def polar_code(BLUE, arrow, circle, complex_plane, mo, np):
    r = 2
    theta_deg = 30

    theta = np.radians(theta_deg)
    z_polar = r * np.exp(1j * theta)

    _fig, _ax = complex_plane(reach=r + 0.5)
    circle(_ax, radius=r)
    arrow(_ax, z_polar, BLUE, "z")
    _arc = np.linspace(0, theta, 50)
    _ax.plot(0.4 * r * np.cos(_arc), 0.4 * r * np.sin(_arc), color=BLUE)
    _ax.text(
        0.5 * r * np.cos(theta / 2),
        0.5 * r * np.sin(theta / 2),
        "θ",
        color=BLUE,
        fontsize=13,
    )

    mo.vstack(
        [
            mo.md(
                f"$\\LARGE z = {r}\\,e^{{j{theta_deg}^\\circ}}"
                f" = {z_polar.real:.3f} + j({z_polar.imag:.3f})$"
            ),
            _fig,
        ]
    )
    return


@app.cell(hide_code=True)
def j_heading(mo):
    mo.md(r"""
    ## Multiplying by $j$ is a quarter turn, or a $90^\circ$ phase shift

    This is the part that basically the whole video was about. The current of a capacitor leads voltage by $90^\circ$, so we care about representing this shift in the complex domain.

    There's the whole explanation in the video, but it's actually simpler to show using the math rather than the plots, especially since in this notebook, we've already defined complex numbers.

    If $z$ takes the form

    \[
    \LARGE z = x + jy
    \]

    then multiplying by $j$ would turn it into this

    \[
    \LARGE j\,(x + jy) = jx + j^2 y = -y + jx
    \]

    making the real component become the old $y$ component but negative and the imaginary component the old $x$ component, which is the same as shifting around the circle by $90^\circ$.
    """)
    return


@app.cell
def j_code(AMBER, BLUE, GREEN, RED, arrow, circle, complex_plane, mo, np):
    z_start = 1 / np.sqrt(2) + 1j / np.sqrt(2)

    turns = [z_start, 1j * z_start, 1j**2 * z_start, 1j**3 * z_start]
    turn_labels = ["z", "jz", "j²z", "j³z"]

    _fig, _ax = complex_plane(reach=1.4)
    circle(_ax)
    for _z, _color, _label in zip(
        turns, [AMBER, BLUE, GREEN, RED], turn_labels
    ):
        arrow(_ax, _z, _color, _label)

    _lines = [
        f"`{_label:<4} = {np.round(_z, 3)}`"
        for _z, _label in zip(turns, turn_labels)
    ]
    mo.vstack([mo.md("<br>".join(_lines)), _fig])
    return


@app.cell(hide_code=True)
def multiply_heading(mo):
    mo.md(r"""
    ## Multiplying adds angles and multiplies lengths

    The complex exponential form is nice because it makes these phase and amplitude operations really simple. If we have 2 complex numbers in this form with different amplitudes, $r_1, r_2$, and phases, $\theta_1, \theta_2$, multiplying the two does the following:

    \[
    \LARGE r_1 e^{j\theta_1} \cdot r_2 e^{j\theta_2} = r_1 r_2\, e^{j(\theta_1 + \theta_2)}
    \]

    This means that we can apply arbitrary phase shifts by multiplying by the complex exponential, $e^{j\theta}$, for example a $90^\circ$ phase shift would be

    \[
    \LARGE e^{j\omega t} \cdot e^{j \frac{\pi}{2}} = e^{j (\omega t + \frac{\pi}{2})} = \cos{(\omega t + \frac{\pi}{2})} + j \sin{(\omega t + \frac{\pi}{2})}
    \]

    Again, you can change the variables `z1`, `z2` to see what the product comes out too (try computing the $90^\circ$ example).
    """)
    return


@app.cell
def multiply_code(AMBER, BLUE, GREEN, arrow, circle, complex_plane, mo, np):
    r1 = 1.5
    r2 = 0.8
    theta_1 = 20  # degrees
    theta_2 = 70  # degrees
    z1 = r1 * np.exp(1j * np.radians(theta_1))
    z2 = r2 * np.exp(1j * np.radians(theta_2))

    product = z1 * z2

    _fig, _ax = complex_plane(reach=max(abs(z1), abs(z2), abs(product)) + 0.3)
    circle(_ax)
    arrow(_ax, z1, AMBER, "z₁")
    arrow(_ax, z2, BLUE, "z₂")
    arrow(_ax, product, GREEN, "z₁z₂")

    mo.vstack(
        [
            mo.md(
                f"$\\LARGE {r1} e^{{j {theta_1}^\\circ}} \cdot {r2} e^{{j {theta_2}^\\circ}} = "
                f"{r1 * r2:.2f} \\, e^{{j{theta_1 + theta_2}^\\circ}}$",
            ),
            mo.md(
                f"$\\LARGE |z_1||z_2| = {abs(z1):.2f} \\times {abs(z2):.2f} = {abs(product):.2f}$"
                f"$\\LARGE \\qquad \\theta_1 + \\theta_2 = {np.degrees(np.angle(z1)):.0f}^\\circ"
                f" + {np.degrees(np.angle(z2)):.0f}^\\circ"
                f" = {np.degrees(np.angle(product)):.0f}^\\circ$",
            ),
            _fig,
        ]
    )
    return


@app.cell(hide_code=True)
def rotate_heading(mo):
    mo.md(r"""
    ## A rotating complex number is two sinusoids

    This is just Euler's formula. When you see a complex exponential, it can be decomposed into a $\cos$ and $\sin$ which, in the case of [the video](https://tinyurl.com/mb-complex-numbers-video), represented either the real and lagged components of the voltage or current.

    \[
    \LARGE e^{j\omega t} = \cos(\omega t) + j\sin(\omega t)
    \]
    """)
    return


@app.cell
def rotate_controls(mo):
    phase_slider = mo.ui.slider(
        start=0, stop=360, step=5, value=60, label="ωt (deg)", show_value=True
    )
    return (phase_slider,)


@app.cell
def rotate_code(AMBER, BLUE, arrow, circle, mo, np, phase_slider, plt):
    phase = np.radians(phase_slider.value)
    point = np.exp(1j * phase)

    _fig = plt.figure(figsize=(9, 4))
    _ax_plane = _fig.add_subplot(1, 2, 1)
    _ax_plane.set_xlim(-1.4, 1.4)
    _ax_plane.set_ylim(-1.4, 1.4)
    _ax_plane.set_aspect("equal")
    _ax_plane.axhline(0, color="black", lw=0.8)
    _ax_plane.axvline(0, color="black", lw=0.8)
    _ax_plane.set_xlabel("Real = cos(ωt)")
    _ax_plane.set_ylabel("Imaginary = sin(ωt)")
    circle(_ax_plane)
    arrow(_ax_plane, point, "black")
    _ax_plane.plot(
        [point.real, point.real], [0, point.imag], color=BLUE, ls=":"
    )
    _ax_plane.plot(
        [0, point.real], [point.imag, point.imag], color=AMBER, ls=":"
    )

    _ax_time = _fig.add_subplot(1, 2, 2)
    _sweep = np.linspace(0, 360, 361)
    _ax_time.plot(
        _sweep,
        np.cos(np.radians(_sweep)),
        color=AMBER,
        label="cos(ωt)  real part",
    )
    _ax_time.plot(
        _sweep,
        np.sin(np.radians(_sweep)),
        color=BLUE,
        label="sin(ωt)  imaginary part",
    )
    _ax_time.plot(phase_slider.value, point.real, "o", color=AMBER, ms=9)
    _ax_time.plot(phase_slider.value, point.imag, "o", color=BLUE, ms=9)
    _ax_time.axvline(phase_slider.value, color="gray", lw=0.8)
    _ax_time.set_xlabel("ωt (deg)")
    _ax_time.set_xlim(0, 360)
    _ax_time.set_ylim(-1.3, 1.3)
    _ax_time.legend(loc="upper right", fontsize=9)
    _fig.tight_layout()

    mo.vstack([phase_slider, _fig])
    return


@app.cell(hide_code=True)
def capacitor_heading(mo):
    mo.md(r"""
    ## The derivative becomes a multiplication

    This is what I spent most of the time in [the video](https://tinyurl.com/mb-complex-numbers-video) discussing: current is related to the time derivative of the voltage which shifts the voltage $90^\circ$ ahead and scales it by $\omega = 2 \pi f$. Converting from a calc function to simple algebra, multiplying by $j = \sqrt{-1}$ does the phase shifting and $\omega$ stays as a multiplication, meaning we can represent the voltage to current relation by $j \omega$.

    \[
    \LARGE \frac{d}{dt}\,e^{j\omega t} = j\omega\, e^{j\omega t}
    \qquad\Longrightarrow\qquad
    \tilde i = j\omega C\,\tilde v
    \]

    > In the plot below, the capacitance, $C$, and frequency, $\omega$, are chosen strategically to output the same voltage and current. Try changing them.
    """)
    return


@app.cell
def capacitor_code(AMBER, BLUE, mo, np, plt):
    V0 = 1.0
    omega = 1000.0
    C = 1e-6

    v_tilde = V0
    i_tilde = 1j * omega * C * v_tilde

    _t = np.linspace(0, 2 * 2 * np.pi / omega, 500)
    _rotation = np.exp(1j * omega * _t)
    _v = (v_tilde * _rotation).real
    _i = (i_tilde * _rotation).real

    _fig, _ax = plt.subplots(figsize=(8, 3.5))
    _ax.plot(_t * 1e3, _v, color=AMBER, label="v(t) in V")
    _ax.plot(_t * 1e3, _i * 1e3, color=BLUE, label="i(t) in mA")
    _ax.set_xlabel("Time (ms)")
    _ax.legend(loc="upper right", fontsize=9)

    mo.vstack(
        [
            mo.md(
                f"$\\LARGE \\tilde i = j\\omega C\\tilde v = {i_tilde.real:.4f} + j({i_tilde.imag:.4f})\\ \\mathrm{{A}}$"
            ),
            mo.md(
                f"$\\LARGE |\\tilde i| = \\omega C V_0 = {abs(i_tilde) * 1e3:.3f}\\ \\mathrm{{mA}}$"
            ),
            mo.md(
                f"$\\LARGE \\angle\\tilde i = {np.degrees(np.angle(i_tilde)):.0f}^\\circ$"
            ),
            _fig,
        ]
    )
    return


if __name__ == "__main__":
    app.run()
