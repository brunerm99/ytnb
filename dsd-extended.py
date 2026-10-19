# /// script
# requires-python = ">=3.12"
# dependencies = [
#     "marimo>=0.25.1",
#     "matplotlib",
#     "numpy",
#     "plotly",
#     "scipy",
# ]
# ///

import marimo

__generated_with = "0.25.1"
app = marimo.App(width="medium")


@app.cell(hide_code=True)
def _(mo):
    mo.md(r"""
    # What Happens When a Radar Wave Hits a Raindrop?

    Provided as supplemental material for [Marshall Bruner](https://tinyurl.com/marshall-bruner-yt)'s animated video on the [drop size distribution](https://tinyurl.com/dsd-video).

    * [Website (MarshallBruner.com)](https://marshallbruner.com)
    * [GitHub](https://tinyurl.com/github-nb)
    * [YouTube](https://tinyurl.com/marshall-bruner-yt-nb)

    > Note that this is a marimo notebook (not Google Colab), so we have some extra features! The whole thing runs in your browser, so there's nothing to install and no server running the code. You can edit any cell and run it right here. Use the "App mode" button in the bottom right to hide the code and just see the notebook. When you switch back to edit mode, use the play button at the top to run everything.

    A radar image is made up of a ton of pixels. But what are the pixels made of?

    The video explains some of the physics of how this works using animations, but here we'll use more equations and interactive elements to drive home the concept.

    When we start diving down to the lower levels of this concept, we start to encounter some more difficult math. Here's some resources that will provide more context and more in-depth discussions:
    - Intro to Dual-Pol Weather Radar (rayleigh, dipole radiation pattern, good beginner resource) - Chandra, Beauchamp, Bechini (book) - https://tinyurl.com/intro-to-dual-pol
    - Radar Meteorology: A First Course - Rauber, Nesbitt (book) - https://tinyurl.com/meteorology-a-first-course
    - Polarimetric Doppler Weather Radar (dielectric sphere polarization) - Chandra, Bringi (book) - https://tinyurl.com/polarimetric-chandra
    - Absorption and Scattering of Light by Small Particles (great resource about induced-dipole model) - Bohren (book) - https://tinyurl.com/Absorption-and-Scattering
    - Doppler Radar and Weather Observations (scattering cross-section) - Doviac, Zrnic (book) - https://tinyurl.com/doppler-radar-observations
    - The Feynman Lectures Chapter 28 (gives a good fundamental understanding, really just a classic book) - Feynman (book) - https://tinyurl.com/feynman-ch28
    - Rayleigh, Mie Scattering - Chew (paper) - https://tinyurl.com/rayleigh-mie
    - Rayleigh vs. Mie Scattering - Radartutorial (article) - https://tinyurl.com/rayleigh-mie-radartutorial
    - Dipole Antenna - AntennaTheory (article) - https://tinyurl.com/dipole-antennatheory
    - NASA NPOL OLYMPEX RHI data of Bright Band - NASA (data) - https://tinyurl.com/olympex-bright-band
    - NASA NPOL OLYMPEX all day data from Nov. 13, 2015 - NASA (data) - https://tinyurl.com/olympex-13-nov-2015
    - Radar Range Equation for Weather Radar - Radar-Tutorial (article) - https://tinyurl.com/radar-range-equation
    - The Radar Equation in Meteorology - Probert-Jones (paper) - https://tinyurl.com/probert-jones
    - Path To NEXRAD - Brown, Lewis (article) - https://tinyurl.com/path-to-nexrad
    - The WSR-88D and the WSR-88D Operational Support Facility - Crum, Alberty (article) - https://tinyurl.com/wsr88d-facility

    <img src="https://notebooks.marshallbruner.com/public/raindrops_are_antennas.png"
         alt="Raindrops are Antennas"
         style="width: 100%; max-width: 640px; border-radius: 8px; display: block; margin: 1.5rem auto 0;" />
    """)
    return


@app.cell
def imports():
    from math import gamma

    import marimo as mo
    import numpy as np
    import plotly.graph_objects as go
    from plotly.subplots import make_subplots
    from scipy.constants import epsilon_0

    return epsilon_0, gamma, go, make_subplots, mo, np


@app.cell
def visual_style(mo):
    BACKGROUND = "#183340"
    BLUE = "#58C4DD"
    ACCENT = "#FFFF00"
    GREEN = "#5CD0B3"
    INK = "#DCE6EB"
    MUTED = "#A9BBC4"
    ICE = "#DBF1FD"

    def rgba(hex_color, alpha):
        red, green, blue = (int(hex_color[i : i + 2], 16) for i in (1, 3, 5))
        return f"rgba({red}, {green}, {blue}, {alpha})"

    def axis_style(grid=True, **overrides):
        # Muted spines and ticks, ink labels, faint grid.
        style = dict(
            showline=True,
            linecolor=MUTED,
            linewidth=1,
            ticks="outside",
            tickcolor=MUTED,
            tickfont=dict(color=MUTED),
            title_font=dict(color=INK),
            zeroline=False,
            showgrid=grid,
            gridcolor=rgba(MUTED, 0.22),
            gridwidth=1,
        )
        style.update(overrides)
        return style

    def style_figure(figure, height, margin=None, **layout):
        settings = dict(
            template="none",
            paper_bgcolor=BACKGROUND,
            plot_bgcolor=BACKGROUND,
            font=dict(color=INK),
            showlegend=False,
            hovermode=False,
            margin=margin or dict(l=50, r=20, t=40, b=45),
            height=height,
        )
        settings.update(layout)
        figure.update_layout(**settings)
        return figure

    def show_plot(figure):
        # Static plotly output. The browser redraws the existing plot in place
        # on each slider change instead of reloading a rendered image.
        return mo.ui.plotly(
            figure,
            config={"staticPlot": True, "displayModeBar": False},
        )

    return (
        ACCENT,
        BACKGROUND,
        BLUE,
        GREEN,
        ICE,
        INK,
        MUTED,
        axis_style,
        rgba,
        show_plot,
        style_figure,
    )


@app.cell(hide_code=True)
def notebook_outline(mo):
    mo.sidebar(mo.outline(label="Contents"), width="17rem")
    return


@app.cell
def notebook_title(mo):
    mo.md(r"""
    ## Overview of the progression

    \[
    x=ka
    \;\longrightarrow\;
    \mathbf E_{\rm in}
    \;\longrightarrow\;
    \mathbf P
    \;\longrightarrow\;
    \mathbf p
    \;\longrightarrow\;
    \mathbf E_s
    \;\longrightarrow\;
    \sigma_{\rm back}
    \;\longrightarrow\;
    Z
    \]

    Each arrow here is one piece of physics we have to do. We start with a drop sitting in the beam and we end with a number on the display.

    $x = ka$ is the size parameter, and it's the first thing we look at because it decides how hard the rest of the chain is going to be. If the drop is small compared to the wavelength, it sees a nearly uniform field and everything downstream is simple (or at least _simpler_). If it isn't, we're stuck solving the whole thing with Mie theory.

    $\mathbf{E}_{\rm in}$ is the field the drop actually sees. We're in the far field of the antenna, so it's just a plane wave washing over the particle.

    $\mathbf{P}$ is the polarization that field induces inside the drop. Water has a huge dielectric constant at microwave frequencies, so the field pulls charge apart much harder than it would in ice. This is exactly why the same size particle gives you a very different return depending on what phase it's in.

    $\mathbf{p} = \int \mathbf{P}\, dV$ collapses the whole drop down to a single point dipole. This is the step that's only really correct when $x$ is small. Get the drop big enough and different parts of it are being driven out of phase with each other, and there's no single dipole left as a simplification.

    $\mathbf{E}_s$ is what that dipole radiates back out. Accelerating charge radiates, so the oscillating dipole re-emits a field in every direction. The re-radiation is the scattering.

    You could solve for the radiation from the particle in any direction (useful for bistatic radar), but we choose $\sigma_{\rm back}$ because the direction coming back to our radar is what we care about.

    $$\sigma_{\rm back} = \lim_{r \to \infty} 4\pi r^2 \frac{|\mathbf{E}_s|^2}{|\mathbf{E}_{\rm in}|^2}$$

    It has units of area, and it's the number that tells us how visible this one drop is to a monostatic radar.

    $Z$ is where we stop talking about one drop and start talking about a volume, because a radar never sees one drop. We sum $\sigma_{\rm back}$ over the whole drop size distribution in the resolution volume. In the Rayleigh limit $\sigma_{\rm back} \propto D^6$, which is where $Z = \int N(D)\, D^6\, dD$ comes from. The $D^6$ dependence is why larger drops dominate the reflectivity.

    The reason we can walk through this in a straight line at all is that every step is linear. The field induces polarization, the polarization radiates, the radiated power adds. Once $x$ gets large enough that the dipole approximation falls apart, the chain stops being a chain and we have to solve the whole boundary value problem at once. I'll have to cover that in another video...
    """)
    return


