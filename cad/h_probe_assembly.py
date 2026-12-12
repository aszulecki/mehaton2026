from pathlib import Path
from build123d import (
    Align,
    Axis,
    Box,
    BuildLine,
    BuildPart,
    BuildSketch,
    Circle,
    Color,
    Compound,
    Cylinder,
    Location,
    Plane,
    Rot,
    Solid,
    Spline,
    chamfer,
    export_step,
    sweep,
)

# ==============================================================================
# Parametric Near-Field Magnetic (H) Probe Assembly (All dimensions in mm)
# Origin: (0, 0, 0) at loop center; +Z is the sensitive axis (flat face normal)
# ==============================================================================
HEAD_OD = 44.0
HEAD_R = HEAD_OD / 2.0
HEAD_H = 10.0                  # Z = -5.0 .. +5.0
PEEK_WALL = 1.2                # Head outer skin wall thickness
HEAD_CAVITY_R = HEAD_R - PEEK_WALL  # 20.8 mm
HEAD_CAVITY_Z_MAX = HEAD_H / 2.0 - PEEK_WALL  # +3.8 mm
HEAD_Z_MIN = -HEAD_H / 2.0     # -5.0 mm
HEAD_Z_MAX = HEAD_H / 2.0      # +5.0 mm

STEM_OD = 32.0
STEM_R = STEM_OD / 2.0         # 16.0 mm (fits existing Ø32 H7 socket)
STEM_L = 40.0                  # Z = -45.0 .. -5.0
STEM_Z_TOP = HEAD_Z_MIN        # -5.0 mm
STEM_Z_BOT = STEM_Z_TOP - STEM_L  # -45.0 mm
DFLAT_OFFSET_Y = 12.5          # Flat parallel to XZ at Y = -12.5 (D-height = 28.5 mm)
STEM_BORE_D = 21.0             # Hollow core Ø21.0 -> 2.0 mm wall at D-flat
STEM_BORE_R = STEM_BORE_D / 2.0
STEM_REAR_WALL = 4.0           # Bulkhead wall at -Z end: Z = -45.0 .. -41.0
STEM_CORE_Z_BOT = STEM_Z_BOT + STEM_REAR_WALL  # -41.0 mm

TNC_OD = 14.0
TNC_R = TNC_OD / 2.0           # 7.0 mm
TNC_L = 18.0                   # Z = -63.0 .. -45.0
TNC_Z_TOP = STEM_Z_BOT         # -45.0 mm
TNC_Z_BOT = TNC_Z_TOP - TNC_L  # -63.0 mm
TNC_HEX_AF = 12.0              # 12 mm AF wrench hex (circumdiameter 13.856 mm <= 14.0)
TNC_BARREL_D = 11.1            # 7/16-28 UNEF nominal coupling OD
TNC_BORE_D = 8.3               # Female interface cavity

LOOP_MEAN_D = 25.0
LOOP_R = LOOP_MEAN_D / 2.0     # 12.5 mm
WIRE_D = 1.2
WIRE_R = WIRE_D / 2.0          # 0.6 mm
SHIELD_OD = 3.0
SHIELD_R_OUT = SHIELD_OD / 2.0 # 1.5 mm
SHIELD_ID = 1.8
SHIELD_R_IN = SHIELD_ID / 2.0  # 0.9 mm
GAP_WIDTH = 1.0                # Mandatory 1.0 mm gap at +Y (12 o'clock)
GAP_MENISCUS_R = 1.65          # Slight epoxy meniscus around the 1.0 mm gap
COAX_OD = 2.6                  # Internal 50 ohm PTFE coax feed (RG-316/50-ohm class)
COAX_R = COAX_OD / 2.0         # 1.3 mm

# Material densities (g/cm^3) for real B-Rep mass calculation
DENSITIES_G_CM3 = {
    "Loop_Cu": 8.96,       # Copper
    "Shield_Cu": 8.96,     # Copper
    "Gap": 1.20,           # Epoxy dielectric meniscus
    "Coax_Feed": 3.20,     # Effective 50 ohm PTFE/Cu coax
    "TNC": 8.50,           # Nickel-plated brass
    "Head_PEEK": 1.32,     # PEEK
    "Epoxy": 1.20,         # Potted epoxy
    "Stem_Dflat": 1.32,    # PEEK
}


def as_solid(shape):
    solids = shape.solids()
    assert len(solids) == 1, f"Expected 1 solid, got {len(solids)}"
    return solids[0]


