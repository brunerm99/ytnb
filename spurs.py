# /// script
# requires-python = ">=3.12"
# dependencies = [
#     "marimo",
#     "numpy",
#     "plotly",
# ]
# ///

import marimo

__generated_with = "0.26.1"
app = marimo.App(width="medium")


@app.cell(hide_code=True)
def _(mo):
    mo.md(r"""
    # Amplifier Spurs and Intermodulation Distortion

    Provided as supplemental material for [Marshall Bruner](https://tinyurl.com/marshall-bruner-yt)'s animated video on the [amplifier linearity](https://tinyurl.com/spurs-video).

    * [Website (MarshallBruner.com)](https://marshallbruner.com)
    * [GitHub](https://tinyurl.com/github-nb)
    * [YouTube](https://tinyurl.com/marshall-bruner-yt-nb)

    > Note that this is a marimo notebook (not Google Colab), so we have some extra features! The whole thing runs in your browser, so there's nothing to install and no server running the code. You can edit any cell and run it right here. Use the "App mode" button in the bottom right to hide the code and just see the notebook. When you switch back to edit mode, use the play button at the top to run everything.

    Putting amplifiers in an RF circuit isn't as simple as just choosing the best part; you have to consider how it will fit in with the rest of the components. One of the most important things to consider is the linearity of each amplifier and how they affect one another's linearity.

    I'm excited to announce that this video is a collaboration with Mini-Circuits! They make really awesome components that I've personally used many times in the past, so I'm really happy to be partnering with them.

    Some additional resources:
    - OP1dB and Psat Video - Marshall Bruner (video) - https://youtu.be/JBsucv4GKy8
    - Stepped Frequency Measurement Improve IM Testing - Mini-Circuits (article) - https://tinyurl.com/im-testing-minicircuits
    - Two-tone amplifier-linearity demonstration - Mini-Circuits (article) - https://tinyurl.com/two-tone-minicircuits
    - pHEMT tech - Mini-circuits (article) - https://tinyurl.com/phemt-minicircuits
    - Fundamentals of Microelectronics (great book covering transistor physics) - Razavi (book, ch. 6) - https://tinyurl.com/razavi-microelectronics
    - Noise, Image and Spur Suppression for Spectrum Analysis - Keysight (article) - https://tinyurl.com/spur-suppression-keysight
    - Class A power amplifiers -  Rodwell, UCSB (slides) - https://tinyurl.com/class-a-pa-rodwell

    <img src="https://notebooks.marshallbruner.com/public/spurs_thumbnail.png"
         alt="Spurs Thumbnail"
         style="width: 100%; max-width: 640px; border-radius: 8px; display: block; margin: 1.5rem auto 0;" />
    """)


@app.cell
def _():
    import io
    import urllib.request

    import marimo as mo
    import numpy as np
    import plotly.graph_objects as go
    import plotly.io as pio
    from plotly.subplots import make_subplots

    return go, io, make_subplots, mo, np, pio, urllib


@app.cell(hide_code=True)
def _(go, mo, np, pio, urllib):
    pio.templates.default = "plotly_white"

    BLUE = "#58C4DD"
    ORANGE = "#FF862F"
    GREEN = "#5FB760"
    RED = "#E45B52"
    PURPLE = "#9D7AD1"
    GRAY = "#999999"
    LIGHT_GRAY = "#DDDDDD"
    DARK_GRAY = "#444444"

    def compact(values):
        return np.round(np.asarray(values, dtype=float), 4).tolist()

    def to_db(amplitude):
        return 20 * np.log10(np.maximum(amplitude, 1e-12))

    def style(figure, height=440):
        figure.update_layout(
            height=height,
            margin=dict(l=65, r=25, t=75, b=55),
            legend=dict(
                orientation="h", x=1, xanchor="right", y=1.09, yanchor="bottom"
            ),
            hoverlabel=dict(namelength=-1),
        )
        figure.update_xaxes(
            showgrid=False, zeroline=False, showline=True, linecolor=LIGHT_GRAY
        )
        figure.update_yaxes(
            gridcolor="#EEEEEE",
            zeroline=False,
            showline=True,
            linecolor=LIGHT_GRAY,
        )
        return figure

    def add_slider(figure, traces, steps, prefix, start):
        """Add one plotly slider that redraws `traces` in the browser.

        `steps` is a list of (label, data) pairs, where `data` holds one dict
        of new values per trace in `traces`.
        """
        redraw = dict(
            mode="immediate",
            frame=dict(duration=0, redraw=False),
            transition=dict(duration=0),
        )
        start = min(max(start, 0), len(steps) - 1)
        for index, values in zip(traces, steps[start][1]):
            figure.data[index].update(values)
        figure.update_layout(
            sliders=[
                dict(
                    active=start,
                    steps=[
                        dict(
                            label=label,
                            method="animate",
                            args=[[dict(data=data, traces=traces)], redraw],
                        )
                        for label, data in steps
                    ],
                    x=0,
                    len=1,
                    y=0,
                    yanchor="top",
                    pad=dict(t=60, b=5),
                    currentvalue=dict(
                        prefix=prefix, font=dict(size=14, color=DARK_GRAY)
                    ),
                    transition=dict(duration=0),
                    ticklen=0,
                    minorticklen=0,
                    font=dict(size=1, color="rgba(0,0,0,0)"),
                )
            ],
            margin_b=125,
        )
        return figure

    def stem_trace(count, color, name=None, text=None):
        """An empty stem plot with `count` stems; fill it with `stems(...)`."""
        return go.Scatter(
            mode="lines+markers",
            line=dict(color=color, width=2),
            marker=dict(color=color, size=[0, 8, 0] * count, opacity=1),
            name=name,
            showlegend=name is not None,
            text=None
            if text is None
            else [t for label in text for t in (None, label, None)],
            hoverinfo=["skip", "y+text" if text is not None else "y", "skip"]
            * count,
        )

    def stems(positions, levels, floor):
        """Stem coordinates; a stem below the floor is left out."""
        x, y = [], []
        for position, level in zip(positions, levels):
            shown = float(level) >= floor
            x += [float(position), float(position), None]
            y += [
                floor if shown else None,
                round(float(level), 2) if shown else None,
                None,
            ]
        return dict(x=x, y=y)

    def show(figure):
        return mo.ui.plotly(
            figure, config=dict(displayModeBar=False, responsive=True)
        )

    def read_public(name):
        """Text of a file in public/, from disk or over HTTP in the browser."""
        location = str(mo.notebook_location() / "public" / name)
        if location.startswith("http"):
            return urllib.request.urlopen(location).read().decode()
        with open(location) as file:
            return file.read()

    def solve(function, low, high):
        """Root of an increasing function between two limits, by bisection."""
        if function(low) > 0 or function(high) < 0:
            raise ValueError("no solution between the limits")
        for _ in range(60):
            middle = (low + high) / 2
            if function(middle) > 0:
                high = middle
            else:
                low = middle
        return (low + high) / 2

    def root_raised_cosine(rolloff, samples_per_symbol, span_symbols=16):
        """Root-raised-cosine pulse, unit energy, tapered to cut sidelobes."""
        t = (
            np.arange(
                -span_symbols * samples_per_symbol,
                span_symbols * samples_per_symbol + 1,
            )
            / samples_per_symbol
        )
        with np.errstate(divide="ignore", invalid="ignore"):
            pulse = (
                np.sin(np.pi * t * (1 - rolloff))
                + 4 * rolloff * t * np.cos(np.pi * t * (1 + rolloff))
            ) / (np.pi * t * (1 - (4 * rolloff * t) ** 2))
        pulse[t == 0] = 1 - rolloff + 4 * rolloff / np.pi
        pulse[np.isclose(np.abs(t), 1 / (4 * rolloff))] = (
            rolloff
            / np.sqrt(2)
            * (
                (1 + 2 / np.pi) * np.sin(np.pi / (4 * rolloff))
                + (1 - 2 / np.pi) * np.cos(np.pi / (4 * rolloff))
            )
        )
        pulse *= np.kaiser(pulse.size, 3)
        return pulse / np.sqrt(np.sum(pulse**2))

    return (
        BLUE,
        DARK_GRAY,
        GRAY,
        GREEN,
        LIGHT_GRAY,
        ORANGE,
        PURPLE,
        RED,
        add_slider,
        compact,
        read_public,
        root_raised_cosine,
        show,
        solve,
        stem_trace,
        stems,
        style,
        to_db,
    )