@app.cell
def rayleigh_heading(mo):
    mo.md(r"""
    ## How small is small?

    We keep saying the drop has to be small, but small compared to what? The only length the wave knows about is its own wavelength.

    \[
    x=k_0a=\frac{\pi D}{\lambda},
    \qquad
    \Delta\phi_{\rm incident}=k_0D=2x
    \]

    The second quantity is the one that matters physically. The wave hits the front of the drop first, and by the time that crest reaches the back face the phase has advanced by $\Delta\phi = k_0 D$, which is just $2x$. So $x$ is really a measure of the phase spread across the drop, not of its size on its own.

    When $\Delta\phi$ is small, every charge inside feels about the same field at the same instant, their contributions add in phase, and the drop acts like a single dipole. When it gets large, the front is being pushed while the back is being pulled, and those contributions start cancelling. The coherence factor $|C_{\rm phase}|$ below tracks how much of the response survives.

    The rule of thumb is $D < \lambda/10$, or $x < 0.31$. At S-band that's 10 mm, and raindrops top out around 8 mm, so we're fine across the whole distribution. At X-band it's 3.2 mm, and that same 8 mm drop is already out at $x = 0.79$.

    Play with the sliders and watch $|C_{\rm phase}|$.
    """)
    return


@app.cell
def rayleigh_controls(mo):
    diameter_slider = mo.ui.slider(
        start=0.1,
        stop=8.0,
        step=0.1,
        value=1.0,
        label=r"$D$ (mm)",
        show_value=True,
    )
    wavelength_slider = mo.ui.slider(
        start=30,
        stop=110,
        step=1,
        value=100,
        label=r"$\lambda$ (mm)",
        show_value=True,
    )
    return diameter_slider, wavelength_slider


@app.cell
def rayleigh_helpers(
    ACCENT,
    BLUE,
    INK,
    MUTED,
    axis_style,
    go,
    make_subplots,
    np,
    rgba,
    style_figure,
):
    def sphere_phase_coherence(size_parameter):
        if abs(size_parameter) < 1e-4:
            return 1 - size_parameter**2 / 10
        return (
            3
            * (
                np.sin(size_parameter)
                - size_parameter * np.cos(size_parameter)
            )
            / size_parameter**3
        )

    def make_phase_figure(size_parameter):
        figure = make_subplots(
            rows=1,
            cols=2,
            column_widths=[0.59, 0.41],
            horizontal_spacing=0.06,
        )
        title_font = dict(color=INK, size=15)

        # Left panel: the incident wave sampled across the particle.
        position = np.linspace(-2.5, 2.5, 600)
        field = 0.82 * np.cos(size_parameter * position)
        inside = np.abs(position) <= 1

        figure.add_trace(
            go.Scatter(
                x=position,
                y=field,
                mode="lines",
                line=dict(color=BLUE, width=2),
                hoverinfo="skip",
            ),
            row=1,
            col=1,
        )
        figure.add_trace(
            go.Scatter(
                x=position[inside],
                y=field[inside],
                mode="lines",
                line=dict(color=ACCENT, width=5),
                hoverinfo="skip",
            ),
            row=1,
            col=1,
        )
        figure.add_shape(
            type="circle",
            x0=-1,
            y0=-1,
            x1=1,
            y1=1,
            fillcolor=rgba(BLUE, 0.18),
            line=dict(color=rgba(INK, 0.4), width=1.2),
            layer="below",
            row=1,
            col=1,
        )
        # Panel titles live in data coordinates so they stay attached to the
        # drawing when the equal-aspect axes shrink inside their domain.
        figure.add_annotation(
            x=0,
            y=1.3,
            xref="x",
            yref="y",
            text="phase across the particle",
            showarrow=False,
            font=title_font,
        )
        figure.update_xaxes(
            row=1,
            col=1,
            range=[-2.5, 2.5],
            tickvals=[-2, -1, 0, 1, 2],
            title_text="position / <i>a</i>",
            constrain="domain",
            **axis_style(grid=False),
        )
        figure.update_yaxes(
            row=1,
            col=1,
            range=[-1.25, 1.5],
            showticklabels=False,
            scaleanchor="x",
            scaleratio=1,
            constrain="domain",
            **axis_style(
                grid=False,
                ticks="",
                zeroline=True,
                zerolinecolor=rgba(MUTED, 0.5),
                zerolinewidth=1,
            ),
        )

        # Right panel: one phasor per slice, weighted by slice volume.
        slice_positions = np.linspace(-0.96, 0.96, 27)
        slice_weights = 1 - slice_positions**2
        slice_weights /= slice_weights.sum()
        slice_phases = size_parameter * slice_positions
        coherent_sum = np.sum(slice_weights * np.exp(1j * slice_phases))

        figure.add_shape(
            type="circle",
            x0=-1,
            y0=-1,
            x1=1,
            y1=1,
            line=dict(color=MUTED, width=1),
            row=1,
            col=2,
        )
        figure.add_annotation(
            x=0,
            y=1.5,
            xref="x2",
            yref="y2",
            text="volume-weighted phase",
            showarrow=False,
            font=title_font,
        )
        for phase, weight in zip(slice_phases, slice_weights):
            figure.add_trace(
                go.Scatter(
                    x=[0, np.cos(phase)],
                    y=[0, np.sin(phase)],
                    mode="lines",
                    line=dict(color=BLUE, width=1 + 14 * weight),
                    opacity=min(0.18 + 3 * weight, 1),
                    hoverinfo="skip",
                ),
                row=1,
                col=2,
            )
        figure.add_annotation(
            x=coherent_sum.real,
            y=coherent_sum.imag,
            ax=0,
            ay=0,
            xref="x2",
            yref="y2",
            axref="x2",
            ayref="y2",
            text="",
            showarrow=True,
            arrowhead=2,
            arrowsize=1.2,
            arrowwidth=3.5,
            arrowcolor=ACCENT,
        )

        # Phase angle ticks and labels around the unit circle.
        angle_labels = (
            (0, "0", dict(xanchor="left", yanchor="middle")),
            (np.pi / 2, "π/2", dict(xanchor="center", yanchor="bottom")),
            (np.pi, "π", dict(xanchor="right", yanchor="middle")),
            (3 * np.pi / 2, "3π/2", dict(xanchor="center", yanchor="top")),
        )
        tick_x, tick_y = [], []
        for angle, label, anchors in angle_labels:
            tick_x += [0.95 * np.cos(angle), 1.05 * np.cos(angle), None]
            tick_y += [0.95 * np.sin(angle), 1.05 * np.sin(angle), None]
            figure.add_annotation(
                x=1.1 * np.cos(angle),
                y=1.1 * np.sin(angle),
                xref="x2",
                yref="y2",
                text=label,
                showarrow=False,
                font=dict(color=MUTED, size=13),
                **anchors,
            )
        figure.add_trace(
            go.Scatter(
                x=tick_x,
                y=tick_y,
                mode="lines",
                line=dict(color=MUTED, width=1),
                hoverinfo="skip",
            ),
            row=1,
            col=2,
        )
        figure.update_xaxes(
            row=1,
            col=2,
            range=[-1.35, 1.35],
            visible=False,
            constrain="domain",
        )
        figure.update_yaxes(
            row=1,
            col=2,
            range=[-1.4, 1.7],
            visible=False,
            scaleanchor="x2",
            scaleratio=1,
            constrain="domain",
        )

        style_figure(figure, height=350, margin=dict(l=20, r=20, t=15, b=45))
        return figure

    return make_phase_figure, sphere_phase_coherence


@app.cell
def rayleigh_lab(
    diameter_slider,
    make_phase_figure,
    mo,
    np,
    show_plot,
    sphere_phase_coherence,
    wavelength_slider,
):
    diameter_mm = diameter_slider.value
    wavelength_mm = wavelength_slider.value
    size_parameter = np.pi * diameter_mm / wavelength_mm
    incident_phase_span_deg = np.degrees(2 * size_parameter)
    phase_coherence = abs(sphere_phase_coherence(size_parameter))

    phase_plot = show_plot(make_phase_figure(size_parameter))

    mo.vstack(
        [
            mo.hstack(
                [diameter_slider, wavelength_slider],
                widths="equal",
                gap=2,
            ),
            mo.md(
                rf"$x={size_parameter:.3f}$"
                rf"$\qquad \Delta\phi={incident_phase_span_deg:.1f}^\circ$"
                rf"$\qquad |C_\mathrm{{phase}}|={phase_coherence:.3f}$"
            ),
            phase_plot,
        ],
        gap=1,
    )
    return diameter_mm, wavelength_mm