# 1. Loop_Cu: Ø1.2 mm copper wire, mean Ø25.0 mm in Z=0, open break at -Y feed + feed pin
loop_torus = Solid.make_torus(LOOP_R, WIRE_R)
loop_break_cutter = Box(1.6, 3.2, 3.2).move(Location((1.4, -LOOP_R, 0.0)))
loop_feed_pin = Cylinder(
    WIRE_R, 1.5, align=(Align.CENTER, Align.CENTER, Align.MAX)
).move(Location((0.0, -LOOP_R, 0.0)))
loop_cu = as_solid((loop_torus - loop_break_cutter) + loop_feed_pin)
loop_cu.label = "Loop_Cu"
loop_cu.color = Color(0.92, 0.48, 0.22, 1.0)

# 2. Shield_Cu: Ø3.0 OD / Ø1.8 ID copper tube around loop, 1.0 mm gap at +Y, -Y feed bore
shield_outer = Solid.make_torus(LOOP_R, SHIELD_R_OUT)
shield_inner = Solid.make_torus(LOOP_R, SHIELD_R_IN)
gap_cutter = Box(GAP_WIDTH, 6.0, 6.0).move(Location((0.0, LOOP_R, 0.0)))
# Cut the 1.0 mm +Y gap BEFORE subtracting inner bore so there is no closed internal void
shield_open = shield_outer - gap_cutter
shield_port_bore = Cylinder(
    0.85, 1.6, align=(Align.CENTER, Align.CENTER, Align.MAX)
).move(Location((0.0, -LOOP_R, -0.4)))
shield_cu = as_solid(shield_open - shield_inner - shield_port_bore)
shield_cu.label = "Shield_Cu"
shield_cu.color = Color(0.76, 0.36, 0.14, 1.0)

# 3. Gap: distinct 1.0 mm dielectric/epoxy-meniscus slice at +Y around Loop_Cu
gap_torus = Solid.make_torus(LOOP_R, GAP_MENISCUS_R)
gap_slice = gap_torus & Box(GAP_WIDTH, 6.0, 6.0).move(Location((0.0, LOOP_R, 0.0)))
gap_solid = as_solid(gap_slice - loop_cu - shield_cu)
gap_solid.label = "Gap"
gap_solid.color = Color(0.95, 0.55, 0.05, 0.85)

# 4. Coax_Feed: 50 ohm PTFE coax from -Y shield port (0,-12.5,-1.5) inside stem to TNC (0,0,-45.0)
with BuildPart() as bp_coax:
    with BuildLine():
        Spline(
            (0.0, -LOOP_R, -2.0),
            (0.0, -9.8, -3.8),
            (0.0, -7.6, -5.5),
            (0.0, -4.5, -11.5),
            (0.0, -1.0, -24.0),
            (0.0, 0.0, -37.0),
            tangents=((0.0, 0.0, -1.0), (0.0, 0.0, -1.0)),
        )
    with BuildSketch(Plane(origin=(0.0, -LOOP_R, -2.0), z_dir=(0.0, 0.0, -1.0))):
        Circle(COAX_R)
    sweep()
coax_tail = Cylinder(
    COAX_R, 8.0, align=(Align.CENTER, Align.CENTER, Align.MAX)
).move(Location((0.0, 0.0, -37.0)))
coax_top_cap = Cylinder(
    COAX_R, 0.65, align=(Align.CENTER, Align.CENTER, Align.MIN)
).move(Location((0.0, -LOOP_R, -2.15)))
coax_feed = as_solid(bp_coax.part + coax_tail + coax_top_cap)
coax_feed.label = "Coax_Feed"
coax_feed.color = Color(0.94, 0.94, 0.92, 1.0)

# 5. Head_PEEK: open-backed PEEK cup Ø44.0 x 10.0, wall 1.2 mm
head_outer = Cylinder(
    HEAD_R, HEAD_H, align=(Align.CENTER, Align.CENTER, Align.CENTER)
)
head_front_edge = head_outer.edges().sort_by(Axis.Z)[-1]
head_outer = chamfer(head_front_edge, length=0.4)
head_cavity_cut = Cylinder(
    HEAD_CAVITY_R,
    HEAD_CAVITY_Z_MAX - HEAD_Z_MIN,
    align=(Align.CENTER, Align.CENTER, Align.MIN),
).move(Location((0.0, 0.0, HEAD_Z_MIN)))
head_peek = as_solid(head_outer - head_cavity_cut)
head_peek.label = "Head_PEEK"
head_peek.color = Color(0.82, 0.72, 0.55, 1.0)