@app.cell(hide_code=True)
def _(mo):
    mo.md(r"""
    ## The transistor
    """)


@app.cell
def _(np):
    v_threshold = 0.5  # V, gate voltage where the channel forms
    v_gate_bias = 1.5  # V
    v_supply = 5.0  # V, V_DD
    r_load = 3.0  # ohms

    def drain_current(v_gs, v_ds):
        """Drain current (A) of the example FET."""
        overdrive = np.maximum(v_gs - v_threshold, 0)
        return overdrive**2 * (1 + 0.015 * v_ds) * np.tanh(v_ds / 2.5)

    bias_current = drain_current(v_gate_bias, v_supply)
    return bias_current, drain_current, r_load, v_gate_bias, v_supply


@app.cell
def _(bias_current, drain_current, np, r_load, v_supply):
    def drain_voltage(v_gs):
        """V_DS where the FET's current meets the load line, by bisection.

        Only the RF part of the drain current flows through the load, so
        V_DS = V_DD - R_L * (I_D - I_bias).
        """
        v_gs = np.asarray(v_gs, dtype=float)
        highest = (
            v_supply + r_load * bias_current
        )  # V_DS when no current flows
        low, high = np.zeros_like(v_gs), np.full_like(v_gs, highest)
        for _ in range(40):
            middle = (low + high) / 2
            load_line = v_supply - r_load * (
                drain_current(v_gs, middle) - bias_current
            )
            too_high = middle > load_line
            high = np.where(too_high, middle, high)
            low = np.where(too_high, low, middle)
        return (low + high) / 2

    def transfer_curve(v_gs):
        """Drain current as the gate moves with the drain on the load line."""
        return drain_current(v_gs, drain_voltage(v_gs))

    return drain_voltage, transfer_curve


@app.cell(hide_code=True)
def _(
    DARK_GRAY,
    LIGHT_GRAY,
    ORANGE,
    add_slider,
    compact,
    drain_current,
    drain_voltage,
    go,
    make_subplots,
    np,
    show,
    style,
    transfer_curve,
    v_gate_bias,
):
    def drain_curves_figure():
        v_ds = np.linspace(0, 9, 181)
        gate_sweep = np.linspace(v_gate_bias - 1.1, v_gate_bias + 1.1, 221)
        load_voltage = drain_voltage(gate_sweep)

        figure = make_subplots(
            rows=1,
            cols=2,
            shared_yaxes=True,
            horizontal_spacing=0.06,
            subplot_titles=("Drain curves", "Transfer curve"),
        )
        for v_gs in np.arange(0.8, 2.61, 0.3):
            figure.add_trace(
                go.Scatter(
                    x=v_ds,
                    y=drain_current(v_gs, v_ds),
                    mode="lines",
                    line=dict(color=LIGHT_GRAY, width=1.5),
                    hoverinfo="skip",
                    showlegend=False,
                ),
                row=1,
                col=1,
            )
        figure.add_trace(
            go.Scatter(
                x=load_voltage,
                y=drain_current(gate_sweep, load_voltage),
                mode="lines",
                line=dict(color=DARK_GRAY, width=2, dash="dash"),
                name="Load line",
                hoverinfo="skip",
            ),
            row=1,
            col=1,
        )
        figure.add_trace(
            go.Scatter(
                x=gate_sweep,
                y=transfer_curve(gate_sweep),
                mode="lines",
                line=dict(color=DARK_GRAY, width=2),
                hoverinfo="skip",
                showlegend=False,
            ),
            row=1,
            col=2,
        )

        first = len(figure.data)
        figure.add_trace(
            go.Scatter(
                x=v_ds,
                mode="lines",
                line=dict(color=ORANGE, width=3),
                name="Selected V<sub>GS</sub>",
                hoverinfo="skip",
            ),
            row=1,
            col=1,
        )
        for col in (1, 2):
            figure.add_trace(
                go.Scatter(
                    mode="markers",
                    marker=dict(color=ORANGE, size=12),
                    hoverinfo="skip",
                    showlegend=False,
                ),
                row=1,
                col=col,
            )

        def step(v_gs):
            voltage = float(drain_voltage(v_gs))
            current = round(float(drain_current(v_gs, voltage)), 4)
            data = [
                dict(y=compact(drain_current(v_gs, v_ds))),
                dict(x=[round(voltage, 4)], y=[current]),
                dict(x=[round(float(v_gs), 4)], y=[current]),
            ]
            return f"{v_gs:.2f} V", data

        style(figure)
        figure.update_xaxes(
            title_text="V<sub>DS</sub> (V)", range=[0, 9], row=1, col=1
        )
        figure.update_xaxes(
            title_text="V<sub>GS</sub> (V)",
            range=[v_gate_bias - 1.2, v_gate_bias + 1.2],
            row=1,
            col=2,
        )
        figure.update_yaxes(range=[-0.1, 2.7])
        figure.update_yaxes(title_text="I<sub>D</sub> (A)", row=1, col=1)
        gate_values = np.arange(v_gate_bias - 1.1, v_gate_bias + 1.101, 0.02)
        return add_slider(
            figure,
            [first, first + 1, first + 2],
            [step(v_gs) for v_gs in gate_values],
            "V<sub>GS</sub>: ",
            start=len(gate_values) // 2,
        )

    show(drain_curves_figure())


