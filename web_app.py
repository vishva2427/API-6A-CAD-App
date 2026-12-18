
import streamlit as st
import plotly.graph_objects as go
import numpy as np
import io
import zipfile


from cad_engine.flange_solid import (
    create_flange_solid,
    export_step
)
from reportlab.pdfgen import canvas
from reportlab.lib.pagesizes import A4, landscape
from reportlab.lib.utils import ImageReader
from engineering.parameter_service import (
    get_flange_types,
    get_flange_styles,
    get_available_pressures,
    get_available_sizes,
    get_flange_dimensions
)
from cad_engine.flange_2d import create_2d_preview as create_flange_2d_preview

# =====================================================
# 1. PAGE CONFIGURATION
# =====================================================

st.set_page_config(
    page_title="API 6A AI CAD Designer",
    page_icon="⚙️",
    layout="wide"
)


st.markdown("""
<style>

/* Main Application Background */
.stApp {
    background-color: #F3F6FA;
    color: #263445;
}

/* Main Content Area */
.block-container {
    padding-top: 1.5rem;
    padding-bottom: 2rem;
}

/* Main Header */
h1 {
    color: #173B5E !important;
    font-weight: 750 !important;
    letter-spacing: -0.5px;
}

/* Section Headings */
h2, h3 {
    color: #244F73 !important;
    font-weight: 650 !important;
}

/* Sidebar */
section[data-testid="stSidebar"] {
    background-color: #E8EEF4;
    border-right: 1px solid #CCD6E0;
}

/* Sidebar Heading */
section[data-testid="stSidebar"] h1,
section[data-testid="stSidebar"] h2,
section[data-testid="stSidebar"] h3 {
    color: #173B5E !important;
}

/* Input Labels */
.stSelectbox label {
    color: #34495E !important;
    font-weight: 600 !important;
}

/* Select Boxes */
.stSelectbox div[data-baseweb="select"] > div {
    background-color: #FFFFFF;
    border: 1px solid #C5D0DC;
    border-radius: 6px;
}

/* Generate Design Button */
section[data-testid="stSidebar"] div.stButton > button {
    background: linear-gradient(135deg, #1769AA, #104B7D);
    color: #FFFFFF !important;
    border: 1px solid #1769AA;
    border-radius: 7px;
    font-weight: 700;
    height: 46px;
    transition: all 0.2s ease;
}

/* Button Hover */
section[data-testid="stSidebar"] div.stButton > button:hover {
    background: linear-gradient(135deg, #2585CC, #1769AA);
    box-shadow: 0 4px 12px rgba(23, 105, 170, 0.22);
    color: #FFFFFF !important;
}


/* Basic Dimensions - Metallic Blue Cards */
div[data-testid="stMetric"] {
    background: linear-gradient(
        135deg,
        #24527A,
        #173B5E
    ) !important;
    border: 1px solid #4B83AE !important;
    padding: 14px !important;
    border-radius: 9px !important;
    box-shadow: 0 3px 8px rgba(23, 59, 94, 0.16);
}

/* Light Metallic Blue Labels */
div[data-testid="stMetricLabel"],
div[data-testid="stMetricLabel"] *,
div[data-testid="stMetricLabel"] p {
    color: #BFD7EA !important;
    -webkit-text-fill-color: #BFD7EA !important;
    font-weight: 600 !important;
    opacity: 1 !important;
}

/* Pure White Dimension Values */
div[data-testid="stMetricValue"],
div[data-testid="stMetricValue"] *,
div[data-testid="stMetricValue"] p {
    color: #FFFFFF !important;
    -webkit-text-fill-color: #FFFFFF !important;
    font-weight: 700 !important;
    opacity: 1 !important;
}

/* Metric Labels */
div[data-testid="stMetricLabel"],
div[data-testid="stMetricLabel"] p {
    color: #52677D !important;
    font-weight: 600 !important;
    opacity: 1 !important;
}

/* Metric Values */
div[data-testid="stMetricValue"],
div[data-testid="stMetricValue"] div {
    color: #173B5E !important;
    font-weight: 700 !important;
    opacity: 1 !important;
}


/* Dividers */
hr {
    border-color: #D5DEE8;
}




/* Design Parameters - Light Industrial Dropdowns */

/* Dropdown Main Control */
section[data-testid="stSidebar"] div.react-aria-ComboBox button[role="combobox"] {
    background: #FFFFFF !important;
    background-color: #FFFFFF !important;
    border: 1.5px solid #7898B5 !important;
    border-radius: 7px !important;
    color: #173B5E !important;
    box-shadow: 0 2px 5px rgba(23, 59, 94, 0.08) !important;
}

/* Dropdown Selected Text */
section[data-testid="stSidebar"] div.react-aria-ComboBox button[role="combobox"],
section[data-testid="stSidebar"] div.react-aria-ComboBox button[role="combobox"] * {
    color: #173B5E !important;
    -webkit-text-fill-color: #173B5E !important;
    font-weight: 600 !important;
}

/* Dropdown Arrow */
section[data-testid="stSidebar"] div.react-aria-ComboBox button[role="combobox"] svg {
    fill: #24527A !important;
    color: #24527A !important;
}

/* Dropdown Options */
div[data-baseweb="popover"],
div[role="listbox"] {
    background: #FFFFFF !important;
}

div[role="option"] {
    background: #FFFFFF !important;
    color: #173B5E !important;
}

/* Option Hover */
div[role="option"]:hover {
    background: #E5EFF7 !important;
    color: #173B5E !important;
}

/* FINAL FIX - STREAMLIT REACT ARIA DROPDOWN */

section[data-testid="stSidebar"] div.react-aria-ComboBox {
    background: #FFFFFF !important;
    border: 1.5px solid #7898B5 !important;
    border-radius: 7px !important;
    box-shadow: 0 2px 5px rgba(23, 59, 94, 0.08) !important;
}

/* Selected Value */
section[data-testid="stSidebar"] div.react-aria-ComboBox input[role="combobox"] {
    color: #173B5E !important;
    -webkit-text-fill-color: #173B5E !important;
    background: transparent !important;
    font-weight: 600 !important;
}

/* Dropdown Arrow Button */
section[data-testid="stSidebar"] div.react-aria-ComboBox button {
    background: transparent !important;
    color: #24527A !important;
}

/* Arrow Icon */
section[data-testid="stSidebar"] div.react-aria-ComboBox button svg {
    fill: #24527A !important;
    color: #24527A !important;
}

/* METALLIC BLUE DROPDOWN - WHITE TEXT */

section[data-testid="stSidebar"] div.react-aria-ComboBox {
    background: linear-gradient(135deg, #2585CC, #173B5E) !important;
    border: 1.5px solid #4B83AE !important;
    border-radius: 7px !important;
    box-shadow: 0 3px 8px rgba(23, 59, 94, 0.20) !important;
}

section[data-testid="stSidebar"] div.react-aria-ComboBox input[role="combobox"] {
    background: transparent !important;
    color: #FFFFFF !important;
    -webkit-text-fill-color: #FFFFFF !important;
    font-weight: 700 !important;
}

section[data-testid="stSidebar"] div.react-aria-ComboBox button[aria-label="Open"] {
    background: transparent !important;
    color: #FFFFFF !important;
}

section[data-testid="stSidebar"] div.react-aria-ComboBox button[aria-label="Open"] svg {
    fill: #FFFFFF !important;
    color: #FFFFFF !important;
}

/* FORCE METALLIC BLUE ON COMPLETE DROPDOWN */

section[data-testid="stSidebar"] div.react-aria-ComboBox,
section[data-testid="stSidebar"] div.react-aria-ComboBox > div,
section[data-testid="stSidebar"] div.react-aria-ComboBox button,
section[data-testid="stSidebar"] div.react-aria-ComboBox input {
    background: #24527A !important;
    background-color: #24527A !important;
}

section[data-testid="stSidebar"] div.react-aria-ComboBox input {
    color: #FFFFFF !important;
    -webkit-text-fill-color: #FFFFFF !important;
}

section[data-testid="stSidebar"] div.react-aria-ComboBox button {
    color: #FFFFFF !important;
}

/* STEP Download Button - Light Industrial Theme */
div[data-testid="stDownloadButton"] button {
    background-color: #245A85 !important;
    color: #FFFFFF !important;
    border: 1px solid #1B496D !important;
    border-radius: 7px !important;
    font-weight: 600 !important;
    padding: 0.55rem 1.2rem !important;
    transition: all 0.2s ease-in-out !important;
}

div[data-testid="stDownloadButton"] button p,
div[data-testid="stDownloadButton"] button span {
    color: #FFFFFF !important;
}

div[data-testid="stDownloadButton"] button:hover {
    background-color: #173B5E !important;
    border-color: #173B5E !important;
    color: #FFFFFF !important;
}

/* 2D / 3D Preview Tabs - Light Industrial Theme */

div[data-baseweb="tab-list"] {
    background-color: #E8EEF4 !important;
    border-bottom: 2px solid #C5D2DE !important;
    gap: 8px !important;
}

button[data-baseweb="tab"] {
    background-color: #E8EEF4 !important;
    color: #24445F !important;
    border-radius: 6px 6px 0 0 !important;
    padding: 10px 22px !important;
    font-weight: 600 !important;
}

button[data-baseweb="tab"] p {
    color: #24445F !important;
}

button[data-baseweb="tab"][aria-selected="true"] {
    background-color: #245A85 !important;
    border-bottom: 3px solid #173B5E !important;
}

button[data-baseweb="tab"][aria-selected="true"] p {
    color: #FFFFFF !important;
}
</style>
""", unsafe_allow_html=True)

