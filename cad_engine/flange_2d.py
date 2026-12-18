
import math
import plotly.graph_objects as go



import math
import plotly.graph_objects as go


def create_2d_preview(
    outer_diameter,
    bolt_circle,
    bolt_count,
    bolt_hole_diameter,
    title="API 6A Flange - Front View",
    rtj_pitch_diameter=None,
    rtj_groove_width=None
):
    """
    2D flange front view with optional API 6A R53 RTJ groove.
    All dimensions are in mm.
    """

    if any(v is None for v in [
        outer_diameter,
        bolt_circle,
        bolt_count,
        bolt_hole_diameter
    ]):
        raise ValueError("Required dimensions are missing.")

    outer_diameter = float(outer_diameter)
    bolt_circle = float(bolt_circle)
    bolt_count = int(bolt_count)
    bolt_hole_diameter = float(bolt_hole_diameter)

    if min(
        outer_diameter,
        bolt_circle,
        bolt_count,
        bolt_hole_diameter
    ) <= 0:
        raise ValueError("All dimensions must be positive.")

    if bolt_circle >= outer_diameter:
        raise ValueError("Bolt circle must be smaller than OD.")

    if bolt_circle + bolt_hole_diameter >= outer_diameter:
        raise ValueError("Bolt holes extend outside flange OD.")

    fig = go.Figure()

    outer_radius = outer_diameter / 2
    bolt_radius = bolt_circle / 2
    hole_radius = bolt_hole_diameter / 2

    # 1. Flange outer boundary
    fig.add_shape(
        type="circle",
        x0=-outer_radius,
        y0=-outer_radius,
        x1=outer_radius,
        y1=outer_radius,
        line=dict(color="#1769AA", width=3),
        fillcolor="rgba(52, 120, 180, 0.08)"
    )

    # 2. Bolt circle reference
    fig.add_shape(
        type="circle",
        x0=-bolt_radius,
        y0=-bolt_radius,
        x1=bolt_radius,
        y1=bolt_radius,
        line=dict(
            color="#C58A18",
            width=1.5,
            dash="dash"
        )
    )

    # 3. R53 RTJ groove boundaries
    if rtj_pitch_diameter is not None or rtj_groove_width is not None:

        if rtj_pitch_diameter is None or rtj_groove_width is None:
            raise ValueError(
                "Both RTJ pitch diameter and groove width are required."
            )

        pitch_diameter = float(rtj_pitch_diameter)
        groove_width = float(rtj_groove_width)

        if pitch_diameter <= 0 or groove_width <= 0:
            raise ValueError("Invalid RTJ groove dimensions.")

        # R53: P = 323.85 mm, F = 11.91 mm
        inner_radius = (pitch_diameter - groove_width) / 2
        outer_groove_radius = (pitch_diameter + groove_width) / 2

        if inner_radius <= 0 or outer_groove_radius >= outer_radius:
            raise ValueError("RTJ groove exceeds flange limits.")

        # Inner groove boundary
        fig.add_shape(
            type="circle",
            x0=-inner_radius,
            y0=-inner_radius,
            x1=inner_radius,
            y1=inner_radius,
            line=dict(color="#D94848", width=2)
        )

        # Outer groove boundary
        fig.add_shape(
            type="circle",
            x0=-outer_groove_radius,
            y0=-outer_groove_radius,
            x1=outer_groove_radius,
            y1=outer_groove_radius,
            line=dict(color="#D94848", width=2)
        )

    # 4. Actual bolt holes
    for index in range(bolt_count):

        angle = 2 * math.pi * index / bolt_count

        x = bolt_radius * math.cos(angle)
        y = bolt_radius * math.sin(angle)

        fig.add_shape(
            type="circle",
            x0=x - hole_radius,
            y0=y - hole_radius,
            x1=x + hole_radius,
            y1=y + hole_radius,
            line=dict(color="#C58A18", width=1.5),
            fillcolor="#FFFFFF"
        )

    # 5. Light Industrial Layout
    fig.update_layout(
        title=dict(
            text=title,
            font=dict(
                size=18,
                color="#173B5E",
                family="Arial"
            )
        ),
        paper_bgcolor="#FFFFFF",
        plot_bgcolor="#F8FAFC",
        font=dict(
            color="#34495E",
            family="Arial",
            size=12
        ),
        height=650,
        margin=dict(l=70, r=40, t=70, b=60),
        showlegend=False,

                xaxis=dict(
            title=dict(
                text="X (mm)",
                font=dict(color="#34495E")
            ),
            range=[
                -outer_radius * 1.25,
                outer_radius * 1.25
            ],
            autorange=False,
            showgrid=True,
            gridcolor="#DCE4EC",
            zeroline=True,
            zerolinecolor="#AAB8C6",
            tickfont=dict(color="#34495E")
        ),

        yaxis=dict(
            title=dict(
                text="Y (mm)",
                font=dict(color="#34495E")
            ),
            range=[
                -outer_radius * 1.25,
                outer_radius * 1.25
            ],
            autorange=False,
            showgrid=True,
            gridcolor="#DCE4EC",
            zeroline=True,
            zerolinecolor="#AAB8C6",
            tickfont=dict(color="#34495E"),
            scaleanchor="x",
            scaleratio=1,
            constrain="domain"
        )
    )

    return fig