@app.cell(hide_code=True)
def _(
    BLUE,
    DARK_GRAY,
    ORANGE,
    bias_current,
    drain_current,
    drain_voltage,
    go,
    np,
    show,
    style,
    transfer_curve,
    v_gate_bias,
    v_supply,
):
    def surface_figure():
        v_gs = np.linspace(v_gate_bias - 1.1, v_gate_bias + 1.1, 45)
        v_ds = np.linspace(0, 9, 46)
        gate_sweep = np.linspace(v_gate_bias - 1.1, v_gate_bias + 1.1, 121)

        figure = go.Figure()
        figure.add_trace(
            go.Surface(
                x=v_gs,
                y=v_ds,
                z=drain_current(v_gs[None, :], v_ds[:, None]),
                colorscale=[[0, "#EDF8FB"], [1, BLUE]],
                showscale=False,
                opacity=0.85,
                hoverinfo="skip",
                contours=dict(
                    x=dict(highlight=False),
                    y=dict(highlight=False),
                    z=dict(highlight=False),
                ),
            )
        )
        figure.add_trace(
            go.Scatter3d(
                x=gate_sweep,
                y=drain_voltage(gate_sweep),
                z=transfer_curve(gate_sweep),
                mode="lines",
                line=dict(color=ORANGE, width=8),
                name="Load line",
                hoverinfo="skip",
            )
        )
        figure.add_trace(
            go.Scatter3d(
                x=[v_gate_bias],
                y=[v_supply],
                z=[bias_current],
                mode="markers",
                marker=dict(color=DARK_GRAY, size=6),
                name="Bias point",
                hoverinfo="skip",
            )
        )
        figure.update_layout(
            title_text="Drain current surface",
            scene=dict(
                xaxis_title="V<sub>GS</sub> (V)",
                yaxis_title="V<sub>DS</sub> (V)",
                zaxis_title="I<sub>D</sub> (A)",
                camera=dict(
                    eye=dict(x=-1.35, y=-1.55, z=0.8),
                    center=dict(x=0, y=0, z=-0.12),
                ),
                aspectratio=dict(x=1, y=1.2, z=0.75),
            ),
        )
        style(figure, height=520)
        figure.update_layout(margin=dict(l=0, r=0, t=75, b=0))
        return figure

    show(surface_figure())


@app.cell(hide_code=True)
def _(mo):
    mo.md(r"""
    ## The transfer curve

    > Note how the output spectrum plot's y-axis is **dBc**; that is dB relative to the carrier (our signal of interest).
    """)


@app.cell
def _(np):
    cycle = 2 * np.pi * np.arange(64) / 64  # phase over one RF cycle

    def harmonic_levels(waveform, count=5):
        """Amplitude of the first harmonics in one cycle of a waveform."""
        return np.abs(np.fft.rfft(waveform))[1 : count + 1] / (
            waveform.size / 2
        )

    return cycle, harmonic_levels


@app.cell(hide_code=True)
def _(
    BLUE,
    DARK_GRAY,
    GRAY,
    ORANGE,
    add_slider,
    bias_current,
    compact,
    cycle,
    go,
    harmonic_levels,
    make_subplots,
    np,
    show,
    stem_trace,
    stems,
    style,
    to_db,
    transfer_curve,
    v_gate_bias,
):
    def distortion_figure():
        gate_sweep = np.linspace(v_gate_bias - 1.1, v_gate_bias + 1.1, 441)
        curve = transfer_curve(gate_sweep)
        time = np.linspace(0, 2, 161)
        harmonics = np.arange(1, 7)
        slope = (
            transfer_curve(v_gate_bias + 1e-3)
            - transfer_curve(v_gate_bias - 1e-3)
        ) / 2e-3

        def current(v_gs):
            return np.interp(v_gs, gate_sweep, curve)

        figure = make_subplots(
            rows=2,
            cols=2,
            row_heights=[0.58, 0.42],
            horizontal_spacing=0.1,
            vertical_spacing=0.2,
            subplot_titles=(
                "Transfer curve",
                "Output current",
                "Input voltage",
                "Output spectrum",
            ),
        )
        figure.add_trace(
            go.Scatter(
                x=gate_sweep,
                y=curve,
                mode="lines",
                line=dict(color=DARK_GRAY, width=2),
                hoverinfo="skip",
                showlegend=False,
            ),
            row=1,
            col=1,
        )

        first = len(figure.data)
        figure.add_trace(
            go.Scatter(
                mode="lines",
                line=dict(color=ORANGE, width=5),
                hoverinfo="skip",
                showlegend=False,
            ),
            row=1,
            col=1,
        )
        figure.add_trace(
            go.Scatter(
                x=time,
                mode="lines",
                line=dict(color=GRAY, width=2, dash="dash"),
                name="Linear",
                legendrank=3,
                hoverinfo="skip",
            ),
            row=1,
            col=2,
        )
        figure.add_trace(
            go.Scatter(
                x=time,
                mode="lines",
                line=dict(color=ORANGE, width=3),
                name="Output",
                legendrank=2,
                hoverinfo="skip",
            ),
            row=1,
            col=2,
        )
        figure.add_trace(
            go.Scatter(
                y=time,
                mode="lines",
                line=dict(color=BLUE, width=3),
                name="Input",
                legendrank=1,
                hoverinfo="skip",
            ),
            row=2,
            col=1,
        )
        figure.add_trace(stem_trace(len(harmonics), ORANGE), row=2, col=2)

        def step(amplitude):
            swing = np.linspace(
                v_gate_bias - amplitude, v_gate_bias + amplitude, 41
            )
            rf = amplitude * np.cos(2 * np.pi * time)
            level = harmonic_levels(
                transfer_curve(v_gate_bias + amplitude * np.cos(cycle)),
                count=6,
            )
            dbc = to_db(level / level[0])
            data = [
                dict(x=compact(swing), y=compact(current(swing))),
                dict(y=compact(bias_current + slope * rf)),
                dict(y=compact(current(v_gate_bias + rf))),
                dict(x=compact(v_gate_bias + rf)),
                stems(harmonics, dbc, -80),
            ]
            return f"{amplitude:.2f} V", data

        style(figure, height=680)
        gate_range = [v_gate_bias - 1.2, v_gate_bias + 1.2]
        figure.update_xaxes(range=gate_range, row=1, col=1)
        figure.update_yaxes(
            title_text="I<sub>D</sub> (A)", range=[-0.3, 2.8], row=1, col=1
        )
        figure.update_xaxes(
            title_text="Time (cycles)", range=[0, 2], row=1, col=2
        )
        figure.update_yaxes(range=[-0.3, 2.8], row=1, col=2)
        figure.update_xaxes(
            title_text="V<sub>GS</sub> (V)", range=gate_range, row=2, col=1
        )
        figure.update_yaxes(
            title_text="Time (cycles)", range=[2, 0], row=2, col=1
        )
        figure.update_xaxes(
            title_text="Harmonic", range=[0.4, 6.6], dtick=1, row=2, col=2
        )
        figure.update_yaxes(
            title_text="Level (dBc)", range=[-80, 5], row=2, col=2
        )
        amplitudes = np.arange(0.05, 1.101, 0.025)
        return add_slider(
            figure,
            list(range(first, first + 5)),
            [step(amplitude) for amplitude in amplitudes],
            "RF amplitude: ",
            start=22,
        )

    show(distortion_figure())


@app.cell(hide_code=True)
def _(mo):
    mo.md(r"""
    ## Power series
    """)