# =====================================================
# 2. PROFESSIONAL DARK METALLIC THEME
# =====================================================


# =====================================================
# 9. MAIN CAD WORKSPACE - MAIN HEADER
# =====================================================

st.title("⚙️ API 6A AI CAD Designer")

st.caption("AI Powered Engineering Design Platform")

st.divider()





# =====================================================
# 3. HELPER FUNCTIONS
# =====================================================

def to_float(value, column_name):

    if value is None:
        raise ValueError(
            f"Database column {column_name} has NULL value."
        )

    try:
        return float(value)

    except (TypeError, ValueError):
        raise ValueError(
            f"Invalid value in column {column_name}: {value}"
        )


def get_dimension(dimensions, column_name):

    if column_name not in dimensions:
        raise ValueError(
            f"Column {column_name} not found in SQL."
        )

    return to_float(
        dimensions[column_name],
        column_name
    )


# =====================================================
# 4. 2D FLANGE DRAWING
# =====================================================



def create_2d_preview(od, bore, pcd, holes, hole_diameter, thickness):

    fig = go.Figure()

    # Convert dimensions
    od = float(od)
    bore = float(bore)
    pcd = float(pcd)
    holes = int(holes)
    hole_diameter = float(hole_diameter)
    thickness = float(thickness)

    if od <= 0 or pcd <= 0 or holes <= 0 or hole_diameter <= 0 or bore < 0:
     raise ValueError("Invalid flange dimensions.")

    if bore >= od or pcd >= od:
        raise ValueError("Invalid bore or bolt circle diameter.")

    if pcd + hole_diameter >= od:
        raise ValueError("Bolt holes extend outside flange OD.")

    theta = np.linspace(0, 2 * np.pi, 300)

    # Outer Diameter
    fig.add_trace(
        go.Scatter(
            x=(od / 2) * np.cos(theta),
            y=(od / 2) * np.sin(theta),
            mode="lines",
            line=dict(color="#65c3ff", width=3),
            name="Flange OD"
        )
    )

    # Bore - show only for Welding Neck flange
    if bore > 0:
        fig.add_trace(
            go.Scatter(
                x=(bore / 2) * np.cos(theta),
                y=(bore / 2) * np.sin(theta),
                mode="lines",
                line=dict(color="#65c3ff", width=3),
                name="Bore"
            )
        )

    # Bolt Circle
    fig.add_trace(
        go.Scatter(
            x=(pcd / 2) * np.cos(theta),
            y=(pcd / 2) * np.sin(theta),
            mode="lines",
            line=dict(
                color="#eab64f",
                width=1.5,
                dash="dash"
            ),
            name="Bolt Circle"
        )
    )

    # Actual Bolt Holes
    bolt_radius = pcd / 2
    hole_radius = hole_diameter / 2

    angles = np.linspace(
        0,
        2 * np.pi,
        holes,
        endpoint=False
    )

    for angle in angles:

        x = bolt_radius * np.cos(angle)
        y = bolt_radius * np.sin(angle)

        fig.add_shape(
            type="circle",
            x0=x - hole_radius,
            y0=y - hole_radius,
            x1=x + hole_radius,
            y1=y + hole_radius,
            line=dict(
                color="#eab64f",
                width=1.8
            ),
            fillcolor="#172536"
        )

    # Bolt hole legend
    fig.add_trace(
        go.Scatter(
            x=[None],
            y=[None],
            mode="markers",
            marker=dict(
                size=9,
                color="#eab64f",
                symbol="circle-open",
                line=dict(width=2)
            ),
            name=f"Bolt Holes ({hole_diameter:.2f} mm)"
        )
    )

    # ==========================================
    # ENGINEERING DIMENSION ANNOTATIONS
    # ==========================================

    # 1. FLANGE OUTER DIAMETER (OD)
    od_dim_y = -(od / 2) - 45

    fig.add_shape(
        type="line",
        x0=-od / 2,
        y0=od_dim_y,
        x1=od / 2,
        y1=od_dim_y,
        line=dict(color="white", width=1.5)
    )
    fig.add_shape(
        type="line",
        x0=-od / 2,
        y0=od_dim_y,
        x1=od / 2,
        y1=od_dim_y,
        line=dict(color="white", width=1.5)
    )

    # PASTE BOTH OD ARROWHEAD BLOCKS HERE

    for x_pos in [-od / 2, od / 2]:
        fig.add_shape(
            type="line",
            x0=x_pos,
            y0=-(od / 2),
            x1=x_pos,
            y1=od_dim_y,
            line=dict(color="white", width=1)
        )
    for x_pos in [-od / 2, od / 2]:
        fig.add_shape(
            type="line",
            x0=x_pos,
            y0=-(od / 2),
            x1=x_pos,
            y1=od_dim_y,
            line=dict(color="white", width=1)
        )

    fig.add_annotation(
        x=0,
        y=od_dim_y - 15,
        text=f"OD = {od:.2f} mm",
        showarrow=False,
        font=dict(color="white", size=12)
    )

    # 2. BOLT CIRCLE (BC)
    bc_dim_x = (od / 2) + 65

        # BC Dimension Line with Arrowheads
    fig.add_shape(
        type="line",
        x0=bc_dim_x,
        y0=-pcd / 2,
        x1=bc_dim_x,
        y1=pcd / 2,
        line=dict(color="#eab64f", width=1.5)
    )

    
    # Top Arrow
    fig.add_annotation(
        x=bc_dim_x,
        y=pcd / 2,
        ax=bc_dim_x,
        ay=(pcd / 2) - 25,
        xref="x",
        yref="y",
        axref="x",
        ayref="y",
        showarrow=True,
        arrowhead=2,
        arrowsize=1.5,
        arrowwidth=1.5,
        arrowcolor="#eab64f",
        text=""
    )

    # Bottom Arrow
    fig.add_annotation(
        x=bc_dim_x,
        y=-pcd / 2,
        ax=bc_dim_x,
        ay=-(pcd / 2) + 25,
        xref="x",
        yref="y",
        axref="x",
        ayref="y",
        showarrow=True,
        arrowhead=2,
        arrowsize=1.5,
        arrowwidth=1.5,
        arrowcolor="#eab64f",
        text=""
    )

    fig.add_annotation(
        x=bc_dim_x + 20,
        y=0,
        text=f"BC = {pcd:.2f} mm",
        showarrow=False,
        font=dict(color="#eab64f", size=12)
    )

    # 3. BOLT HOLE INFORMATION
    fig.add_annotation(
        x=0,
        y=(od / 2) + 40,
        text=f"{holes} Holes x Ø{hole_diameter:.2f} mm",
        showarrow=False,
        font=dict(color="#eab64f", size=12)
    )

    fig.update_layout(
        title="Flange Front View",
        paper_bgcolor="#172536",
        plot_bgcolor="#172536",
        font=dict(color="white"),
        height=600,
        margin=dict(
            l=20,
            r=20,
            t=60,
            b=50
        ),
        xaxis=dict(
            title="X (mm)",
            scaleanchor="y",
            scaleratio=1,
            gridcolor="#34485c",
            zerolinecolor="#60758b"
        ),
        yaxis=dict(
            title="Y (mm)",
            gridcolor="#34485c",
            zerolinecolor="#60758b"
        ),
        legend=dict(
            orientation="h",
            y=-0.12
        )
    )

    return fig
