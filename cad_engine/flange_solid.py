
import cadquery as cq
import os
import math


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
    is_rtj = "RTJ" in style

    # 1. Basic validation
    if od <= 0 or thickness <= 0:
        raise ValueError("Invalid flange OD or thickness.")

    if holes <= 0 or hole_diameter <= 0:
        raise ValueError("Invalid bolt hole dimensions.")

    if pcd >= od:
        raise ValueError("PCD must be smaller than flange OD.")

    if not is_blind and (bore <= 0 or bore >= od):
        raise ValueError("Invalid bore diameter.")

    # 2. Create flange body
    flange = (
        cq.Workplane("XY")
        .circle(od / 2)
        .extrude(thickness)
    )

    # 3. Create Welding Neck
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

    # 4. Create central bore
    if not is_blind:

        bore_tool = (
            cq.Workplane("XY")
            .circle(bore / 2)
            .extrude(total_height + 2)
            .translate((0, 0, -1))
        )

        flange = flange.cut(bore_tool)

    # 5. Create actual bolt holes
    for i in range(holes):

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

    
    # 6. Create API 6A R53 RTJ groove
    # Reconstructed from original STEP geometry

    rtj_values = (
        rtj_pitch_diameter,
        rtj_groove_width,
        rtj_groove_depth
    )

    if is_rtj:

        if not all(v is not None for v in rtj_values):
            raise ValueError("RTJ groove dimensions are required.")

        pitch_diameter = float(rtj_pitch_diameter)
        groove_width = float(rtj_groove_width)
        groove_depth = float(rtj_groove_depth)

        # Reference STEP dimensions: 11 inch R53
        if abs(pitch_diameter - 323.85) > 0.5:
            raise ValueError("R53 pitch diameter must be 323.85 mm.")

        if abs(groove_depth - 7.9) > 0.1:
            raise ValueError("R53 groove depth must be 7.9 mm.")

        # Original STEP reference top face
        reference_top_z = 71.5

        # Actual model sealing face
        top_z = total_height

        # Shift original coordinates to model top face
        dz = top_z - reference_top_z

        def rz(radius, z):
            return (radius, z + dz)

        # Exact extracted STEP coordinates
        A = (166.8016718, 71.5)
        B = (167.41198048, 70.3974151)
        C = (164.73354439, 64.0874151)
        D = (163.9971405, 63.6)

        E = (159.8528595, 63.6)
        F = (159.11645561, 64.0874151)
        G = (156.43801952, 70.3974151)
        H = (157.0483282, 71.5)

        # Four R0.8 fillet arc midpoints
        M1 = (167.375505, 71.097428)
        M2 = (164.438690, 63.732891)
        M3 = (159.411310, 63.732891)
        M4 = (156.474495, 71.097428)

        # Build exact radial cross-section
        groove_profile = (
            cq.Workplane("XZ")

            # Extend cutter above sealing face
            .moveTo(*rz(A[0], A[1] + 0.05))

            .lineTo(*rz(*A))

            # Outer top R0.8 fillet
            .threePointArc(
                rz(*M1),
                rz(*B)
            )

            # Outer 23 degree sloping wall
            .lineTo(*rz(*C))

            # Outer bottom R0.8 fillet
            .threePointArc(
                rz(*M2),
                rz(*D)
            )

            # Bottom flat
            .lineTo(*rz(*E))

            # Inner bottom R0.8 fillet
            .threePointArc(
                rz(*M3),
                rz(*F)
            )

            # Inner 23 degree sloping wall
            .lineTo(*rz(*G))

            # Inner top R0.8 fillet
            .threePointArc(
                rz(*M4),
                rz(*H)
            )

            # Extend cutter above sealing face
            .lineTo(*rz(H[0], H[1] + 0.05))

            .close()
        )

        # Revolve around global Z axis
        groove_tool = groove_profile.revolve(
            360,
            (0, 0),
            (0, 1)
        )

        volume_before = flange.val().Volume()
        cutter_volume = groove_tool.val().Volume()

        # Cut actual annular R53 groove
        flange = flange.cut(groove_tool)

        volume_after = flange.val().Volume()

        print("========== R53 STEP PROFILE ==========")
        print("Pitch Diameter:", pitch_diameter)
        print("STEP Top Opening:", A[0] - H[0])
        print("Groove Depth:", groove_depth)
        print("Fillet Radius: 0.8 mm")
        print("Flank Angle: 23 degrees")
        print("Cutter Volume:", cutter_volume)
        print("Volume Removed:", volume_before - volume_after)
        print("Solid Valid:", flange.val().isValid())
        print("======================================")

        if volume_after >= volume_before:
            raise ValueError("R53 groove cutting failed.")

        if flange.val().isNull() or not flange.val().isValid():
            raise ValueError("RTJ groove CAD solid is invalid.")

    elif any(v is not None for v in rtj_values):

        raise ValueError(
            "RTJ dimensions supplied for a non-RTJ flange."
        )
    
    # 7. Apply outer edge chamfer
    # if chamfer_c is not None:

    #     chamfer_c = float(chamfer_c)

    #     if chamfer_c <= 0 or chamfer_c >= thickness / 2:
    #         raise ValueError("Invalid chamfer dimension.")

    #     outer_edges = flange.edges("%Circle").filter(
    #         lambda edge: abs(edge.radius() - od / 2) < 0.001
    #     )

    #     flange = outer_edges.parent.chamfer(chamfer_c)

    return flange


def export_step(model, output_path):
    """Export solid model to STEP format."""

    folder = os.path.dirname(output_path)

    if folder:
        os.makedirs(folder, exist_ok=True)

    cq.exporters.export(
        model,
        output_path,
        exportType="STEP"
    )

    return output_path