@app.cell
def _(np, transfer_curve, v_gate_bias):
    fit_span = 0.6  # V of gate swing either side of the bias point
    series_order = 5

    def fit_series(order):
        """Least-squares power series in x = V_GS - V_bias over the fit span.

        Returns the coefficients a_0..a_order.
        """
        x = np.linspace(-fit_span, fit_span, 401)
        fit = np.polynomial.Polynomial.fit(
            x, transfer_curve(v_gate_bias + x), order
        )
        return fit.convert().coef

    series_coefficients = fit_series(series_order)

    def series_current(x):
        """Drain current from the power series, with x = V_GS - V_bias."""
        return np.polynomial.polynomial.polyval(x, series_coefficients)

    return (
        fit_series,
        fit_span,
        series_coefficients,
        series_current,
        series_order,
    )


@app.cell(hide_code=True)
def _(mo, series_coefficients, series_order):
    mo.md(
        "| "
        + " | ".join(f"$a_{{{n}}}$" for n in range(series_order + 1))
        + " |\n|"
        + "---|" * (series_order + 1)
        + "\n| "
        + " | ".join(f"{a:.3f}" for a in series_coefficients)
        + " |"
    )


@app.cell(hide_code=True)
def _(
    DARK_GRAY,
    ORANGE,
    add_slider,
    bias_current,
    compact,
    fit_series,
    fit_span,
    go,
    np,
    series_order,
    show,
    style,
    transfer_curve,
    v_gate_bias,
):
    def series_figure():
        x = np.linspace(-fit_span, fit_span, 121)
        gate_sweep = np.linspace(v_gate_bias - 1.1, v_gate_bias + 1.1, 221)

        figure = go.Figure()
        figure.add_trace(
            go.Scatter(
                x=gate_sweep,
                y=transfer_curve(gate_sweep),
                mode="lines",
                line=dict(color=DARK_GRAY, width=2),
                name="Curve",
                hoverinfo="skip",
            )
        )
        figure.add_trace(
            go.Scatter(
                x=v_gate_bias + x,
                mode="lines",
                line=dict(color=ORANGE, width=3),
                name="Series",
                hoverinfo="skip",
            )
        )
        figure.add_trace(
            go.Scatter(
                x=[v_gate_bias],
                y=[bias_current],
                mode="markers",
                marker=dict(color=DARK_GRAY, size=10),
                name="Bias point",
                hoverinfo="skip",
            )
        )

        def step(order):
            fit = np.polynomial.polynomial.polyval(x, fit_series(order))
            return str(order), [dict(y=compact(fit))]

        style(figure)
        figure.update_layout(title_text="Power series fit")
        figure.update_xaxes(
            title_text="V<sub>GS</sub> (V)",
            range=[v_gate_bias - 1.2, v_gate_bias + 1.2],
        )
        figure.update_yaxes(title_text="I<sub>D</sub> (A)", range=[-0.3, 2.8])
        return add_slider(
            figure,
            [1],
            [step(order) for order in range(max(10, series_order + 1))],
            "Highest power: ",
            start=series_order,
        )

    show(series_figure())


@app.cell(hide_code=True)
def _(mo):
    mo.md(r"""
    ## One tone: harmonics
    """)


@app.cell
def _(cycle, harmonic_levels, np, series_current):
    def series_harmonics(amplitude):
        """Harmonic amplitudes (A) of I_D when x = amplitude * cos(wt)."""
        return harmonic_levels(series_current(amplitude * np.cos(cycle)))

    return (series_harmonics,)


@app.cell(hide_code=True)
def _(
    DARK_GRAY,
    GRAY,
    GREEN,
    ORANGE,
    RED,
    add_slider,
    fit_span,
    go,
    make_subplots,
    np,
    series_harmonics,
    show,
    stem_trace,
    stems,
    style,
    to_db,
):
    def harmonics_figure():
        highest_db = np.floor(20 * np.log10(fit_span))
        drive_db = np.arange(-30, highest_db + 0.01, 0.5)
        level_db = np.array(
            [to_db(series_harmonics(10 ** (drive / 20))) for drive in drive_db]
        )
        colors = (ORANGE, GREEN, RED)
        names = ("f", "2f", "3f")

        figure = make_subplots(
            rows=1,
            cols=2,
            horizontal_spacing=0.12,
            subplot_titles=("Output spectrum", "Harmonic growth"),
        )
        for index in range(3):
            figure.add_trace(
                go.Scatter(
                    x=drive_db,
                    y=level_db[0, index]
                    + (index + 1) * (drive_db - drive_db[0]),
                    mode="lines",
                    line=dict(color=GRAY, width=1.5, dash="dash"),
                    name="Ideal slope",
                    showlegend=index == 0,
                    hoverinfo="skip",
                ),
                row=1,
                col=2,
            )
        for index in range(3):
            figure.add_trace(
                go.Scatter(
                    x=drive_db,
                    y=level_db[:, index],
                    mode="lines",
                    line=dict(color=colors[index], width=3),
                    name=names[index],
                ),
                row=1,
                col=2,
            )

        first = len(figure.data)
        spectrum = stem_trace(5, DARK_GRAY)
        spectrum.marker.color = [
            color
            for harmonic in (*colors, GRAY, GRAY)
            for color in (harmonic, harmonic, harmonic)
        ]
        spectrum.marker.size = [0, 10, 0] * 5
        figure.add_trace(spectrum, row=1, col=1)
        figure.add_trace(
            go.Scatter(
                mode="markers",
                marker=dict(
                    color=colors, size=11, line=dict(color="white", width=1.5)
                ),
                hoverinfo="skip",
                showlegend=False,
            ),
            row=1,
            col=2,
        )

        def step(drive):
            amplitude = 10 ** (drive / 20)
            level = to_db(series_harmonics(amplitude))
            data = [
                stems(np.arange(1, 6), level, -110),
                dict(x=[float(drive)] * 3, y=np.round(level[:3], 2).tolist()),
            ]
            return f"{drive:.0f} dB ({amplitude:.2f} V)", data

        style(figure)
        figure.update_xaxes(
            title_text="Harmonic", range=[0.4, 5.6], dtick=1, row=1, col=1
        )
        figure.update_yaxes(
            title_text="Output level (dB)", range=[-110, 10], row=1, col=1
        )
        figure.update_xaxes(title_text="Input level (dB)", row=1, col=2)
        figure.update_yaxes(range=[-110, 10], row=1, col=2)
        drives = np.arange(-30, highest_db + 0.01, 1)
        return add_slider(
            figure,
            [first, first + 1],
            [step(drive) for drive in drives],
            "Input level: ",
            start=len(drives) - 6,
        )

    show(harmonics_figure())


@app.cell(hide_code=True)
def _(mo):
    mo.md(r"""
    ## Two tones: intermodulation
    """)


@app.cell
def _(np, series_current):
    # One FFT block holds 10 cycles of f1 and 11 cycles of f2, so f2 = 1.1 f1.
    first_tone_bin, second_tone_bin = 10, 11
    block_phase = 2 * np.pi * np.arange(512) / 512

    def two_tone(amplitude):
        """Two equal tones, each with the given peak amplitude (V)."""
        return amplitude * (
            np.cos(first_tone_bin * block_phase)
            + np.cos(second_tone_bin * block_phase)
        )

    def two_tone_output(amplitude):
        """Amplitude (A) of every frequency in I_D, one entry per FFT bin."""
        current = series_current(two_tone(amplitude))
        return np.abs(np.fft.rfft(current)) / (block_phase.size / 2)

    return first_tone_bin, second_tone_bin, two_tone_output