@app.cell
def polarization_heading(mo):
    mo.md(r"""
    ## What the field does inside the drop

    We've established the drop is small enough to see one uniform field. So what does that field do to it?

    A raindrop isn't a conductor, so the charge can't run to the surface and cancel the field the way it would on metal. The bound charge stretches a little and stops. That stretching is the polarization $\mathbf{P}$, and it sets up a field of its own pointing back against the incident field, so the drop partially shields itself.

    \[
    K=\frac{\varepsilon_r-1}{\varepsilon_r+2},
    \qquad
    \mathbf E_{\rm in}=\frac{3}{\varepsilon_r+2}\mathbf E_i,
    \qquad
    \mathbf P=3\varepsilon_0K\mathbf E_i
    \]

    Water sits near $\varepsilon_r = 80$ at microwave frequencies, so only about 4% of the incident field makes it inside (4% comes from $1-K$, compute it yourself!). That sounds like bad news for scattering, but the polarization isn't set by the internal field alone. It's that field times how hard the material responds to it, which is $\varepsilon_r-1$. Water shields well and responds strongly for the same reason, so the small factor and the large one cancel. That's how the equation for $\mathbf{E}_{i} \rightarrow \mathbf{P} = 3 \varepsilon_0 K \mathbf{E}_i$.

    What's left is $K$, and $K$ saturates. Water gives $K = 0.96$, and taking $\varepsilon_r$ to infinity only buys you the last 4%. This is the whole reason we can tell rain from snow. Dry ice is around $\varepsilon_r = 3.2$, so $K = 0.42$, and since backscatter goes as $|K|^2$ that's 0.93 against 0.18. A water sphere returns about 7 dB more than an ice sphere of the same size at the same wavelength.

    \[
    \rho_{\rm bound}=-\nabla\cdot\mathbf P=0,
    \qquad
    \sigma_{\rm bound}=\mathbf P\cdot\hat{\mathbf n},
    \qquad
    \sum q=0
    \]

    These say where the charge actually ends up. With $\mathbf{P}$ uniform there's no bound charge anywhere in the interior, so all of it collects on the surface, positive on one pole and negative on the other, falling off as the cosine of the angle from the field. The drop is still neutral overall, which is what $\sum q = 0$ is saying.

    That surface charge is the dipole we're about to integrate for.

    The sliders start at $\varepsilon_r = 3.2$, which is ice. Drag up to 80 and watch $K$ crawl the last bit to 1 while $E_{\rm in}/E_i$ collapses. Dragging the $\varepsilon_r$ slider, the exponential relationship becomes really obvious.
    """)
    return


@app.cell
def polarization_controls(mo):
    relative_permittivity_slider = mo.ui.slider(
        start=1.1,
        stop=80.0,
        step=0.1,
        value=3.2,
        label=r"lossless $\varepsilon_r$",
        show_value=True,
    )
    field_angle_slider = mo.ui.slider(
        start=0,
        stop=180,
        step=1,
        value=90,
        label=r"field angle ($^\circ$)",
        show_value=True,
    )
    field_phase_slider = mo.ui.slider(
        start=0,
        stop=1,
        step=0.01,
        value=0,
        label=r"$t/T$",
        show_value=True,
    )
    return field_angle_slider, field_phase_slider, relative_permittivity_slider


@app.cell
def polarization_helpers(
    ACCENT,
    BACKGROUND,
    BLUE,
    ICE,
    INK,
    MUTED,
    axis_style,
    go,
    make_subplots,
    np,
    rgba,
    style_figure,
):
    def make_polarization_figure(
        relative_permittivity,
        field_angle_deg,
        field_phase_cycles,
    ):
        figure = make_subplots(
            rows=2,
            cols=1,
            row_heights=[0.76, 0.24],
            vertical_spacing=0.09,
        )

        angle = np.radians(field_angle_deg)
        phase_sample = np.cos(2 * np.pi * field_phase_cycles)
        field_direction = np.array([np.cos(angle), np.sin(angle)])
        material_factor = (relative_permittivity - 1) / (
            relative_permittivity + 2
        )
        polarization_sample = 3 * material_factor * phase_sample
        visual_strength = min(abs(polarization_sample) / 2.9, 1)
        polarization_direction = np.sign(polarization_sample) * field_direction

        figure.add_shape(
            type="circle",
            x0=-1,
            y0=-1,
            x1=1,
            y1=1,
            fillcolor=rgba(BLUE, 0.18),
            line=dict(color=rgba(INK, 0.4), width=1),
            layer="below",
            row=1,
            col=1,
        )

        # Incident field arrows on either side of the drop.
        if abs(phase_sample) > 1e-3:
            field_vector = 0.45 * phase_sample * field_direction
            for origin_x in (-1.65, 1.65):
                for origin_y in (-0.7, 0, 0.7):
                    figure.add_annotation(
                        x=origin_x + field_vector[0],
                        y=origin_y + field_vector[1],
                        ax=origin_x,
                        ay=origin_y,
                        xref="x",
                        yref="y",
                        axref="x",
                        ayref="y",
                        text="",
                        showarrow=True,
                        arrowhead=2,
                        arrowsize=1.3,
                        arrowwidth=2.5,
                        arrowcolor=BLUE,
                    )

        pair_centers = np.array(
            [
                [x, y]
                for y in (-0.5, 0, 0.5)
                for x in (-0.5, 0, 0.5)
                if x * x + y * y < 0.6
            ]
        )
        separation = 0.13 * visual_strength
        for sign, color in ((1, ACCENT), (-1, ICE)):
            charges = pair_centers + sign * separation * polarization_direction
            figure.add_trace(
                go.Scatter(
                    x=charges[:, 0],
                    y=charges[:, 1],
                    mode="markers",
                    marker=dict(
                        size=10,
                        color=color,
                        line=dict(color=BACKGROUND, width=0.5),
                    ),
                    hoverinfo="skip",
                ),
                row=1,
                col=1,
            )

        boundary_angles = np.linspace(0, 2 * np.pi, 48, endpoint=False)
        surface_charge = polarization_sample * np.cos(boundary_angles - angle)
        figure.add_trace(
            go.Scatter(
                x=np.cos(boundary_angles),
                y=np.sin(boundary_angles),
                mode="markers",
                marker=dict(
                    size=9.5 * np.sqrt(np.abs(surface_charge) / 2.9),
                    color=[
                        ACCENT if value >= 0 else ICE
                        for value in surface_charge
                    ],
                ),
                hoverinfo="skip",
            ),
            row=1,
            col=1,
        )

        if visual_strength > 1e-3:
            arrow_length = 0.72 * visual_strength
            tip = arrow_length * polarization_direction
            # Keep the head proportional on short arrows, otherwise the head
            # overruns the shaft and renders as a blob.
            arrow_width = 3.5
            head_pixels = min(8.5, 30 * arrow_length)
            figure.add_annotation(
                x=tip[0],
                y=tip[1],
                ax=0,
                ay=0,
                xref="x",
                yref="y",
                axref="x",
                ayref="y",
                text="",
                showarrow=True,
                arrowhead=2,
                arrowwidth=arrow_width,
                arrowsize=max(0.3, head_pixels / (3 * arrow_width)),
                arrowcolor=ACCENT,
            )
            label_point = (arrow_length + 0.13) * polarization_direction
            figure.add_annotation(
                x=label_point[0],
                y=label_point[1],
                xref="x",
                yref="y",
                text="<b>p</b>",
                showarrow=False,
                font=dict(color=ACCENT, size=17),
            )

        figure.add_annotation(
            x=-1.95,
            y=1.18,
            xref="x",
            yref="y",
            text="<b>E</b><sub><i>i</i></sub>(<i>t</i>)",
            showarrow=False,
            xanchor="left",
            yanchor="bottom",
            font=dict(color=BLUE, size=15),
        )
        figure.add_annotation(
            x=0.70,
            y=-1.25,
            xref="x",
            yref="y",
            text="Σ<i>q</i> = 0",
            showarrow=False,
            xanchor="left",
            yanchor="bottom",
            font=dict(color=INK, size=14),
        )
        figure.add_annotation(
            x=0,
            y=1.45,
            xref="x",
            yref="y",
            text="induced polarization",
            showarrow=False,
            font=dict(color=INK, size=15),
        )
        figure.update_xaxes(
            row=1,
            col=1,
            range=[-2.15, 2.15],
            visible=False,
            constrain="domain",
        )
        figure.update_yaxes(
            row=1,
            col=1,
            range=[-1.45, 1.6],
            visible=False,
            scaleanchor="x",
            scaleratio=1,
            constrain="domain",
        )

        # Bottom panel: where we are in the cycle.
        time_cycles = np.linspace(0, 1, 401)
        figure.add_trace(
            go.Scatter(
                x=time_cycles,
                y=np.cos(2 * np.pi * time_cycles),
                mode="lines",
                line=dict(color=BLUE, width=2.5),
                hoverinfo="skip",
            ),
            row=2,
            col=1,
        )
        figure.add_shape(
            type="line",
            x0=field_phase_cycles,
            x1=field_phase_cycles,
            y0=-1.25,
            y1=1.25,
            line=dict(color=ACCENT, width=1.2, dash="dash"),
            opacity=0.7,
            row=2,
            col=1,
        )
        figure.add_trace(
            go.Scatter(
                x=[field_phase_cycles],
                y=[phase_sample],
                mode="markers",
                marker=dict(
                    size=11,
                    color=ACCENT,
                    line=dict(color=BACKGROUND, width=1),
                ),
                cliponaxis=False,
                hoverinfo="skip",
            ),
            row=2,
            col=1,
        )
        figure.update_xaxes(
            row=2,
            col=1,
            range=[0, 1],
            tickvals=[0, 0.25, 0.5, 0.75, 1],
            title_text="<i>t</i>/<i>T</i>",
            **axis_style(),
        )
        figure.update_yaxes(
            row=2,
            col=1,
            range=[-1.25, 1.25],
            tickvals=[-1, 0, 1],
            title_text="<i>E<sub>i</sub></i>(<i>t</i>)/<i>E</i><sub>0</sub>",
            **axis_style(
                zeroline=True,
                zerolinecolor=rgba(MUTED, 0.5),
                zerolinewidth=1,
            ),
        )

        style_figure(figure, height=680, margin=dict(l=60, r=20, t=15, b=45))
        return figure

    return (make_polarization_figure,)