# 6. Stem_Dflat: PEEK barrel Ø32.0 x 40.0 (Z=-45..-5), D-flat at Y=-12.5 (height 28.5 mm)
stem_cyl = Cylinder(
    STEM_R, STEM_L, align=(Align.CENTER, Align.CENTER, Align.MAX)
).move(Location((0.0, 0.0, STEM_Z_TOP)))
dflat_cutter = Box(40.0, 12.0, STEM_L + 2.0).move(
    Location((0.0, -(DFLAT_OFFSET_Y + 6.0), (STEM_Z_TOP + STEM_Z_BOT) / 2.0))
)
stem_core_cut = Cylinder(
    STEM_BORE_R,
    STEM_Z_TOP - STEM_CORE_Z_BOT,
    align=(Align.CENTER, Align.CENTER, Align.MIN),
).move(Location((0.0, 0.0, STEM_CORE_Z_BOT)))
stem_coax_port = Cylinder(
    COAX_R, STEM_REAR_WALL, align=(Align.CENTER, Align.CENTER, Align.MIN)
).move(Location((0.0, 0.0, STEM_Z_BOT)))
stem_dflat = as_solid(stem_cyl - dflat_cutter - stem_core_cut - stem_coax_port)
stem_dflat.label = "Stem_Dflat"
stem_dflat.color = Color(0.68, 0.58, 0.42, 1.0)

# 7. Epoxy: translucent potting filling head cavity + stem core, subtracting internals
epoxy_head = Cylinder(
    HEAD_CAVITY_R,
    HEAD_CAVITY_Z_MAX - HEAD_Z_MIN,
    align=(Align.CENTER, Align.CENTER, Align.MIN),
).move(Location((0.0, 0.0, HEAD_Z_MIN)))
epoxy_stem = Cylinder(
    STEM_BORE_R,
    STEM_Z_TOP - STEM_CORE_Z_BOT,
    align=(Align.CENTER, Align.CENTER, Align.MIN),
).move(Location((0.0, 0.0, STEM_CORE_Z_BOT)))
epoxy = as_solid(
    (epoxy_head + epoxy_stem) - shield_open - loop_cu - gap_solid - coax_feed
)
epoxy.label = "Epoxy"
epoxy.color = Color(0.72, 0.88, 0.96, 0.35)

# 8. TNC: female nickel-plated brass body Ø14.0 x 18.0 (Z=-63..-45) with 12 mm AF hex
tnc_seat = Cylinder(
    TNC_R, 1.2, align=(Align.CENTER, Align.CENTER, Align.MAX)
).move(Location((0.0, 0.0, TNC_Z_TOP)))
tnc_neck1 = Cylinder(
    5.75, 0.6, align=(Align.CENTER, Align.CENTER, Align.MAX)
).move(Location((0.0, 0.0, TNC_Z_TOP - 1.2)))
# Build exact 12.0 mm AF hex from 3 intersected boxes
hex_base = Cylinder(
    8.0, 4.0, align=(Align.CENTER, Align.CENTER, Align.MAX)
).move(Location((0.0, 0.0, TNC_Z_TOP - 1.8)))
for deg in (0.0, 60.0, 120.0):
    hex_base = hex_base & (
        Rot(0, 0, deg) * Box(TNC_HEX_AF, 20.0, 4.0)
    ).move(Location((0.0, 0.0, TNC_Z_TOP - 3.8)))
tnc_neck2 = Cylinder(
    5.2, 0.8, align=(Align.CENTER, Align.CENTER, Align.MAX)
).move(Location((0.0, 0.0, TNC_Z_TOP - 5.8)))
tnc_barrel = Cylinder(
    TNC_BARREL_D / 2.0, 11.4, align=(Align.CENTER, Align.CENTER, Align.MAX)
).move(Location((0.0, 0.0, TNC_Z_TOP - 6.6)))
tnc_barrel = chamfer(tnc_barrel.edges().sort_by(Axis.Z)[0], length=0.4)
tnc_cavity = Cylinder(
    TNC_BORE_D / 2.0, 10.5, align=(Align.CENTER, Align.CENTER, Align.MIN)
).move(Location((0.0, 0.0, TNC_Z_BOT)))
tnc_coax_bore = Cylinder(
    COAX_R, 7.5, align=(Align.CENTER, Align.CENTER, Align.MIN)
).move(Location((0.0, 0.0, TNC_Z_BOT + 10.5)))
tnc = as_solid(
    (tnc_seat + tnc_neck1 + hex_base + tnc_neck2 + tnc_barrel)
    - tnc_cavity
    - tnc_coax_bore
)
tnc.label = "TNC"
tnc.color = Color(0.78, 0.77, 0.72, 1.0)

# ==============================================================================
# Verification Assertions
# ==============================================================================
stem_bb = stem_dflat.bounding_box()
d_height = stem_bb.max.Y - stem_bb.min.Y
head_bb = head_peek.bounding_box()
tnc_bb = tnc.bounding_box()
gap_bb = gap_solid.bounding_box()