@app.cell(hide_code=True)
def _(
    BLUE,
    DARK_GRAY,
    GRAY,
    first_tone_bin,
    go,
    np,
    second_tone_bin,
    show,
    style,
):
    def two_tone_input_figure():
        ratio = second_tone_bin / first_tone_bin
        time = np.linspace(0, 2 / (ratio - 1), 1201)
        one_tone = np.round(np.cos(2 * np.pi * time), 3)
        total = np.round(one_tone + np.cos(2 * np.pi * ratio * time), 3)
        envelope = np.round(2 * np.abs(np.cos(np.pi * (ratio - 1) * time)), 3)

        figure = go.Figure()
        figure.add_trace(
            go.Scatter(
                x=time,
                y=total,
                mode="lines",
                line=dict(color=BLUE, width=2),
                name="Two tones",
            )
        )
        figure.add_trace(
            go.Scatter(
                x=time,
                y=one_tone,
                mode="lines",
                line=dict(color=GRAY, width=1.5),
                name="One tone",
            )
        )
        for sign in (1, -1):
            figure.add_trace(
                go.Scatter(
                    x=time,
                    y=sign * envelope,
                    mode="lines",
                    line=dict(color=DARK_GRAY, width=1.5, dash="dash"),
                    name="Envelope",
                    showlegend=sign == 1,
                    hoverinfo="skip",
                )
            )
        figure.update_layout(title_text="Two-tone input")
        figure.update_xaxes(title_text="Time (cycles of f<sub>1</sub>)")
        figure.update_yaxes(title_text="Voltage / tone amplitude")
        return style(figure, height=380)

    show(two_tone_input_figure())


@app.cell(hide_code=True)
def _(
    BLUE,
    GREEN,
    ORANGE,
    PURPLE,
    RED,
    add_slider,
    first_tone_bin,
    fit_span,
    go,
    np,
    second_tone_bin,
    show,
    stem_trace,
    stems,
    style,
    to_db,
    two_tone_output,
):
    def two_tone_figure():
        highest_bin = int(3.5 * first_tone_bin)
        colors = {1: ORANGE, 2: GREEN, 3: RED, 4: BLUE, 5: PURPLE}
        names = {1: "1st order", 2: "2nd", 3: "3rd", 4: "4th", 5: "5th"}

        def lowest_order_products():
            """Lowest-order m*f1 + n*f2 on each bin: {bin: (order, m, n)}."""
            found = {}
            for m in range(-5, 6):
                for n in range(-5, 6):
                    order = abs(m) + abs(n)
                    bin_index = m * first_tone_bin + n * second_tone_bin
                    if not 0 < order <= 5 or not 0 < bin_index <= highest_bin:
                        continue
                    if bin_index not in found or order < found[bin_index][0]:
                        found[bin_index] = (order, m, n)
            return found

        def label(m, n):
            terms = sorted(
                [(m, "f<sub>1</sub>"), (n, "f<sub>2</sub>")],
                key=lambda term: -term[0],
            )
            text = ""
            for count, name in terms:
                if count == 0:
                    continue
                sign = " - " if count < 0 else (" + " if text else "")
                text += (
                    sign + (str(abs(count)) if abs(count) > 1 else "") + name
                )
            return text

        products = lowest_order_products()
        groups = {
            order: np.array(
                sorted(b for b, (o, _, _) in products.items() if o == order),
                dtype=int,
            )
            for order in colors
        }
        groups = {order: bins for order, bins in groups.items() if bins.size}

        figure = go.Figure()
        for order, bins in groups.items():
            figure.add_trace(
                stem_trace(
                    len(bins),
                    colors[order],
                    name=names[order],
                    text=[label(*products[b][1:]) for b in bins],
                )
            )

        def step(drive):
            amplitude = 10 ** (drive / 20)
            level = to_db(two_tone_output(amplitude))
            data = [
                stems(bins / first_tone_bin, level[bins], -120)
                for bins in groups.values()
            ]
            return f"{drive:.0f} dB ({amplitude:.2f} V)", data

        style(figure)
        figure.update_layout(title_text="Two-tone output spectrum")
        figure.update_xaxes(
            title_text="Frequency / f<sub>1</sub>", range=[0, 3.6], dtick=0.5
        )
        figure.update_yaxes(title_text="Output level (dB)", range=[-120, 10])
        drives = np.arange(
            -36, np.floor(20 * np.log10(fit_span / 2)) + 0.01, 1
        )
        return add_slider(
            figure,
            list(range(len(groups))),
            [step(drive) for drive in drives],
            "Input level per tone: ",
            start=len(drives) - 6,
        )

    show(two_tone_figure())


@app.cell(hide_code=True)
def _(mo):
    mo.md(r"""
    ## Third-order intercept (OIP3)
    """)


@app.cell
def _(io, np, read_public):
    operating_frequency_mhz = 915

    pa_datasheet = np.genfromtxt(
        io.StringIO(read_public("ZHL-10M1G01W1_typical.csv")),
        delimiter=",",
        names=True,
    )
    pa_specs = {
        name: float(
            np.interp(
                operating_frequency_mhz,
                pa_datasheet["freq_mhz"],
                pa_datasheet[name],
            )
        )
        for name in ("gain_db", "p1db_dbm", "psat_dbm", "oip3_dbm")
    }
    {name: round(value, 2) for name, value in pa_specs.items()}
    return operating_frequency_mhz, pa_datasheet, pa_specs


@app.cell(hide_code=True)
def _(BLUE, ORANGE, RED, go, pa_datasheet, show, style):
    def datasheet_figure():
        figure = go.Figure()
        for column, name, color in (
            ("oip3_dbm", "OIP3 (dBm)", RED),
            ("gain_db", "Gain (dB)", BLUE),
            ("p1db_dbm", "P1dB (dBm)", ORANGE),
        ):
            figure.add_trace(
                go.Scatter(
                    x=pa_datasheet["freq_mhz"],
                    y=pa_datasheet[column],
                    mode="lines",
                    line=dict(color=color, width=3),
                    name=name,
                )
            )
        style(figure, height=380)
        figure.update_layout(title_text="ZHL-10M1G01W1+ typical data")
        figure.update_xaxes(title_text="Frequency (MHz)")
        figure.update_yaxes(range=[25, 50])
        return figure

    show(datasheet_figure())