# ==========================================
# FLANGE SIDE VIEW
# ==========================================

def create_2d_side_preview(od, thickness, c_max):

    fig = go.Figure()

    od = float(od)
    thickness = float(thickness)
    c_max = float(c_max)

    if c_max < 0 or c_max * 2 >= thickness:
        raise ValueError("Invalid C dimension.")

    # Side profile with corner chamfers
    x = [
        -od / 2,
        od / 2,
        od / 2,
        od / 2 - c_max,
        od / 2 - c_max,
        -od / 2 + c_max,
        -od / 2 + c_max,
        -od / 2,
        -od / 2
    ]

    y = [
        0,
        0,
        c_max,
        c_max,
        thickness,
        thickness,
        c_max,
        c_max,
        0
    ]

    fig.add_trace(
        go.Scatter(
            x=x,
            y=y,
            mode="lines",
            fill="toself",
            fillcolor="#477ca5",
            line=dict(color="#8dc4ed", width=3),
            name="Flange Side Profile"
        )
    )

    fig.add_annotation(
        x=0,
        y=-thickness * 0.5,
        text=f"OD = {od:.2f} mm",
        showarrow=False,
        font=dict(color="white", size=12)
    )

    fig.add_annotation(
        x=(od / 2) + 30,
        y=thickness / 2,
        text=f"T = {thickness:.2f} mm",
        showarrow=False,
        font=dict(color="#eab64f", size=12)
    )

    fig.update_layout(
        title="Flange Side View",
        paper_bgcolor="#172536",
        plot_bgcolor="#172536",
        font=dict(color="white"),
        height=400,
        xaxis=dict(
            title="X (mm)",
            scaleanchor="y",
            scaleratio=1,
            gridcolor="#34485c"
        ),
        yaxis=dict(
            title="Thickness (mm)",
            gridcolor="#34485c"
        )
    )

    return fig