@app.cell
def polarization_lab(
    epsilon_0,
    field_angle_slider,
    field_phase_slider,
    make_polarization_figure,
    mo,
    relative_permittivity_slider,
    show_plot,
):
    relative_permittivity = relative_permittivity_slider.value
    field_angle_deg = field_angle_slider.value
    field_phase_cycles = field_phase_slider.value

    material_factor = (relative_permittivity - 1) / (relative_permittivity + 2)
    internal_field_ratio = 3 / (relative_permittivity + 2)
    polarization_per_incident_field = 3 * epsilon_0 * material_factor

    polarization_plot = show_plot(
        make_polarization_figure(
            relative_permittivity,
            field_angle_deg,
            field_phase_cycles,
        )
    )

    mo.vstack(
        [
            mo.hstack(
                [
                    relative_permittivity_slider,
                    field_angle_slider,
                    field_phase_slider,
                ],
                widths="equal",
                wrap=True,
                gap=2,
            ),
            mo.md(
                rf"$K={material_factor:.3f}$"
                rf"$\qquad E_{{\rm in}}/E_i={internal_field_ratio:.3f}$"
                rf"$\qquad P/E_i={polarization_per_incident_field:.3e}\ "
                rf"\mathrm{{C\,V^{{-1}}m^{{-1}}}}$"
            ),
            polarization_plot,
        ],
        gap=1,
    )
    return material_factor, relative_permittivity


@app.cell
def volume_heading(mo):
    mo.md(r"""
    ## Scaling with volume

    $\mathbf{P}$ is a density ($\mathbf{P}$ is the dipole moment, if you're bad at remembering tons of symbols, like me). It tells us how much dipole moment we get per unit volume, and nothing in the last section referred to the size of the drop. A 1 mm drop and a 5 mm drop sitting in the same field have the same $\mathbf{P}$.

    To get the dipole moment of the actual drop we have to integrate over it, and since $\mathbf{P}$ is uniform that integral collapses into a multiplication.

    \[
    \mathbf p=\int_V\mathbf P\,dV=\mathbf PV,
    \qquad
    N_{\rm pairs}\propto V\propto D^3,
    \qquad
    \sum q=0
    \]

    The volume is where size finally enters the problem. Double the diameter and you get eight times the volume, eight times as many stretched pairs, and eight times the dipole moment. The figure below counts the pairs out for you. However much volume we add, the charge still balances.

    Those moments add up cleanly because of the work we did two sections ago. Every pair in the drop feels the same field at the same instant, so all the little moments point the same direction and sum directly. If the drop were big enough for the phase to vary across it, each bit of added volume would buy you less than the last.

    It's worth seeing where this is headed. The scattered field is proportional to $p$, so it goes as $D^3$, and power goes as the field squared. That gives $D^6$, and it's why a few large drops can outshine thousands of small ones. Drag the slider to 2 and watch $\sigma/\sigma_0$ reach 64, which is 18 dB for a single doubling of diameter.
    """)
    return


@app.cell
def volume_control(mo):
    diameter_ratio_slider = mo.ui.slider(
        start=0.5,
        stop=2.0,
        step=0.05,
        value=1.0,
        label=r"$D/D_0$",
        show_value=True,
    )
    return (diameter_ratio_slider,)


@app.cell
def volume_helpers(ACCENT, BLUE, ICE, INK, go, np, rgba, style_figure):
    def sample_sphere_points(count, radius, seed):
        rng = np.random.default_rng(seed)
        directions = rng.normal(size=(count, 3))
        directions /= np.linalg.norm(directions, axis=1, keepdims=True)
        radial_distance = 0.88 * radius * rng.random(count) ** (1 / 3)
        return directions * radial_distance[:, None]

    def make_volume_figure(diameter_ratio):
        base_count = 20
        scaled_count = max(1, round(base_count * diameter_ratio**3))
        maximum_radius = max(1, diameter_ratio)
        center_offset = 1.05 * (maximum_radius + 1)

        figure = go.Figure()
        cases = [
            (-center_offset, 1, base_count, 7, "<i>D</i><sub>0</sub>"),
            (
                center_offset,
                diameter_ratio,
                scaled_count,
                7,
                f"{diameter_ratio:.2f}<i>D</i><sub>0</sub>",
            ),
        ]

        pair_direction = np.array([0.6, 0.8])
        pair_separation = 0.045
        for center_x, radius, count, seed, label in cases:
            points = sample_sphere_points(count, radius, seed)
            projected = points[:, [0, 2]] + np.array([center_x, 0])

            figure.add_shape(
                type="circle",
                x0=center_x - radius,
                y0=-radius,
                x1=center_x + radius,
                y1=radius,
                fillcolor=rgba(BLUE, 0.16),
                line=dict(color=rgba(INK, 0.5), width=1.3),
                layer="below",
            )
            for sign, color in ((1, ACCENT), (-1, ICE)):
                charges = projected + sign * pair_separation * pair_direction
                figure.add_trace(
                    go.Scatter(
                        x=charges[:, 0],
                        y=charges[:, 1],
                        mode="markers",
                        marker=dict(size=4.6, color=color, opacity=0.7),
                        hoverinfo="skip",
                    )
                )
            figure.add_annotation(
                x=center_x,
                y=-radius - 0.28,
                text=f"{label} · {count} pairs",
                showarrow=False,
                yanchor="top",
                font=dict(color=INK, size=12),
            )

        limit = center_offset + maximum_radius + 0.35
        figure.add_annotation(
            x=0,
            y=maximum_radius + 0.42,
            text="representative pairs at fixed volume density",
            showarrow=False,
            font=dict(color=INK, size=15),
        )
        figure.update_xaxes(range=[-limit, limit], visible=False, constrain="domain")
        figure.update_yaxes(
            range=[-maximum_radius - 0.65, maximum_radius + 0.62],
            visible=False,
            scaleanchor="x",
            scaleratio=1,
            constrain="domain",
        )
        style_figure(figure, height=380, margin=dict(l=20, r=20, t=15, b=15))
        return figure

    return (make_volume_figure,)


@app.cell
def volume_lab(diameter_ratio_slider, make_volume_figure, mo, show_plot):
    diameter_ratio = diameter_ratio_slider.value
    relative_volume = diameter_ratio**3
    relative_dipole_moment = relative_volume
    relative_backscatter = diameter_ratio**6

    volume_plot = show_plot(make_volume_figure(diameter_ratio))

    mo.vstack(
        [
            diameter_ratio_slider,
            mo.md(
                rf"$D/D_0={diameter_ratio:.2f}$"
                rf"$\qquad p/p_0={relative_dipole_moment:.2f}$"
                rf"$\qquad \sigma/\sigma_0={relative_backscatter:.2f}$"
                r"$\qquad \sum q=0$"
            ),
            volume_plot,
        ],
        gap=1,
    )
    return (diameter_ratio,)


@app.cell
def scattering_heading(mo):
    mo.md(r"""
    ## From dipole moment to backscatter

    We have a dipole and we know how strong it is. Now we need to know where it sends its energy.

    A dipole doesn't radiate the same amount in every direction. It sends the most broadside to itself and nothing at all straight along its own axis. That falloff is $\sin^2\theta$ in power, with $\theta$ measured from $\mathbf{p}$, and it's what the pattern below is showing. [This scene from the video](https://youtu.be/l0rjKM_bbM8?si=ZmFmhycYzLlWOqad&t=284) shows where the sine comes from: when the charge accelerates, it puts a kink in its own field lines, and that kink is biggest broadside to the motion and disappears along it.

    \[
    \mathbf E_s=
    \frac{k_0^2}{4\pi\varepsilon_0}
    \left[\hat{\mathbf s}\times
    (\mathbf p\times\hat{\mathbf s})\right]
    \frac{e^{-jk_0r}}{r}
    \]

    The cross product is doing all that work. It keeps only the part of $\mathbf{p}$ that looks sideways from where you're standing, so looking down the axis leaves you nothing to see.

    > If you're getting confused with all these directions, scroll down some to see the plot!

    For a radar this works out nicely. The drop gets polarized along the transmitted field, which points across the direction the wave is traveling, so the path back to the antenna sits at $\theta = 90^\circ$ which is the peak.

    \[
    \sigma_{\rm back}
    =\frac{\pi^5}{\lambda^4}|K|^2D^6
    \]

    Evaluating that scattered field at $\theta = 90^\circ$ and substituting $\mathbf{p} = \mathbf{P}V$ gives the backscatter cross section. The $|K|^2$ comes from the material, the $D^6$ from the volume showing up squared, and the $\lambda^{-4}$ from the two factors of $k_0$ in the radiated field.
    """)
    return


@app.cell
def observation_control(mo):
    observation_angle_slider = mo.ui.slider(
        start=0,
        stop=180,
        step=1,
        value=90,
        label=r"$\theta$ from $\mathbf{p}$ ($^\circ$)",
        show_value=True,
    )
    return (observation_angle_slider,)