@app.cell
def _(np, pa_specs, solve):
    def dbm_to_volts(power_dbm):
        """Peak voltage of a tone at this power in a 50 ohm system."""
        return np.sqrt(2 * 50 * 1e-3 * 10 ** (np.asarray(power_dbm) / 10))

    def volts_to_dbm(volts):
        return 10 * np.log10(np.maximum(volts, 1e-30) ** 2 / (2 * 50) / 1e-3)

    class Amplifier:
        """Memoryless amplifier model acting on a signal's complex envelope.

        A cubic term sets the third-order intercept, then a soft limiter sets
        the compression point.
        """

        def __init__(
            self, gain_db, p1db_dbm, oip3_dbm, psat_dbm=None, knee=4.5
        ):
            if p1db_dbm > oip3_dbm - 10.64:
                raise ValueError(
                    "this model needs P1dB 10.64 dB or more below OIP3"
                )
            self.gain = 10 ** (gain_db / 20)
            self.cubic = 1 / dbm_to_volts(oip3_dbm - gain_db) ** 2
            # At P1dB the gain is down 1 dB, so the input is 1 dB higher than
            # the small-signal gain alone would need.
            input_at_p1db = dbm_to_volts(p1db_dbm + 1 - gain_db)
            output_at_p1db = dbm_to_volts(p1db_dbm)
            if psat_dbm is None:
                self.knee = knee
                self.v_sat = solve(
                    lambda v_sat: (
                        self.limit(input_at_p1db, v_sat, knee) - output_at_p1db
                    ),
                    0.9 * output_at_p1db,
                    30 * output_at_p1db,
                )
            else:
                self.v_sat = dbm_to_volts(psat_dbm)
                self.knee = solve(
                    lambda knee: (
                        self.limit(input_at_p1db, self.v_sat, knee)
                        - output_at_p1db
                    ),
                    0.3,
                    60,
                )

        def limit(self, magnitude, v_sat, knee):
            """Output envelope magnitude for an input envelope magnitude."""
            # Past its peak the cubic alone would fold back, so hold it there.
            magnitude = np.minimum(magnitude, np.sqrt(1 / (3 * self.cubic)))
            core = self.gain * magnitude * (1 - self.cubic * magnitude**2)
            return core / (1 + (core / v_sat) ** (2 * knee)) ** (
                1 / (2 * knee)
            )

        def __call__(self, envelope):
            magnitude = np.abs(envelope)
            output = self.limit(magnitude, self.v_sat, self.knee)
            return output / np.maximum(magnitude, 1e-30) * envelope

    power_amp = Amplifier(**pa_specs)
    return Amplifier, dbm_to_volts, power_amp, volts_to_dbm


@app.cell
def _(dbm_to_volts, np, pa_specs, volts_to_dbm):
    envelope_phase = 2 * np.pi * np.arange(1024) / 1024

    def two_tone_envelope(tone_dbm):
        """Two equal tones as an envelope centred halfway between them."""
        return dbm_to_volts(tone_dbm) * 2 * np.cos(envelope_phase)

    def product_levels(envelope):
        """Power (dBm) of each tone, each IM3 product and each IM5 product."""
        spectrum = np.abs(np.fft.fft(envelope)) / envelope.size
        return volts_to_dbm(spectrum[[1, 3, 5]])

    def intercept_im3_dbm(tone_dbm):
        """IM3 level the intercept point predicts: 3 dB per dB of output."""
        return 3 * tone_dbm - 2 * pa_specs["oip3_dbm"]

    return intercept_im3_dbm, product_levels, two_tone_envelope


@app.cell(hide_code=True)
def _(
    DARK_GRAY,
    GRAY,
    ORANGE,
    PURPLE,
    RED,
    add_slider,
    go,
    intercept_im3_dbm,
    make_subplots,
    np,
    operating_frequency_mhz,
    pa_specs,
    power_amp,
    product_levels,
    show,
    stem_trace,
    stems,
    style,
    two_tone_envelope,
):
    def intercept_figure():
        gain, oip3 = pa_specs["gain_db"], pa_specs["oip3_dbm"]
        input_dbm = np.arange(-30, 5.01, 0.5)
        levels = np.array(
            [
                product_levels(power_amp(two_tone_envelope(p)))
                for p in input_dbm
            ]
        )
        ideal_input = np.array([-30, oip3 - gain + 4])
        frequencies = operating_frequency_mhz + np.arange(-2, 4)

        figure = make_subplots(
            rows=1,
            cols=2,
            horizontal_spacing=0.12,
            subplot_titles=("Output vs. input", "Output spectrum"),
        )
        for index, ideal in enumerate(
            (ideal_input + gain, intercept_im3_dbm(ideal_input + gain))
        ):
            figure.add_trace(
                go.Scatter(
                    x=ideal_input,
                    y=ideal,
                    mode="lines",
                    line=dict(color=GRAY, width=1.5, dash="dash"),
                    name="Ideal slope",
                    showlegend=index == 0,
                    hoverinfo="skip",
                ),
                row=1,
                col=1,
            )
        for index, name, color in ((0, "Tone", ORANGE), (1, "IM3", RED)):
            figure.add_trace(
                go.Scatter(
                    x=input_dbm,
                    y=levels[:, index],
                    mode="lines",
                    line=dict(color=color, width=3),
                    name=name,
                ),
                row=1,
                col=1,
            )
        figure.add_trace(
            go.Scatter(
                x=[oip3 - gain],
                y=[oip3],
                mode="markers",
                marker=dict(color=DARK_GRAY, size=11),
                name="OIP3",
            ),
            row=1,
            col=1,
        )

        first = len(figure.data)
        figure.add_trace(
            go.Scatter(
                mode="markers",
                marker=dict(
                    color=[ORANGE, RED],
                    size=11,
                    line=dict(color="white", width=1.5),
                ),
                hoverinfo="skip",
                showlegend=False,
            ),
            row=1,
            col=1,
        )
        figure.add_trace(stem_trace(2, ORANGE), row=1, col=2)
        figure.add_trace(stem_trace(2, RED), row=1, col=2)
        figure.add_trace(stem_trace(2, PURPLE, name="IM5"), row=1, col=2)

        def step(tone_in):
            tone, im3, im5 = product_levels(
                power_amp(two_tone_envelope(tone_in))
            )
            data = [
                dict(
                    x=[float(tone_in)] * 2, y=[round(tone, 2), round(im3, 2)]
                ),
                stems(frequencies[[2, 3]], [tone, tone], -80),
                stems(frequencies[[1, 4]], [im3, im3], -80),
                stems(frequencies[[0, 5]], [im5, im5], -80),
            ]
            label = (
                f"{tone_in:.0f} dBm in, {tone:.1f} dBm out, "
                f"IM3 {im3 - tone:.1f} dBc"
            )
            return label, data

        style(figure)
        figure.update_xaxes(
            title_text="Input per tone (dBm)", range=[-30, 16], row=1, col=1
        )
        figure.update_yaxes(
            title_text="Output per tone (dBm)",
            range=[-80, 60],
            dtick=20,
            row=1,
            col=1,
        )
        figure.update_xaxes(
            title_text="Frequency (MHz)",
            range=[frequencies[0] - 0.6, frequencies[-1] + 0.6],
            dtick=1,
            row=1,
            col=2,
        )
        figure.update_yaxes(range=[-80, 60], dtick=20, row=1, col=2)
        tone_inputs = np.arange(-30, 0.01, 1)
        return add_slider(
            figure,
            list(range(first, first + 4)),
            [step(tone_in) for tone_in in tone_inputs],
            "Per tone: ",
            start=21,
        )

    show(intercept_figure())


@app.cell(hide_code=True)
def _(mo):
    mo.md(r"""
    ## Transmit chain
    """)