# =====================================================
# 5. 3D CONCEPT PREVIEW
# =====================================================



def create_3d_preview(
    od,
    bore,
    pcd,
    holes,
    thickness,
    flange_style,
    hole_diameter=None,
    neck_top_diameter=None,
    overall_height=None,
    neck_base_diameter=None,
    neck_height=None,
    neck_joint_length=None,
    rtj_pitch_diameter=323.85,
    rtj_groove_width=11.91,
    rtj_groove_depth=7.9
):
    fig = go.Figure()

    theta = np.linspace(0, 2 * np.pi, 720)

    outer_r = float(od) / 2
    inner_r = 0 if "BLIND" in str(flange_style).upper() else float(bore) / 2

    thickness = float(thickness)
    hole_diameter = (
    float(hole_diameter)
    if hole_diameter is not None
    else None
)

    is_blind = "BLIND" in str(flange_style).upper()
    is_welding_neck = "WELDING" in str(flange_style).upper()

    # Base flange height
    z_base = np.linspace(0, thickness, 30)
    T, Z = np.meshgrid(theta, z_base)

    # Outer flange surface
    fig.add_trace(
        go.Surface(
            x=outer_r * np.cos(T),
            y=outer_r * np.sin(T),
            z=Z,
            colorscale=[
                [0, "#24527a"],
                [1, "#78b7e6"]
            ],
            showscale=False,
            name="Flange Body"
        )
    )

    # Welding Neck geometry
    if (
    is_welding_neck
    and neck_top_diameter
    and neck_base_diameter
    and overall_height
):

        top_r = float(neck_top_diameter) / 2
        total_height = float(overall_height)

        hub_height = total_height - thickness

        if hub_height <= 0:
            raise ValueError("Invalid Welding Neck height.")

        # 37.5 degree taper reference
        taper_angle = np.radians(37.5)

        hub_base_r = float(neck_base_diameter) / 2

        if hub_base_r >= outer_r:
            raise ValueError("Invalid Welding Neck base diameter.")

        
                # Tapered Welding Neck Surface
        hub_z = np.linspace(
            thickness,
            total_height,
            40
        )

        hub_r = np.linspace(
            hub_base_r,
            top_r,
            40
        )

        # Create matching mesh coordinates
        TH, ZH = np.meshgrid(theta, hub_z)

        RH = hub_r[:, None]

        # Generate straight tapered surface
        XH = RH * np.cos(TH)
        YH = RH * np.sin(TH)

        fig.add_trace(
            go.Surface(
                x=XH,
                y=YH,
                z=ZH,
                colorscale=[
                    [0, "#24527a"],
                    [1, "#8dc4ed"]
                ],
                showscale=False,
                name="Tapered Welding Neck"
            )
        )
        # ==========================================
        # WELDING NECK TOP ANNULAR FACE
        # ==========================================

        neck_radius = np.linspace(
            inner_r,
            top_r,
            60
        )

        NT, NR = np.meshgrid(theta, neck_radius)

        neck_top_x = NR * np.cos(NT)
        neck_top_y = NR * np.sin(NT)

        neck_top_z = np.full_like(
            neck_top_x,
            total_height,
            dtype=float
        )

        fig.add_trace(
            go.Surface(
                x=neck_top_x,
                y=neck_top_y,
                z=neck_top_z,
                colorscale=[
                    [0, "#477ca5"],
                    [1, "#8dc4ed"]
                ],
                showscale=False,
                name="Welding Neck Top Face"
            )
        )

    else:
        total_height = thickness

    # Through bore - Welding Neck only
    if not is_blind and inner_r > 0:

        bore_z = np.linspace(0, total_height, 40)
        BT, BZ = np.meshgrid(theta, bore_z)

        fig.add_trace(
            go.Surface(
                x=inner_r * np.cos(BT),
                y=inner_r * np.sin(BT),
                z=BZ,
                colorscale=[
                    [0, "#111923"],
                    [1, "#596d80"]
                ],
                showscale=False,
                name="Through Bore"
            )
        )

    # Top flange face
    # Top face should start from the welding neck base
    if is_welding_neck and neck_top_diameter and overall_height:
        top_face_inner_r = hub_base_r
    else:
        top_face_inner_r = inner_r

    
    # ==========================================
    # FLANGE TOP AND BOTTOM FACES
    # ==========================================

    if is_welding_neck and neck_top_diameter and overall_height:
        top_face_inner_r = hub_base_r
    else:
        top_face_inner_r = inner_r

    radius = np.linspace(
        top_face_inner_r,
        outer_r,
        240
    )

    T2, R2 = np.meshgrid(theta, radius)

    top_x = R2 * np.cos(T2)
    top_y = R2 * np.sin(T2)

    top_z = np.full_like(R2, thickness, dtype=float)
    bottom_z = np.zeros_like(R2, dtype=float)

    # Bolt hole positions
    if hole_diameter is not None and int(holes) > 0:

        hole_radius = hole_diameter / 2

        bolt_angles = np.linspace(
            0,
            2 * np.pi,
            int(holes),
            endpoint=False
        )

        bolt_x = (float(pcd) / 2) * np.cos(bolt_angles)
        bolt_y = (float(pcd) / 2) * np.sin(bolt_angles)

        for hx, hy in zip(bolt_x, bolt_y):

            hole_mask = (
                (top_x - hx) ** 2 +
                (top_y - hy) ** 2
            ) < hole_radius ** 2

            top_z[hole_mask] = np.nan
            bottom_z[hole_mask] = np.nan

    # ==========================================
    # R53 RTJ GROOVE OPENING
    # ==========================================

    is_rtj = "RTJ" in str(flange_style).upper()

    if is_rtj:

        pitch_r = float(rtj_pitch_diameter) / 2
        groove_width = float(rtj_groove_width)
        groove_depth = float(rtj_groove_depth)

        groove_angle = np.radians(23.0)

        inner_top = pitch_r - groove_width / 2
        outer_top = pitch_r + groove_width / 2

        radial_shift = groove_depth * np.tan(groove_angle)

        inner_bottom = inner_top + radial_shift
        outer_bottom = outer_top - radial_shift

        groove_mask = (
            (R2 >= inner_top) &
            (R2 <= outer_top)
        )

        top_z[groove_mask] = np.nan


    # Top face
    fig.add_trace(
        go.Surface(
            x=top_x,
            y=top_y,
            z=top_z,
            colorscale=[
                [0, "#4e91c5"],
                [1, "#8dc4ed"]
            ],
            showscale=False,
            name="Flange Top Face"
        )
    )

    # ==========================================
    # R53 RTJ GROOVE 3D SURFACES
    # ==========================================

    if is_rtj:

        groove_z = np.linspace(
            thickness - groove_depth,
            thickness,
            40
        )

        GT, GZ = np.meshgrid(theta, groove_z)

        # Inner sloping wall
        inner_r_wall = (
            inner_top +
            (thickness - GZ) * np.tan(groove_angle)
        )

        fig.add_trace(
            go.Surface(
                x=inner_r_wall * np.cos(GT),
                y=inner_r_wall * np.sin(GT),
                z=GZ,
                colorscale=[
                    [0, "#26394d"],
                    [1, "#719fc5"]
                ],
                showscale=False,
                name="RTJ Inner Groove Wall"
            )
        )

        # Outer sloping wall
        outer_r_wall = (
            outer_top -
            (thickness - GZ) * np.tan(groove_angle)
        )

        fig.add_trace(
            go.Surface(
                x=outer_r_wall * np.cos(GT),
                y=outer_r_wall * np.sin(GT),
                z=GZ,
                colorscale=[
                    [0, "#26394d"],
                    [1, "#719fc5"]
                ],
                showscale=False,
                name="RTJ Outer Groove Wall"
            )
        )

        # Groove bottom floor
        floor_r = np.linspace(
            inner_bottom,
            outer_bottom,
            30
        )

        FT, FR = np.meshgrid(theta, floor_r)

        floor_z = np.full_like(
            FR,
            thickness - groove_depth
        )

        fig.add_trace(
            go.Surface(
                x=FR * np.cos(FT),
                y=FR * np.sin(FT),
                z=floor_z,
                colorscale=[
                    [0, "#26394d"],
                    [1, "#536b80"]
                ],
                showscale=False,
                name="RTJ Groove Floor"
            )
        )

    # Bottom face
    fig.add_trace(
        go.Surface(
            x=top_x,
            y=top_y,
            z=bottom_z,
            colorscale=[
                [0, "#24527a"],
                [1, "#477ca5"]
            ],
            showscale=False,
            name="Bottom Face"
        )
    )

    # ==========================================
    # ACTUAL BOLT HOLE INNER WALLS
    # ==========================================

    if hole_diameter is not None and int(holes) > 0:

        hole_radius = hole_diameter / 2

        hole_theta = np.linspace(0, 2 * np.pi, 60)
        hole_z = np.linspace(0, thickness, 30)

        HT, HZ = np.meshgrid(hole_theta, hole_z)

        bolt_angles = np.linspace(
            0,
            2 * np.pi,
            int(holes),
            endpoint=False
        )

        for angle in bolt_angles:

            hx = (float(pcd) / 2) * np.cos(angle)
            hy = (float(pcd) / 2) * np.sin(angle)

            hole_x = hx + hole_radius * np.cos(HT)
            hole_y = hy + hole_radius * np.sin(HT)

            fig.add_trace(
                go.Surface(
                    x=hole_x,
                    y=hole_y,
                    z=HZ,
                    colorscale=[
                        [0, "#26394d"],
                        [1, "#536b80"]
                    ],
                    showscale=False,
                    name="Bolt Hole Inner Wall",
                    showlegend=False
                )
            )

    # ==========================================
    # ENGINEERING DIMENSION ANNOTATIONS
    # ==========================================

    
    fig.update_layout(
        title=(
            "API 6A Blind RTJ - 3D Preview"
            if is_blind
            else "API 6B Welding Neck RTJ - 3D Preview"
            if is_welding_neck
            else "API 6A Flange - 3D Preview"
        ),
        paper_bgcolor="#FFFFFF",
        font=dict(
            color="#34495E",
            family="Arial",
            size=12
        ),
        height=600,
        margin=dict(l=0, r=0, t=50, b=0),
        
        hovermode=False,
        
        scene=dict(
    bgcolor="#F8FAFC",

    aspectmode="manual",
    aspectratio=dict(
        x=1,
        y=1,
        z=0.65
    ),

    camera=dict(
        eye=dict(x=1.35, y=-1.55, z=1.25),
        center=dict(x=0, y=0, z=0),
        up=dict(x=0, y=0, z=1),
        projection=dict(type="perspective")
    ),
    xaxis=dict(
        title="X (mm)",
        showspikes=False
    ),

            

            yaxis=dict(
                title="Y (mm)",
                showspikes=False,
                showgrid=False,
                showbackground=False,
                zeroline=False
            ),

            zaxis=dict(
                title="Z (mm)",
                showspikes=False,
                showgrid=False,
                showbackground=False,
                zeroline=False
            )
        )


        )
    

    return fig