@app.cell
def scattering_helpers(
    ACCENT,
    BACKGROUND,
    BLUE,
    INK,
    MUTED,
    go,
    np,
    rgba,
    style_figure,
):
    def make_scattering_figure(observation_angle_deg):
        angles_deg = np.linspace(0, 360, 721)
        angles = np.radians(angles_deg)
        observation_angle = np.radians(observation_angle_deg)

        figure = go.Figure()
        figure.add_trace(
            go.Scatterpolar(
                theta=angles_deg,
                r=np.abs(np.sin(angles)),
                mode="lines",
                line=dict(color=BLUE, width=2.5),
                name="|<i>E<sub>s</sub></i>|",
                hoverinfo="skip",
            )
        )
        figure.add_trace(
            go.Scatterpolar(
                theta=angles_deg,
                r=np.sin(angles) ** 2,
                mode="lines",
                line=dict(color=ACCENT, width=2.5),
                name="power",
                hoverinfo="skip",
            )
        )
        figure.add_trace(
            go.Scatterpolar(
                theta=[observation_angle_deg],
                r=[np.sin(observation_angle) ** 2],
                mode="markers",
                marker=dict(size=10, color=ACCENT),
                showlegend=False,
                hoverinfo="skip",
            )
        )
        style_figure(
            figure,
            height=480,
            margin=dict(l=40, r=40, t=50, b=60),
            title=dict(
                text="dipole pattern",
                x=0.5,
                xanchor="center",
                font=dict(color=INK, size=15),
            ),
            showlegend=True,
            legend=dict(
                orientation="h",
                x=0.5,
                xanchor="center",
                y=-0.06,
                yanchor="top",
                bgcolor="rgba(0, 0, 0, 0)",
                font=dict(color=INK),
            ),
            polar=dict(
                bgcolor=BACKGROUND,
                # Zero at the top, angles increasing clockwise, like the
                # matplotlib version.
                angularaxis=dict(
                    rotation=90,
                    direction="clockwise",
                    dtick=45,
                    ticksuffix="°",
                    tickfont=dict(color=MUTED),
                    gridcolor=rgba(MUTED, 0.3),
                    linecolor=MUTED,
                ),
                radialaxis=dict(
                    range=[0, 1],
                    tickvals=[0.5, 1],
                    showticklabels=False,
                    ticks="",
                    gridcolor=rgba(MUTED, 0.3),
                    linecolor="rgba(0, 0, 0, 0)",
                ),
            ),
        )
        return figure

    return (make_scattering_figure,)


@app.cell
def scattering_lab(
    diameter_mm,
    diameter_ratio,
    make_scattering_figure,
    material_factor,
    mo,
    np,
    observation_angle_slider,
    relative_permittivity,
    show_plot,
    wavelength_mm,
):
    observation_angle_deg = observation_angle_slider.value
    angular_power_factor = np.sin(np.radians(observation_angle_deg)) ** 2

    scaled_diameter_m = diameter_mm * diameter_ratio * 1e-3
    wavelength_m = wavelength_mm * 1e-3
    monostatic_backscatter_m2 = (
        np.pi**5
        / wavelength_m**4
        * abs(material_factor) ** 2
        * scaled_diameter_m**6
    )
    angle_cross_section_m2 = monostatic_backscatter_m2 * angular_power_factor
    scaled_size_parameter = np.pi * scaled_diameter_m / wavelength_m
    internal_size_parameter = (
        np.sqrt(relative_permittivity) * scaled_size_parameter
    )

    scattering_plot = show_plot(make_scattering_figure(observation_angle_deg))

    mo.vstack(
        [
            observation_angle_slider,
            mo.md(
                rf"$\sin^2\theta={angular_power_factor:.3f}$"
                rf"$\qquad \sigma(\theta)={angle_cross_section_m2:.2e}\ "
                r"\mathrm{m^2}$"
                rf"$\qquad x={scaled_size_parameter:.3f}$"
                rf"$\qquad |\sqrt{{\varepsilon_r}}|x={internal_size_parameter:.3f}$"
            ),
            scattering_plot,
        ],
        gap=1,
    )
    return


@app.cell
def dsd_heading(mo):
    mo.md(r"""
    ## Build a drop size distribution

    Everything so far has been one drop. A radar never sees one drop, so we need to know how many of each size are in there. That's the drop size distribution $N(D)$.

    \[
    N(D)=N_w f(\mu)
    \left(\frac{D}{D_0}\right)^\mu
    e^{-(3.67+\mu)D/D_0}
    \]

    This is the normalized gamma form, and the three sliders are its three knobs. $N_w$ scales how many drops there are, $D_0$ sets the middle of the size range, and $\mu$ controls the shape.

    Measuring and modeling real drop size distributions is a whole field on its own, and I'm not going to do it justice here. If you want it done properly, [Radar Meteorology: A First Course](https://tinyurl.com/meteorology-a-first-course) is the gentlest starting point, [Polarimetric Doppler Weather Radar](https://tinyurl.com/polarimetric-chandra) is where this normalized gamma form comes from, and [Doppler Radar and Weather Observations](https://tinyurl.com/doppler-radar-observations) covers the moments and how they connect to rain rate.

    \[
    M_n=\int_0^\infty D^nN(D)\,dD,
    \qquad
    M_0=N_t,
    \qquad
    M_3\propto \text{water volume},
    \qquad
    Z=M_6
    \]

    Those integrals are the moments of the distribution, and each power of $D$ pulls out a different physical quantity. $M_0$ is the number of drops per cubic meter. $M_3$ is proportional to how much water is actually up there. $M_6$ is $Z$, since backscatter from a single drop goes as $D^6$.

    Reflectivity is just the sixth moment of the drop size distribution, and every step we walked through is why the exponent is a 6.

    Watch $Z$ and $M_3$ as you move $D_0$. They pull apart fast, which is why reflectivity alone is a rough way to guess rainfall.
    """)
    return


@app.cell
def dsd_math(gamma, np):
    def normalized_gamma_distribution(
        diameter_mm,
        log10_nw,
        median_volume_diameter_mm,
        shape_parameter,
    ):
        number_concentration = 10**log10_nw
        normalization = (
            6
            / 3.67**4
            * (3.67 + shape_parameter) ** (shape_parameter + 4)
            / gamma(shape_parameter + 4)
        )
        return (
            number_concentration
            * normalization
            * (diameter_mm / median_volume_diameter_mm) ** shape_parameter
            * np.exp(
                -(3.67 + shape_parameter)
                * diameter_mm
                / median_volume_diameter_mm
            )
        )

    def distribution_moment(diameter_mm, distribution, order):
        return np.trapezoid(diameter_mm**order * distribution, diameter_mm)

    def rain_rate(diameter_mm, distribution):
        drop_mass_g = np.pi * diameter_mm**3 / 6000
        fall_speed_mps = 17.67 * (diameter_mm / 10) ** 0.67
        return 3.6 * np.trapezoid(
            drop_mass_g * fall_speed_mps * distribution,
            diameter_mm,
        )

    return distribution_moment, normalized_gamma_distribution, rain_rate


@app.cell
def dsd_controls(mo):
    median_volume_diameter_slider = mo.ui.slider(
        start=0.4,
        stop=3.5,
        step=0.05,
        value=1.5,
        label=r"$D_0$ (mm)",
        show_value=True,
    )
    shape_parameter_slider = mo.ui.slider(
        start=-0.9,
        stop=10.0,
        step=0.1,
        value=2.0,
        label=r"$\mu$",
        show_value=True,
    )
    log10_nw_slider = mo.ui.slider(
        start=2.0,
        stop=5.5,
        step=0.05,
        value=4.0,
        label=r"$\log_{10}N_w$",
        show_value=True,
    )
    return (
        log10_nw_slider,
        median_volume_diameter_slider,
        shape_parameter_slider,
    )