assert abs(d_height - 28.5) < 1e-4, f"D-height mismatch: {d_height}"
assert abs(stem_bb.max.X - stem_bb.min.X - 32.0) < 1e-4, "Stem OD mismatch"
assert abs(stem_bb.max.Z - stem_bb.min.Z - 40.0) < 1e-4, "Stem length mismatch"
assert abs(head_bb.max.X - head_bb.min.X - 44.0) < 1e-4, "Head OD mismatch"
assert abs(head_bb.max.Z - head_bb.min.Z - 10.0) < 1e-4, "Head height mismatch"
assert abs(tnc_bb.max.X - tnc_bb.min.X - 14.0) < 1e-4, "TNC OD mismatch"
assert abs(tnc_bb.max.Z - tnc_bb.min.Z - 18.0) < 1e-4, "TNC length mismatch"
assert abs(gap_bb.max.X - gap_bb.min.X - 1.0) < 1e-4, "Gap width mismatch"
assert abs((HEAD_R - HEAD_CAVITY_R) - 1.2) < 1e-4, "Head wall mismatch"
coax_stem_hit = coax_feed & stem_dflat
hit_vol = (
    0.0
    if coax_stem_hit is None
    else (
        coax_stem_hit.volume
        if hasattr(coax_stem_hit, "volume")
        else sum(s.volume for s in coax_stem_hit)
    )
)
assert hit_vol < 1e-5, f"Coax penetrates Stem_Dflat: {hit_vol}"

bodies = [loop_cu, shield_cu, gap_solid, coax_feed, tnc, head_peek, epoxy, stem_dflat]
total_mass_g = 0.0
print("=== H-Probe Metrology & Mass Budget ===")
for b in bodies:
    assert b.is_valid, f"{b.label} failed B-Rep validity check!"
    vol_mm3 = b.volume
    rho = DENSITIES_G_CM3[b.label]
    mass_g = (vol_mm3 / 1000.0) * rho
    total_mass_g += mass_g
    print(f"  {b.label:12s} | vol = {vol_mm3:9.2f} mm^3 | rho = {rho:.2f} g/cm^3 | mass = {mass_g:6.2f} g")
print(f"  TOTAL MASS   | {total_mass_g:.2f} g (target < 80.0 g)")
assert total_mass_g < 80.0, f"Total mass {total_mass_g:.2f} g exceeds 80 g target!"

# Assemble main compound
assembly = Compound(label="H_Probe_Assembly", children=bodies)

# Export exploded view along Z: TNC, stem, epoxy, loop+shield(+gap+coax), PEEK cap
def moved(solid, dz):
    s = solid.moved(Location((0.0, 0.0, dz)))
    s.label = solid.label
    s.color = solid.color
    return s

exploded_children = [
    moved(tnc, -70.0),         # Z = -133 .. -115
    moved(stem_dflat, -60.0),  # Z = -105 .. -65
    moved(epoxy, -12.0),       # Z = -53 .. -8.2
    moved(coax_feed, 45.0),    # Z = 0 .. +43.4
    moved(shield_cu, 45.0),    # Z = +43.4 .. +46.5
    moved(loop_cu, 45.0),      # Z = +43.4 .. +45.6
    moved(gap_solid, 45.0),    # Z = +43.35 .. +46.65
    moved(head_peek, 65.0),    # Z = +60 .. +70
]
exploded_assembly = Compound(label="H_Probe_Exploded_Z", children=exploded_children)
exploded_path = Path(r"c:\Users\gitow\Documents\mehaton\cad\h_probe_exploded.step")
export_step(exploded_assembly, str(exploded_path))
print(f"Exported exploded STEP: {exploded_path}")

# Export YZ half-section STEP (keep X >= 0.0) showing the 1.0 mm +Y gap & -Y coax feed
yz_half_box = Box(60.0, 60.0, 90.0).move(Location((30.0, 0.0, -28.0)))
yz_section_children = []
for b in bodies:
    cut_part = b & yz_half_box
    if cut_part is None:
        continue
    cut_solids = cut_part.solids() if hasattr(cut_part, "solids") else [cut_part]
    for idx, cs in enumerate(cut_solids):
        cs.label = b.label if len(cut_solids) == 1 else f"{b.label}_{idx + 1}"
        cs.color = b.color
        yz_section_children.append(cs)
yz_section_assembly = Compound(label="H_Probe_YZ_Section", children=yz_section_children)
yz_section_path = Path(r"c:\Users\gitow\Documents\mehaton\cad\h_probe_yz_section.step")
export_step(yz_section_assembly, str(yz_section_path))
print(f"Exported YZ section STEP: {yz_section_path}")

part = assembly