# =====================================================
# 6. SIDEBAR - DESIGN PARAMETERS
# =====================================================

st.sidebar.title("⚙️ Design Parameters")


# Flange Type

flange_types = get_flange_types()

if not flange_types:
    st.sidebar.error("No flange types found.")
    st.stop()

flange_type = st.sidebar.selectbox(
    "Flange Type",
    flange_types
)


# Flange Style

flange_styles = get_flange_styles()

if not flange_styles:
    st.sidebar.error("No flange styles found.")
    st.stop()

style_options = {
    item["code"]: item["description"]
    for item in flange_styles
}

flange_style = st.sidebar.selectbox(
    "Flange Style",
    list(style_options.keys()),
    format_func=lambda code: style_options[code]
)


# Pressure Rating

pressure_options = get_available_pressures(
    flange_type,
    flange_style
)

if not pressure_options:
    st.sidebar.warning(
        "No pressure ratings available."
    )
    st.stop()

pressure = st.sidebar.selectbox(
    "Pressure Rating (PSI)",
    pressure_options,
    format_func=lambda value: f"{value} PSI"
)


# Nominal Size

available_sizes = get_available_sizes(
    flange_type,
    pressure,
    flange_style
)

if not available_sizes:
    st.sidebar.warning(
        "No nominal sizes available."
    )
    st.stop()