@app.cell
def dsd_plot_helper(
    ACCENT,
    BLUE,
    GREEN,
    INK,
    MUTED,
    axis_style,
    go,
    make_subplots,
    np,
    rgba,
    style_figure,
):
    def make_dsd_weighting_figure(
        diameter_mm,
        distribution,
        median_volume_diameter_mm,
    ):
        figure = make_subplots(
            rows=3,
            cols=1,
            shared_xaxes=True,
            vertical_spacing=0.05,
            row_heights=[0.375, 0.3125, 0.3125],
        )
        number_upper = max(1e6, 10 ** np.ceil(np.log10(distribution.max())))

        figure.add_trace(
            go.Scatter(
                x=diameter_mm,
                y=distribution,
                mode="lines",
                line=dict(color=BLUE, width=3),
                hoverinfo="skip",
            ),
            row=1,
            col=1,
        )
        figure.update_yaxes(
            row=1,
            col=1,
            type="log",
            range=[-2, np.log10(number_upper)],
            dtick=2,
            exponentformat="power",
            showexponent="all",
            title_text="<i>N</i>(<i>D</i>)",
            **axis_style(),
        )

        for row, order, color, label in (
            (2, 3, GREEN, "water: <i>D</i><sup>3</sup><i>N</i>(<i>D</i>)"),
            (
                3,
                6,
                ACCENT,
                "reflectivity: <i>D</i><sup>6</sup><i>N</i>(<i>D</i>)",
            ),
        ):
            weighted_distribution = diameter_mm**order * distribution
            normalized_weight = weighted_distribution / np.trapezoid(
                weighted_distribution,
                diameter_mm,
            )
            figure.add_trace(
                go.Scatter(
                    x=diameter_mm,
                    y=normalized_weight,
                    mode="lines",
                    line=dict(color=color, width=3),
                    fill="tozeroy",
                    fillcolor=rgba(color, 0.18),
                    hoverinfo="skip",
                ),
                row=row,
                col=1,
            )
            figure.update_yaxes(
                row=row,
                col=1,
                range=[0, 1.08 * normalized_weight.max()],
                title_text=label,
                **axis_style(ticks="", showticklabels=False),
            )

        figure.add_vline(
            x=median_volume_diameter_mm,
            line=dict(color=MUTED, width=1, dash="dash"),
            opacity=0.65,
            row="all",
            col=1,
        )
        figure.update_xaxes(range=[0, 8], **axis_style())
        figure.update_xaxes(row=3, col=1, title_text="<i>D</i> (mm)")
        figure.add_annotation(
            xref="paper",
            yref="paper",
            x=0.5,
            y=1.0,
            yshift=8,
            xanchor="center",
            yanchor="bottom",
            text="the same distribution, weighted three ways",
            showarrow=False,
            font=dict(color=INK, size=15),
        )
        style_figure(figure, height=560, margin=dict(l=70, r=20, t=40, b=50))
        return figure

    return (make_dsd_weighting_figure,)


@app.cell
def dsd_builder_lab(
    distribution_moment,
    log10_nw_slider,
    make_dsd_weighting_figure,
    median_volume_diameter_slider,
    mo,
    normalized_gamma_distribution,
    np,
    rain_rate,
    shape_parameter_slider,
    show_plot,
):
    log10_nw = log10_nw_slider.value
    median_volume_diameter_mm = median_volume_diameter_slider.value
    shape_parameter = shape_parameter_slider.value

    dsd_diameter_mm = np.linspace(0.05, 8.0, 1000)
    custom_dsd = normalized_gamma_distribution(
        dsd_diameter_mm,
        log10_nw,
        median_volume_diameter_mm,
        shape_parameter,
    )
    total_number = distribution_moment(dsd_diameter_mm, custom_dsd, 0)
    water_moment = distribution_moment(dsd_diameter_mm, custom_dsd, 3)
    reflectivity_factor = distribution_moment(
        dsd_diameter_mm,
        custom_dsd,
        6,
    )
    reflectivity_dbz = 10 * np.log10(reflectivity_factor)
    custom_rain_rate = rain_rate(dsd_diameter_mm, custom_dsd)

    dsd_plot = show_plot(
        make_dsd_weighting_figure(
            dsd_diameter_mm,
            custom_dsd,
            median_volume_diameter_mm,
        )
    )

    controls = mo.hstack(
        [
            median_volume_diameter_slider,
            shape_parameter_slider,
            log10_nw_slider,
        ],
        widths="equal",
        wrap=True,
        gap=2,
    )
    mo.vstack(
        [
            controls,
            mo.md(
                rf"$M_0={total_number:.2e}\ \mathrm{{m^{{-3}}}}$"
                rf"$\qquad M_3={water_moment:.2e}\ "
                r"\mathrm{mm^3\,m^{-3}}$"
                rf"$\qquad Z={reflectivity_factor:.2e}\ "
                r"\mathrm{mm^6\,m^{-3}}$"
                rf"$={reflectivity_dbz:.1f}\ \mathrm{{dBZ}}$"
                rf"$\qquad R\approx{custom_rain_rate:.1f}\ \mathrm{{mm\,h^{{-1}}}}$"
            ),
            dsd_plot,
        ],
        gap=1,
    )
    return


@app.cell
def equal_water_heading(mo):
    mo.md(r"""
    ## Same water, different reflectivity
    """)
    return


@app.cell
def equal_water_control(mo):
    small_drop_count_slider = mo.ui.slider(
        start=1,
        stop=64,
        step=1,
        value=8,
        label="number of 1 mm drops",
        show_value=True,
    )
    return (small_drop_count_slider,)


@app.cell
def equal_water_helper(
    ACCENT,
    BACKGROUND,
    BLUE,
    INK,
    axis_style,
    go,
    make_subplots,
    np,
    style_figure,
):
    def make_equal_water_figure(small_drop_count):
        equivalent_diameter = small_drop_count ** (1 / 3)
        grid_width = int(np.ceil(np.sqrt(small_drop_count)))
        rows = int(np.ceil(small_drop_count / grid_width))

        figure = make_subplots(
            rows=1,
            cols=2,
            column_widths=[0.575, 0.425],
            horizontal_spacing=0.1,
        )

        # Left panel: the same water as many small drops or one large one.
        spacing = 0.30
        x_positions = np.arange(small_drop_count) % grid_width
        y_positions = np.arange(small_drop_count) // grid_width
        x_positions = -1.7 + spacing * (x_positions - (grid_width - 1) / 2)
        y_positions = spacing * (y_positions - (rows - 1) / 2)
        figure.add_trace(
            go.Scatter(
                x=x_positions,
                y=y_positions,
                mode="markers",
                marker=dict(
                    size=13,
                    color=BLUE,
                    opacity=0.8,
                    line=dict(color=BACKGROUND, width=0.5),
                ),
                showlegend=False,
                hoverinfo="skip",
            ),
            row=1,
            col=1,
        )
        figure.add_trace(
            go.Scatter(
                x=[1.55],
                y=[0],
                mode="markers",
                marker=dict(
                    size=13 * equivalent_diameter,
                    color=ACCENT,
                    opacity=0.9,
                    line=dict(color=BACKGROUND, width=0.8),
                ),
                showlegend=False,
                hoverinfo="skip",
            ),
            row=1,
            col=1,
        )
        for x, text in (
            (-1.7, f"{small_drop_count} × 1 mm"),
            (1.55, f"1 × {equivalent_diameter:.2f} mm"),
        ):
            figure.add_annotation(
                x=x,
                y=-1.45,
                xref="x",
                yref="y",
                text=text,
                showarrow=False,
                yanchor="bottom",
                font=dict(color=INK, size=12),
            )
        figure.add_annotation(
            x=-0.2,
            y=1.62,
            xref="x",
            yref="y",
            text="equal liquid-water volume",
            showarrow=False,
            font=dict(color=INK, size=15),
        )
        figure.update_xaxes(
            row=1,
            col=1,
            range=[-3.1, 2.7],
            visible=False,
            constrain="domain",
        )
        figure.update_yaxes(
            row=1,
            col=1,
            range=[-1.75, 1.85],
            visible=False,
            scaleanchor="x",
            scaleratio=1,
            constrain="domain",
        )

        # Right panel: third and sixth moments side by side.
        categories = ["small drops", "one large drop"]
        for values, name, color in (
            ([small_drop_count, equivalent_diameter**3], "Σ<i>D</i><sup>3</sup>", BLUE),
            ([small_drop_count, equivalent_diameter**6], "Σ<i>D</i><sup>6</sup>", ACCENT),
        ):
            figure.add_trace(
                go.Bar(
                    x=categories,
                    y=values,
                    name=name,
                    marker_color=color,
                    showlegend=True,
                    hoverinfo="skip",
                ),
                row=1,
                col=2,
            )
        figure.add_annotation(
            xref="x2 domain",
            yref="y2 domain",
            x=0.5,
            y=1.0,
            yshift=8,
            xanchor="center",
            yanchor="bottom",
            text="the sixth moment changes",
            showarrow=False,
            font=dict(color=INK, size=15),
        )
        figure.update_xaxes(row=1, col=2, **axis_style(grid=False, ticks=""))
        figure.update_yaxes(
            row=1,
            col=2,
            title_text="relative sum",
            rangemode="tozero",
            **axis_style(grid=False),
        )

        style_figure(
            figure,
            height=360,
            margin=dict(l=20, r=20, t=40, b=45),
            barmode="group",
            bargap=0.32,
            bargroupgap=0,
            showlegend=True,
            legend=dict(
                x=0.63,
                y=0.98,
                xanchor="left",
                yanchor="top",
                bgcolor="rgba(0, 0, 0, 0)",
                font=dict(color=INK),
            ),
        )
        return figure, equivalent_diameter

    return (make_equal_water_figure,)