@app.cell
def _(Amplifier, power_amp, two_tone_envelope):
    source_dbm = -16  # per tone

    # Datasheet typical values at 0.8 to 0.9 GHz, as used in the video.
    preamps = {
        "ZX60-3018G-S+": Amplifier(
            gain_db=21.83, p1db_dbm=12.75, oip3_dbm=25.67
        ),
        "ZX60-V63+": Amplifier(gain_db=21.1, p1db_dbm=18.6, oip3_dbm=33.3),
    }

    def chain(preamp, pad_db):
        """Envelope after the source, the preamp, the pad and the power amp."""
        source = two_tone_envelope(source_dbm)
        after_preamp = preamp(source)
        after_pad = after_preamp * 10 ** (-pad_db / 20)
        return source, after_preamp, after_pad, power_amp(after_pad)

    return chain, preamps


@app.cell(hide_code=True)
def _(mo, preamps):
    preamp_choice = mo.ui.dropdown(
        list(preamps), value="ZX60-3018G-S+", label="Preamp"
    )
    preamp_choice
    return (preamp_choice,)


@app.cell(hide_code=True)
def _(
    ORANGE,
    PURPLE,
    RED,
    add_slider,
    chain,
    go,
    make_subplots,
    np,
    operating_frequency_mhz,
    preamp_choice,
    preamps,
    product_levels,
    show,
    stem_trace,
    stems,
    style,
):
    def chain_figure(preamp):
        stages = ["Source", "Preamp", "Pad", "PA"]
        frequencies = operating_frequency_mhz + np.arange(-2, 4)

        figure = make_subplots(
            rows=1,
            cols=2,
            horizontal_spacing=0.12,
            subplot_titles=("Levels through the chain", "PA output spectrum"),
        )
        figure.add_trace(
            go.Scatter(
                x=stages,
                mode="lines+markers",
                line=dict(color=ORANGE, width=3),
                marker=dict(size=9),
                name="Tone",
            ),
            row=1,
            col=1,
        )
        figure.add_trace(
            go.Scatter(
                x=stages[1:],
                mode="lines+markers",
                line=dict(color=RED, width=3),
                marker=dict(size=9),
                name="IM3",
            ),
            row=1,
            col=1,
        )
        figure.add_trace(stem_trace(2, ORANGE), row=1, col=2)
        figure.add_trace(stem_trace(2, RED), row=1, col=2)
        figure.add_trace(stem_trace(2, PURPLE, name="IM5"), row=1, col=2)

        def step(pad_db):
            levels = np.array(
                [product_levels(stage) for stage in chain(preamp, pad_db)]
            )
            tone, im3, im5 = levels[-1]
            data = [
                dict(y=np.round(levels[:, 0], 2).tolist()),
                dict(y=np.round(levels[1:, 1], 2).tolist()),
                stems(frequencies[[2, 3]], [tone, tone], -80),
                stems(frequencies[[1, 4]], [im3, im3], -80),
                stems(frequencies[[0, 5]], [im5, im5], -80),
            ]
            label = (
                f"{pad_db:.0f} dB, {tone:.1f} dBm per tone, "
                f"IM3 {im3 - tone:.1f} dBc"
            )
            return label, data

        style(figure)
        figure.update_yaxes(
            title_text="Level (dBm)", range=[-80, 40], row=1, col=1
        )
        figure.update_xaxes(
            title_text="Frequency (MHz)",
            range=[frequencies[0] - 0.6, frequencies[-1] + 0.6],
            dtick=1,
            row=1,
            col=2,
        )
        figure.update_yaxes(range=[-80, 40], row=1, col=2)
        pads = np.arange(7, 30.01, 1)
        return add_slider(
            figure,
            list(range(5)),
            [step(pad_db) for pad_db in pads],
            "Pad: ",
            start=3,
        )

    show(chain_figure(preamps[preamp_choice.value]))


@app.cell(hide_code=True)
def _(mo):
    mo.md(r"""
    ## Filtering
    """)


@app.cell
def _(io, np, read_public):
    filter_data = np.loadtxt(
        io.StringIO(read_public("VLF-1000_25C.s2p")), comments=("!", "#")
    )
    filter_frequency_mhz = filter_data[:, 0]
    filter_s21_db = filter_data[:, 3]

    def filter_loss_db(frequency_mhz):
        return -np.interp(frequency_mhz, filter_frequency_mhz, filter_s21_db)

    return filter_frequency_mhz, filter_loss_db, filter_s21_db


@app.cell
def _(chain, filter_loss_db, operating_frequency_mhz, preamps, product_levels):
    # The amplifier model only covers frequencies near the carrier, so the
    # harmonic levels at the PA output are assumed.
    second_harmonic_dbc = -36
    third_harmonic_dbc = -40

    pa_output = chain(preamps["ZX60-V63+"], pad_db=15)[-1]
    output_tone_dbm, output_im3_dbm, _ = product_levels(pa_output)

    component_frequency_mhz = {
        "IM3": operating_frequency_mhz - 1,
        "Tones": operating_frequency_mhz,
        "2nd harmonic": 2 * operating_frequency_mhz,
        "3rd harmonic": 3 * operating_frequency_mhz,
    }
    before_filter_dbm = {
        "IM3": output_im3_dbm,
        "Tones": output_tone_dbm,
        "2nd harmonic": output_tone_dbm + second_harmonic_dbc,
        "3rd harmonic": output_tone_dbm + third_harmonic_dbc,
    }
    after_filter_dbm = {
        name: level - filter_loss_db(component_frequency_mhz[name])
        for name, level in before_filter_dbm.items()
    }
    return after_filter_dbm, before_filter_dbm, component_frequency_mhz


@app.cell(hide_code=True)
def _(
    BLUE,
    DARK_GRAY,
    GRAY,
    ORANGE,
    after_filter_dbm,
    before_filter_dbm,
    component_frequency_mhz,
    filter_frequency_mhz,
    filter_loss_db,
    filter_s21_db,
    go,
    make_subplots,
    np,
    show,
    style,
):
    def filter_figure():
        names = list(before_filter_dbm)
        marks = np.array(
            [component_frequency_mhz[name] for name in names if name != "IM3"]
        )
        floor = -80

        figure = make_subplots(
            rows=1,
            cols=2,
            horizontal_spacing=0.12,
            subplot_titles=("VLF-1000+ response", "Output levels"),
        )
        figure.add_trace(
            go.Scatter(
                x=filter_frequency_mhz,
                y=filter_s21_db,
                mode="lines",
                line=dict(color=BLUE, width=3),
                name="S21",
                showlegend=False,
            ),
            row=1,
            col=1,
        )
        figure.add_trace(
            go.Scatter(
                x=marks,
                y=-filter_loss_db(marks),
                mode="markers",
                marker=dict(color=DARK_GRAY, size=10),
                name="f, 2f, 3f",
                showlegend=False,
            ),
            row=1,
            col=1,
        )
        for levels, name, color in (
            (before_filter_dbm, "Before", GRAY),
            (after_filter_dbm, "After", ORANGE),
        ):
            values = np.array([levels[key] for key in names])
            figure.add_trace(
                go.Bar(
                    x=names,
                    y=np.maximum(values - floor, 0),
                    base=floor,
                    marker_color=color,
                    name=name,
                    customdata=np.round(values, 1),
                    hovertemplate="%{customdata} dBm",
                ),
                row=1,
                col=2,
            )
        style(figure)
        figure.update_layout(barmode="group", bargap=0.3)
        figure.update_xaxes(
            title_text="Frequency (MHz)", range=[0, 3500], row=1, col=1
        )
        figure.update_yaxes(
            title_text="S21 (dB)", range=[-70, 5], row=1, col=1
        )
        figure.update_yaxes(
            title_text="Level (dBm)", range=[floor, 40], row=1, col=2
        )
        return figure

    show(filter_figure())