flange_size = st.sidebar.selectbox(
    "Nominal Size",
    available_sizes
)


st.sidebar.divider()


# =====================================================
# 7. GET SQL DIMENSIONS
# =====================================================

dimensions = get_flange_dimensions(
    flange_type,
    pressure,
    flange_style,
    flange_size
)

if not dimensions:
    st.sidebar.error(
        "Dimensions not found in database."
    )
    st.stop()

try:
    is_blind = "BLIND" in str(flange_style).upper()

    # Blind flange has no bore
    if is_blind:
        bore = 0.0
    else:
        bore = get_dimension(dimensions, "B")

    od = get_dimension(dimensions, "OD")
    pcd = get_dimension(dimensions, "BC")
    holes = int(get_dimension(dimensions, "N"))
    hole_diameter = get_dimension(dimensions, "H")
    thickness = get_dimension(dimensions, "T")
    c_max = get_dimension(dimensions, "C")

    if od <= 0 or pcd <= 0 or thickness <= 0:
        raise ValueError("OD, PCD and Thickness must be positive.")

    if holes <= 0:
        raise ValueError("Bolt count must be greater than zero.")

    if hole_diameter <= 0:
        raise ValueError("Bolt hole diameter H is missing or invalid.")

    if not is_blind and (bore <= 0 or bore >= od):
        raise ValueError("Invalid bore dimension.")

    if pcd >= od:
        raise ValueError("Bolt circle must be smaller than OD.")