@app.cell
def equal_water_lab(
    make_equal_water_figure,
    mo,
    np,
    show_plot,
    small_drop_count_slider,
):
    small_drop_count = small_drop_count_slider.value
    equal_water_figure, equivalent_large_diameter_mm = make_equal_water_figure(
        small_drop_count
    )
    equal_water_plot = show_plot(equal_water_figure)

    small_drop_reflectivity_sum = small_drop_count
    large_drop_reflectivity_sum = equivalent_large_diameter_mm**6
    reflectivity_ratio = (
        large_drop_reflectivity_sum / small_drop_reflectivity_sum
    )
    reflectivity_difference_db = 10 * np.log10(reflectivity_ratio)

    mo.vstack(
        [
            small_drop_count_slider,
            mo.md(
                rf"$D_{{\rm large}}={equivalent_large_diameter_mm:.2f}\ "
                rf"\mathrm{{mm}}$"
                rf"$\qquad Z_{{\rm small}}={small_drop_reflectivity_sum:.1f}$"
                rf"$\qquad Z_{{\rm large}}={large_drop_reflectivity_sum:.1f}$"
                rf"$\qquad {reflectivity_ratio:.1f}\times"
                rf"={reflectivity_difference_db:.1f}\ \mathrm{{dB}}$"
            ),
            equal_water_plot,
        ],
        gap=1,
    )
    return



@app.cell(hide_code=True)
def _(mo):
    mo.md(r"""
    # Extended Section
    """)
    return


@app.cell(hide_code=True)
def attenuation_heading(mo):
    mo.md(r"""
    ## What happens as the wave travels through rain?

    So far we've only cared about the energy that makes it back from one drop. Rain also removes energy from the beam as it travels. Some of that energy is absorbed and some is scattered in other directions. After the wave passes through enough rain, there is less left to reach whatever is behind it.

    The loss also happens twice for a radar measurement. The transmitted wave is attenuated on the way to the target, and the echo is attenuated again on the way back.

    \[
    P_{r,\rm measured}=P_{r,\rm no\ attenuation}\,10^{-2A/10}
    \]

    Here, $A$ is the one-way attenuation in dB along the path. The 2 accounts for the trip out and back.

    Attenuation gets worse as the wavelength gets shorter. X-band gives us more backscatter from each small drop through the $\lambda^{-4}$ term, but it also loses more energy passing through heavy rain. S-band gets less backscatter from each drop, but it can see through much more of the storm.

    That gives us enough to make a basic band-selection decision.
    """)
    return


@app.cell(hide_code=True)
def band_selection_problem(mo):
    band_selection = mo.ui.radio(
        options=["S-band", "C-band", "X-band"],
        label="Which band would you choose?",
    )

    mo.vstack(
        [
            mo.md(r"""
    ## Problem #1 - Band selection

    You're designing a weather radar that needs to measure storms out to 150 km. It will regularly look through heavy rain, and you still need to see what is happening behind the first strong cell. Ignore antenna size and cost for now.
    """),
            band_selection,
        ],
        gap=1,
    )
    return (band_selection,)


@app.cell(hide_code=True)
def band_selection_helpers(
    ACCENT,
    GREEN,
    INK,
    MUTED,
    axis_style,
    go,
    make_subplots,
    mo,
    np,
    rgba,
    show_plot,
    style_figure,
):
    def make_band_selection_figure(selected_band):
        band_names = ["S-band", "C-band", "X-band"]
        wavelengths_cm = np.array([10.0, 5.0, 3.0])
        attenuation_db_per_km = np.array([0.02, 0.20, 1.00])
        selected_index = band_names.index(selected_band)

        relative_drop_return_db = 10 * np.log10(
            (wavelengths_cm[0] / wavelengths_cm) ** 4
        )
        rain_path_km = np.linspace(0, 20, 200)

        figure = make_subplots(
            rows=1,
            cols=2,
            column_widths=[0.37, 0.63],
            horizontal_spacing=0.1,
        )

        bar_colors = [MUTED, MUTED, MUTED]
        bar_colors[selected_index] = ACCENT
        figure.add_trace(
            go.Bar(
                x=band_names,
                y=relative_drop_return_db,
                marker_color=bar_colors,
                width=0.65,
                text=[f"{value:.0f} dB" for value in relative_drop_return_db],
                textposition="outside",
                textfont=dict(color=INK, size=11),
                cliponaxis=False,
                showlegend=False,
                hoverinfo="skip",
            ),
            row=1,
            col=1,
        )

        for band_index, band_name in enumerate(band_names):
            two_way_loss_db = (
                -2 * attenuation_db_per_km[band_index] * rain_path_km
            )
            is_selected = band_name == selected_band
            figure.add_trace(
                go.Scatter(
                    x=rain_path_km,
                    y=two_way_loss_db,
                    mode="lines",
                    line=dict(
                        color=ACCENT if is_selected else MUTED,
                        width=3.5 if is_selected else 1.5,
                    ),
                    opacity=1 if is_selected else 0.45,
                    name=band_name,
                    showlegend=True,
                    hoverinfo="skip",
                ),
                row=1,
                col=2,
            )

        selected_loss_db = (
            -2 * attenuation_db_per_km[selected_index] * rain_path_km[-1]
        )
        figure.add_trace(
            go.Scatter(
                x=[rain_path_km[-1]],
                y=[selected_loss_db],
                mode="markers",
                marker=dict(size=9, color=ACCENT),
                showlegend=False,
                hoverinfo="skip",
            ),
            row=1,
            col=2,
        )
        figure.add_annotation(
            x=rain_path_km[-1],
            y=selected_loss_db,
            xref="x2",
            yref="y2",
            text=f"{selected_loss_db:.1f} dB",
            showarrow=False,
            xshift=-8,
            yshift=8,
            xanchor="right",
            yanchor="bottom",
            font=dict(color=INK, size=11),
        )
        for xref, yref, title in (
            ("x domain", "y domain", "Return from one small drop"),
            (
                "x2 domain",
                "y2 domain",
                "Signal after a two-way path through heavy rain",
            ),
        ):
            figure.add_annotation(
                xref=xref,
                yref=yref,
                x=0.5,
                y=1.0,
                yshift=6,
                xanchor="center",
                yanchor="bottom",
                text=title,
                showarrow=False,
                font=dict(color=INK, size=13),
            )

        panel_axis = dict(
            linecolor=rgba(MUTED, 0.35),
            tickfont=dict(color=INK),
            gridcolor=rgba(MUTED, 0.18),
        )
        figure.update_xaxes(
            row=1,
            col=1,
            **axis_style(grid=False, ticks="", **panel_axis),
        )
        figure.update_yaxes(
            row=1,
            col=1,
            range=[0, 23],
            title_text="Relative to S-band (dB)",
            **axis_style(**panel_axis),
        )
        figure.update_xaxes(
            row=1,
            col=2,
            range=[0, 20],
            title_text="Rain-filled path (km)",
            **axis_style(grid=False, **panel_axis),
        )
        figure.update_yaxes(
            row=1,
            col=2,
            range=[-42, 1],
            title_text="Power relative to no rain (dB)",
            **axis_style(**panel_axis),
        )

        style_figure(
            figure,
            height=340,
            margin=dict(l=60, r=20, t=75, b=50),
            title=dict(
                text=f"Why {selected_band} behaves this way",
                x=0.5,
                xanchor="center",
                font=dict(color=INK, size=15),
            ),
            showlegend=True,
            legend=dict(
                x=0.46,
                y=0.04,
                xanchor="left",
                yanchor="bottom",
                bgcolor="rgba(0, 0, 0, 0)",
                font=dict(color=INK),
            ),
        )
        return figure

    def make_band_selection_result(selected_band):
        if selected_band is None:
            return mo.md("Choose a band above to check your answer.")

        plot = show_plot(make_band_selection_figure(selected_band))

        if selected_band == "S-band":
            heading = "S-band is the best choice here."
            body = "The left plot shows that it gets the weakest return from one small drop, but the right plot shows why it still wins for this problem: much more signal survives the rain-filled path."
            border_color = GREEN
            background_color = "rgba(92, 208, 179, 0.08)"
        elif selected_band == "C-band":
            heading = "C-band is a compromise."
            body = "It gets more return from one drop than S-band, but it also loses more of the signal before it can reach storms farther down the path."
            border_color = ACCENT
            background_color = "rgba(255, 255, 0, 0.06)"
        else:
            heading = "X-band is not the best fit for this problem."
            body = "Its short wavelength gives the strongest return from one small drop, but heavy rain can remove most of that advantage before the signal completes the trip out and back."
            border_color = ACCENT
            background_color = "rgba(255, 255, 0, 0.06)"

        explanation = mo.Html(
            f"""<div style="
                padding: 0.45rem 0.7rem;
                border-left: 3px solid {border_color};
                border-radius: 4px;
                background: {background_color};
                color: {INK};
                line-height: 1.35;
            "><strong>{heading}</strong> {body}</div>"""
        )
        return mo.vstack([explanation, plot], gap=0.25)

    return (make_band_selection_result,)


@app.cell(hide_code=True)
def band_selection_feedback(band_selection, make_band_selection_result):
    band_selection_result = make_band_selection_result(band_selection.value)
    band_selection_result
    return


@app.cell(hide_code=True)
def attenuation_code_exercise(mo):
    attenuation_code = mo.ui.code_editor(
        value="""# your code here

    # replace None with your calculation
    two_way_loss_db = None
    """,
        language="python",
        theme="dark",
        min_height=150,
        label="Calculate the two-way loss",
    )
    attenuation_code_check = mo.ui.run_button(
        label="Check my code",
        kind="success",
    )
    return attenuation_code, attenuation_code_check