@app.cell(hide_code=True)
def _(mo):
    mo.md(r"""
    ## A modulated signal
    """)


@app.cell
def _(np, root_raised_cosine):
    samples_per_symbol = 8
    rolloff = 0.35
    pulse = root_raised_cosine(rolloff, samples_per_symbol)

    rng = np.random.default_rng(0)
    qam_symbols = (
        rng.choice([-3, -1, 1, 3], 4096)
        + 1j * rng.choice([-3, -1, 1, 3], 4096)
    ) / np.sqrt(10)

    def modulate(symbols):
        """Pulse-shaped 16-QAM envelope with unit average power."""
        impulses = np.zeros(symbols.size * samples_per_symbol, dtype=complex)
        impulses[::samples_per_symbol] = symbols
        signal = np.convolve(impulses, pulse, mode="same")
        return signal / np.sqrt(np.mean(np.abs(signal) ** 2))

    def demodulate(signal):
        """Matched filter, one sample per symbol, average gain removed."""
        received = np.convolve(signal, pulse, mode="same")[
            ::samples_per_symbol
        ]
        return (
            received
            * np.vdot(received, qam_symbols)
            / np.vdot(received, received)
        )

    qam_signal = modulate(qam_symbols)
    return demodulate, qam_signal, qam_symbols, rolloff, samples_per_symbol


@app.cell
def _(
    dbm_to_volts,
    demodulate,
    np,
    pa_specs,
    power_amp,
    qam_signal,
    qam_symbols,
    rolloff,
    samples_per_symbol,
):
    def amplified(backoff_db):
        """The QAM signal after the power amp.

        Backoff is how far the average output would sit below P1dB if the
        amp stayed linear.
        """
        drive_dbm = pa_specs["p1db_dbm"] - backoff_db - pa_specs["gain_db"]
        return power_amp(dbm_to_volts(drive_dbm) * qam_signal)

    # Frequency of each spectrum bin, in units of the symbol rate.
    spectrum_frequency = np.fft.fftshift(
        np.fft.fftfreq(1024, 1 / samples_per_symbol)
    )

    def power_spectrum(signal):
        """Average power in each frequency bin, from 1024-sample blocks."""
        blocks = signal[: signal.size // 1024 * 1024].reshape(-1, 1024)
        spectrum = np.abs(np.fft.fft(blocks * np.hanning(1024), axis=1)) ** 2
        return np.fft.fftshift(spectrum.mean(axis=0))

    def evm_percent(signal):
        """RMS error of the received symbols, relative to the RMS symbol."""
        sent = qam_symbols[32:-32]
        error = demodulate(signal)[32:-32] - sent
        return 100 * np.sqrt(
            np.mean(np.abs(error) ** 2) / np.mean(np.abs(sent) ** 2)
        )

    def adjacent_channel_dbc(signal):
        """Power one channel spacing away, relative to the wanted channel."""
        spectrum = power_spectrum(signal)
        wanted = np.abs(spectrum_frequency) <= 0.5
        adjacent = np.abs(spectrum_frequency - (1 + rolloff)) <= 0.5
        return 10 * np.log10(spectrum[adjacent].sum() / spectrum[wanted].sum())

    return (
        adjacent_channel_dbc,
        amplified,
        evm_percent,
        power_spectrum,
        spectrum_frequency,
    )


@app.cell(hide_code=True)
def _(
    BLUE,
    GRAY,
    ORANGE,
    add_slider,
    adjacent_channel_dbc,
    amplified,
    demodulate,
    evm_percent,
    go,
    make_subplots,
    np,
    power_spectrum,
    qam_signal,
    qam_symbols,
    show,
    spectrum_frequency,
    style,
):
    def modulation_figure():
        shown = np.abs(spectrum_frequency) <= 2.5
        in_band = np.abs(spectrum_frequency) <= 0.3
        subset = slice(32, 432)

        def decibels(spectrum):
            return 10 * np.log10(spectrum / spectrum[in_band].mean())

        figure = make_subplots(
            rows=1,
            cols=2,
            column_widths=[0.6, 0.4],
            horizontal_spacing=0.12,
            subplot_titles=("Spectrum", "Constellation"),
        )
        figure.add_trace(
            go.Scatter(
                x=spectrum_frequency[shown],
                y=np.round(decibels(power_spectrum(qam_signal))[shown], 2),
                mode="lines",
                line=dict(color=BLUE, width=2),
                name="Input",
            ),
            row=1,
            col=1,
        )
        figure.add_trace(
            go.Scatter(
                x=spectrum_frequency[shown],
                mode="lines",
                line=dict(color=ORANGE, width=2),
                name="Output",
            ),
            row=1,
            col=1,
        )
        figure.add_trace(
            go.Scatter(
                mode="markers",
                marker=dict(color=ORANGE, size=4, opacity=0.6),
                hoverinfo="skip",
                showlegend=False,
            ),
            row=1,
            col=2,
        )
        ideal = np.unique(np.round(qam_symbols, 6))
        figure.add_trace(
            go.Scatter(
                x=ideal.real,
                y=ideal.imag,
                mode="markers",
                marker=dict(
                    color=GRAY, size=7, symbol="cross-thin", line_width=1.5
                ),
                hoverinfo="skip",
                showlegend=False,
            ),
            row=1,
            col=2,
        )

        def step(backoff_db):
            output = amplified(backoff_db)
            received = demodulate(output)[subset]
            data = [
                dict(
                    y=np.round(
                        decibels(power_spectrum(output))[shown], 2
                    ).tolist()
                ),
                dict(
                    x=np.round(received.real, 3).tolist(),
                    y=np.round(received.imag, 3).tolist(),
                ),
            ]
            label = (
                f"{backoff_db:.0f} dB, EVM {evm_percent(output):.1f}%, "
                f"adjacent channel {adjacent_channel_dbc(output):.0f} dBc"
            )
            return label, data

        style(figure)
        figure.update_xaxes(
            title_text="Frequency / symbol rate",
            range=[-2.5, 2.5],
            row=1,
            col=1,
        )
        figure.update_yaxes(
            title_text="Power (dB)", range=[-70, 5], row=1, col=1
        )
        figure.update_xaxes(range=[-1.5, 1.5], row=1, col=2)
        figure.update_yaxes(
            range=[-1.5, 1.5], scaleanchor="x2", scaleratio=1, row=1, col=2
        )
        backoffs = np.arange(0, 12.01, 1)
        return add_slider(
            figure,
            [1, 2],
            [step(backoff_db) for backoff_db in backoffs],
            "Backoff from P1dB: ",
            start=6,
        )

    show(modulation_figure())


if __name__ == "__main__":
    app.run()