except Exception as error:
    st.sidebar.error(f"Dimension Error: {error}")
    st.stop()



# =====================================================
# 8. BASIC DIMENSIONS IN SIDEBAR
# =====================================================

st.sidebar.subheader("Basic Dimensions (mm)")

st.sidebar.metric(
    "Bore B",
    f"{bore:.3f} mm"
)

st.sidebar.metric(
    "Flange OD",
    f"{od:.3f} mm"
)

st.sidebar.metric(
    "Bolt Circle BC",
    f"{pcd:.3f} mm"
)

st.sidebar.metric(
    "Thickness T",
    f"{thickness:.3f} mm"
)

st.sidebar.metric(
    "Bolt Holes N",
    holes
)


st.sidebar.divider()

generate_design = st.sidebar.button(
    "Generate Design",
    use_container_width=True
)

# =====================================================
# 9. MAIN CAD WORKSPACE - ORIGINAL HEADING
# =====================================================



# =====================================================
# CAD WORKSPACE - GENERATE BUTTON CONTROL
# =====================================================


# =====================================================
# 9. MAIN CAD WORKSPACE - GENERATE BUTTON CONTROL
# =====================================================

if generate_design:

    # Create tabs
    tab2d, tab3d = st.tabs([
        "2D Drawing",
        "3D Preview"
    ])

    # =================================================
    # 10. 2D DRAWING
    # =================================================

    with tab2d:

        st.subheader("Flange Front View")

        fig2d = create_flange_2d_preview(
    outer_diameter=od,
    bolt_circle=pcd,
    bolt_count=holes,
    bolt_hole_diameter=hole_diameter,
    rtj_pitch_diameter=323.85 if "RTJ" in str(flange_style).upper() else None,
    rtj_groove_width=11.91 if "RTJ" in str(flange_style).upper() else None
)

        st.plotly_chart(
            fig2d,
            width="stretch",
            config={
                "displayModeBar": True,
                "scrollZoom": True
            }
        )

        # ==========================================
        # FLANGE SIDE VIEW
        # ==========================================

        st.subheader("Flange Side View")

        fig_side = create_2d_side_preview(
            od,
            thickness,
            c_max
        )

        st.plotly_chart(
            fig_side,
            width="stretch",
            config={
                "displayModeBar": True,
                "scrollZoom": True
            }
        )

    # =================================================
    # 11. 3D PREVIEW
    # =================================================

    with tab3d:

        st.subheader("3D Concept Preview")

        fig3d = create_3d_preview(
            od,
            bore,
            pcd,
            holes,
            thickness,
            flange_style,
            hole_diameter=hole_diameter,

            neck_base_diameter=(
                get_dimension(dimensions, "K")
                if "WELDING" in str(flange_style).upper()
                else None
            ),

            neck_top_diameter=(
                get_dimension(dimensions, "X")
                if "WELDING" in str(flange_style).upper()
                else None
            ),

            overall_height=(
                get_dimension(dimensions, "LN")
                if "WELDING" in str(flange_style).upper()
                else None
            ),

            neck_height=(
                get_dimension(dimensions, "HL")
                if "WELDING" in str(flange_style).upper()
                else None
            ),

            neck_joint_length=(
                get_dimension(dimensions, "JL")
                if "WELDING" in str(flange_style).upper()
                else None
            )
        )

        st.plotly_chart(
            fig3d,
            width="stretch",
            config={
                "displayModeBar": True,
                "scrollZoom": True
            }
        )

        # ==========================================
        # ACTUAL CAD SOLID GENERATION - CADQUERY
        # ==========================================

        try:
            cad_model = create_flange_solid(
                od=od,
                bore=bore,
                pcd=pcd,
                holes=holes,
                thickness=thickness,
                flange_style=flange_style,
                hole_diameter=hole_diameter,
                chamfer_c=get_dimension(dimensions, "C"),
                
            rtj_pitch_diameter=(
                get_dimension(dimensions, "P")
                if "RTJ" in str(flange_style).upper()
                else None
            ),

            rtj_groove_width=(
                11.91
                if "RTJ" in str(flange_style).upper()
                else None
            ),

            rtj_groove_depth=(
                get_dimension(dimensions, "E")
                if "RTJ" in str(flange_style).upper()
                else None
            ),


                neck_base_diameter=(
                    get_dimension(dimensions, "K")
                    if "WELDING" in str(flange_style).upper()
                    else None
                ),

                neck_top_diameter=(
                    get_dimension(dimensions, "X")
                    if "WELDING" in str(flange_style).upper()
                    else None
                ),

                overall_height=(
                    get_dimension(dimensions, "LN")
                    if "WELDING" in str(flange_style).upper()
                    else None
                )
            )

    # Export actual CAD model to STEP
            step_path = "output/API6A_Flange.step"

            export_step(cad_model, step_path)

            with open(step_path, "rb") as step_file:
                step_data = step_file.read()

            st.success("Actual 3D CAD solid generated successfully.")

            st.download_button(
                label="Download 3D CAD File (STEP)",
                data=step_data,
                file_name="API6A_Flange.step",
                mime="model/step"
            )

        except Exception as error:
            import traceback

            st.error(f"CAD Generation Error: {error}")

            error_details = traceback.format_exc()

            st.code(error_details, language="python")

            print("\n========== CAD GENERATION TRACEBACK ==========")
            print(error_details)
            print("==============================================")

    # =================================================
    # 12. DOWNLOAD DESIGN PDF
    # =================================================

    pdf_buffer = io.BytesIO()

    image_2d = fig2d.to_image(
        format="png",
        width=1600,
        height=1100,
        scale=2
    )

    image_3d = fig3d.to_image(
        format="png",
        width=1600,
        height=1100,
        scale=2
    )

    pdf = canvas.Canvas(
        pdf_buffer,
        pagesize=landscape(A4)
    )

    page_width, page_height = landscape(A4)
    margin = 15

    # PAGE 1 - 2D DRAWING
    pdf.setFillColorRGB(23/255, 37/255, 54/255)
    pdf.rect(0, 0, page_width, page_height, fill=1, stroke=0)

    pdf.drawImage(
        ImageReader(io.BytesIO(image_2d)),
        margin,
        margin,
        width=page_width - 2 * margin,
        height=page_height - 2 * margin,
        preserveAspectRatio=True,
        anchor="c"
    )

    pdf.showPage()

    # PAGE 2 - 3D PREVIEW
    pdf.setFillColorRGB(23/255, 37/255, 54/255)
    pdf.rect(0, 0, page_width, page_height, fill=1, stroke=0)

    pdf.drawImage(
        ImageReader(io.BytesIO(image_3d)),
        margin,
        margin,
        width=page_width - 2 * margin,
        height=page_height - 2 * margin,
        preserveAspectRatio=True,
        anchor="c"
    )

    pdf.showPage()
    pdf.save()

    # DOWNLOAD BUTTON
    st.sidebar.download_button(
        label="⬇️ Download Design PDF",
        data=pdf_buffer.getvalue(),
        file_name="API6A_Flange_Design.pdf",
        mime="application/pdf",
        use_container_width=True,
        key="download_api6a_design_pdf"
    )


# =====================================================
# 12. DATABASE NOTICE
# =====================================================

st.info(
    "Bolt positions, Bolt Circle (BC), Bolt Count (N), "
    "and Bolt Hole Diameter (H) are loaded from verified SQL database dimensions."
)


# =====================================================
# 13. FOOTER
# =====================================================

st.divider()

st.caption(
    "API 6A AI CAD Designer | Development Version 1.0 "
    "| Concept Preview Only - Not for Manufacturing"
)