@app.cell(hide_code=True)
def attenuation_code_helpers(mo, np):
    def check_attenuation_code(code):
        namespace = {}
        try:
            exec(code, {"__builtins__": {}}, namespace)
            two_way_loss_db = namespace.get("two_way_loss_db")
            is_correct = isinstance(
                two_way_loss_db, (int, float)
            ) and np.isclose(
                two_way_loss_db,
                8.0,
            )
        except Exception:
            is_correct = False

        label = "Correct" if is_correct else "Wrong"
        border_color = "#22c55e" if is_correct else "#ef4444"
        text_color = "#86efac" if is_correct else "#fca5a5"
        background_color = (
            "rgba(34, 197, 94, 0.12)"
            if is_correct
            else "rgba(239, 68, 68, 0.12)"
        )
        return mo.Html(
            f"""<div style="
                display: inline-flex;
                align-items: center;
                height: 32px;
                box-sizing: border-box;
                padding: 0 0.75rem;
                border: 1px solid {border_color};
                border-radius: 6px;
                background: {background_color};
                color: {text_color};
                font-weight: 600;
                line-height: 1;
            ">{label}</div>"""
        )

    return (check_attenuation_code,)


@app.cell(hide_code=True)
def attenuation_code_result(
    attenuation_code,
    attenuation_code_check,
    check_attenuation_code,
    mo,
):
    if attenuation_code_check.value:
        attenuation_code_result = check_attenuation_code(
            attenuation_code.value
        )
    else:
        attenuation_code_result = mo.md("")

    mo.vstack(
        [
            mo.md(r"""
    ## Problem #2 - 2-way attenuation

    For the C-band example above, the one-way attenuation is $0.20\ \mathrm{dB/km}$ and the rain-filled path is 20 km. Complete the last line to calculate the two-way loss in dB.

    You only need to change `None`.
    """),
            attenuation_code,
            mo.hstack(
                [attenuation_code_check, attenuation_code_result],
                justify="start",
                align="center",
                gap=1,
            ),
        ],
        gap=1,
    )
    return


@app.cell(hide_code=True)
def mie_plot_helpers(ACCENT, BACKGROUND, BLUE, INK, MUTED, np):
    def mie_backscatter_efficiency(
        relative_refractive_index,
        size_parameter,
    ):
        maximum_order = int(
            size_parameter + 4 * size_parameter ** (1 / 3) + 10
        )
        internal_size_parameter = relative_refractive_index * size_parameter
        recurrence_order = int(
            max(maximum_order, abs(internal_size_parameter)) + 16
        )
        logarithmic_derivative = np.zeros(
            recurrence_order + 1,
            dtype=complex,
        )
        for order in range(recurrence_order, 0, -1):
            logarithmic_derivative[order - 1] = (
                order / internal_size_parameter
                - 1
                / (
                    logarithmic_derivative[order]
                    + order / internal_size_parameter
                )
            )

        psi_previous = np.cos(size_parameter)
        chi_previous = -np.sin(size_parameter)
        psi_current = np.sin(size_parameter)
        chi_current = np.cos(size_parameter)
        backscatter_sum = 0j

        for order in range(1, maximum_order + 1):
            psi_next = (
                2 * order - 1
            ) / size_parameter * psi_current - psi_previous
            chi_next = (
                2 * order - 1
            ) / size_parameter * chi_current - chi_previous
            xi_next = psi_next - 1j * chi_next
            xi_current = psi_current - 1j * chi_current
            derivative = logarithmic_derivative[order]

            electric_coefficient = (
                (
                    derivative / relative_refractive_index
                    + order / size_parameter
                )
                * psi_next
                - psi_current
            ) / (
                (
                    derivative / relative_refractive_index
                    + order / size_parameter
                )
                * xi_next
                - xi_current
            )
            magnetic_coefficient = (
                (
                    derivative * relative_refractive_index
                    + order / size_parameter
                )
                * psi_next
                - psi_current
            ) / (
                (
                    derivative * relative_refractive_index
                    + order / size_parameter
                )
                * xi_next
                - xi_current
            )
            backscatter_sum += (
                (2 * order + 1)
                * (-1) ** order
                * (electric_coefficient - magnetic_coefficient)
            )
            psi_previous, psi_current = psi_current, psi_next
            chi_previous, chi_current = chi_current, chi_next

        return abs(backscatter_sum) ** 2 / size_parameter**2

    def add_real_backscatter_to_axis(
        axis,
        size_parameter_values,
    ):
        for line in list(axis.lines):
            if line.get_gid() in {
                "rayleigh_reference",
                "mie_reference",
                "lambda_tenth_reference",
            }:
                line.remove()

        water_relative_permittivity = 80 - 17j
        water_dielectric_factor = (water_relative_permittivity - 1) / (
            water_relative_permittivity + 2
        )
        normalized_rayleigh_rcs = (
            4 * abs(water_dielectric_factor) ** 2 * size_parameter_values**4
        )
        water_refractive_index = np.sqrt(water_relative_permittivity)
        mie_efficiency = np.array(
            [
                mie_backscatter_efficiency(
                    water_refractive_index,
                    size_parameter,
                )
                for size_parameter in size_parameter_values
            ]
        )
        normalized_mie_rcs = mie_efficiency

        rayleigh_line = axis.plot(
            size_parameter_values,
            normalized_rayleigh_rcs,
            color=BLUE,
            linewidth=2.5,
            label="Correct Rayleigh Reference",
        )[0]
        rayleigh_line.set_gid("rayleigh_reference")
        mie_line = axis.plot(
            size_parameter_values,
            normalized_mie_rcs,
            color=ACCENT,
            linewidth=2.5,
            label="Mie: liquid water",
        )[0]
        mie_line.set_gid("mie_reference")
        lambda_tenth_line = axis.axvline(
            np.pi / 10,
            color=INK,
            linestyle="--",
            linewidth=1.2,
            alpha=0.8,
            label=r"$D=\lambda/10$",
        )
        lambda_tenth_line.set_gid("lambda_tenth_reference")

        axis.set(
            title="Where the Rayleigh approximation breaks down",
            xlabel=r"Size parameter $k_0a$",
            ylabel=r"$Q_{\rm back}=\sigma_{\rm back}/(\pi a^2)$",
            xlim=(size_parameter_values[0], size_parameter_values[-1]),
            xscale="log",
            yscale="log",
        )
        axis.grid(color=MUTED, alpha=0.2, linewidth=0.8)
        axis.tick_params(colors=INK)
        axis.xaxis.label.set_color(INK)
        axis.yaxis.label.set_color(INK)
        axis.title.set_color(INK)
        for spine in axis.spines.values():
            spine.set_color(MUTED)
            spine.set_alpha(0.35)
        axis.legend(frameon=False, labelcolor=INK)
        axis.figure.patch.set_facecolor(BACKGROUND)
        axis.set_facecolor(BACKGROUND)
        axis.figure.tight_layout(pad=0.6)
        return axis.figure

    return (add_real_backscatter_to_axis,)


@app.cell(hide_code=True)
def mie_plot_prompt(mo):
    mo.md(r"""
    ## Problem 3: Plot where Rayleigh breaks down

    Here, normalized RCS means the backscatter cross section divided by the geometric cross section:

    \[
    Q_{\rm back}=\frac{\sigma_{\rm back}}{\pi a^2}.
    \]

    Rayleigh gives us $\sigma_{\rm back}\propto D^6$, while $\pi a^2\propto D^2$. Dividing the two leaves $Q_{\rm back}\propto D^4$, or $(k_0a)^4$ for a fixed wavelength.

    Use the $k_0a$ values and dielectric factor in the next cell to plot the Rayleigh result. Make the plot however you want. The button below only assumes that your axes object is called `axis` and your x-axis is called `k0a`.

    Hint:
    \[
    \Large \sigma_{\text{back}} = \frac{\pi^5}{\lambda^4} |K|^2 D^6
    \]
    """)
    return


@app.cell
def mie_plot_student(np):
    import matplotlib.pyplot as plt

    k0a = np.geomspace(0.03, 20, 500)  # size parameter
    eps_r_water = 80 - 17j  # water's relative permittivity
    K_water = (eps_r_water - 1) / (
        eps_r_water + 2
    )  # water dielectric constant
    figure, axis = plt.subplots(figsize=(9, 4))

    # Calculate Q_back = sigma_back / (pi * a**2) using Rayleigh

    # Plot your result against k0a
    axis.set(
        xlabel=r"Size parameter $k_0a$",
        ylabel=r"Normalized RCS $\sigma_{\rm back}/(\pi a^2)$",
    )
    return axis, figure, k0a


@app.cell(hide_code=True)
def mie_plot_button(mo):
    add_real_backscatter_plot = mo.ui.run_button(
        label="Add real backscatter plot",
        kind="success",
    )
    add_real_backscatter_plot
    return (add_real_backscatter_plot,)


@app.cell(hide_code=True)
def mie_plot_display(
    add_real_backscatter_plot,
    add_real_backscatter_to_axis,
    axis,
    figure,
    k0a,
):
    if add_real_backscatter_plot.value:
        real_backscatter_figure = add_real_backscatter_to_axis(
            axis,
            k0a,
        )
    else:
        real_backscatter_figure = figure

    real_backscatter_figure
    return


if __name__ == "__main__":
    app.run()
