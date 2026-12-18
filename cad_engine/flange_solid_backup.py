
import cadquery as cq
import os


def create_flange_solid(
    od,
    bore,
    pcd,
    holes,
    thickness,
    flange_style,
    hole_diameter,
    chamfer_c=None,
    neck_base_diameter=None,
    neck_top_diameter=None,
    overall_height=None,
    rtj_pitch_diameter=None,
    rtj_groove_width=None,
    rtj_groove_depth=None
):
    """
    Create API 6A flange solid using CadQuery.
    All dimensions are in millimeters.
    """

    od = float(od)
    bore = float(bore or 0)
    pcd = float(pcd)
    thickness = float(thickness)
    hole_diameter = float(hole_diameter)
    holes = int(holes)

    style = str(flange_style).upper()
    is_blind = "BLIND" in style
    is_welding_neck = "WELDING" in style

    # Basic validation
    if od <= 0 or thickness <= 0:
        raise ValueError("Invalid flange OD or thickness.")

    if holes <= 0 or hole_diameter <= 0:
        raise ValueError("Invalid bolt hole dimensions.")

    if pcd >= od:
        raise ValueError("PCD must be smaller than flange OD.")

    if not is_blind and (bore <= 0 or bore >= od):
        raise ValueError("Invalid bore diameter.")

    # 1. Create flange body
    flange = (
        cq.Workplane("XY")
        .circle(od / 2)
        .extrude(thickness)
    )

    # 2. Create Welding Neck
    total_height = thickness

    if is_welding_neck:

        if not neck_base_diameter or not neck_top_diameter:
            raise ValueError("Welding Neck dimensions are required.")

        neck_base = float(neck_base_diameter)
        neck_top = float(neck_top_diameter)

        if overall_height is None:
            raise ValueError("Overall height is required.")

        total_height = float(overall_height)
        neck_height = total_height - thickness

        if neck_height <= 0:
            raise ValueError("Overall height must exceed flange thickness.")

        if neck_base >= od or neck_top <= 0:
            raise ValueError("Invalid Welding Neck diameter.")

        neck = (
            cq.Workplane("XY")
            .workplane(offset=thickness)
            .circle(neck_base / 2)
            .workplane(offset=neck_height)
            .circle(neck_top / 2)
            .loft(combine=True)
        )

        flange = flange.union(neck)

    # 3. Create central bore (not for Blind flange)
    if not is_blind:
        bore_tool = (
            cq.Workplane("XY")
            .circle(bore / 2)
            .extrude(total_height + 2)
            .translate((0, 0, -1))
        )

        flange = flange.cut(bore_tool)

    # 4. Create actual bolt holes
    for i in range(holes):

        import math

        angle = (2 * math.pi * i) / holes

        x = (pcd / 2) * math.cos(angle)
        y = (pcd / 2) * math.sin(angle)

        hole_tool = (
            cq.Workplane("XY")
            .center(x, y)
            .circle(hole_diameter / 2)
            .extrude(thickness + 2)
            .translate((0, 0, -1))
        )

        flange = flange.cut(hole_tool)
            
    # 5. RTJ Groove - Profile Verification

    rtj_values = (
        rtj_pitch_diameter,
        rtj_groove_width,
        rtj_groove_depth
    )

    # Groove dimensions must be provided together.
    if any(v is not None for v in rtj_values):

        if not all(v is not None for v in rtj_values):
            raise ValueError(
                "All RTJ groove dimensions must be provided together."
            )

        raise ValueError(
            "RTJ groove cutting is temporarily disabled. "
            "The exact Ring Number 53 groove profile is not verified "
            "from the available drawing."
        )
        # 6. Apply outer edge chamfer
    if chamfer_c is not None:

        chamfer_c = float(chamfer_c)

        if chamfer_c <= 0 or chamfer_c >= thickness / 2:
            raise ValueError("Invalid chamfer dimension.")

        outer_edges = flange.edges("%Circle").filter(
            lambda edge: abs(edge.radius() - od / 2) < 0.001
        )

        flange = outer_edges.chamfer(chamfer_c)

    return flange



def export_step(model, output_path):
    """Export solid model to STEP format."""

    os.makedirs(os.path.dirname(output_path), exist_ok=True)

    cq.exporters.export(
        model,
        output_path,
        exportType="STEP"
    )

    return output_path
