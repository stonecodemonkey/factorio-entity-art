"""Worn metal and paint for Blender, made only from Blender's own nodes.

Used by kit.py. No pictures or downloads: the wear follows the shape.
Layers, from the bottom up:

  1. base colour, patchy
  2. rust streaks running down the sides
  3. rust, then bare metal, on outer edges and in scattered chips
  4. dark grime in corners and gaps, and near the ground

Edges are found with Blender's Bevel node, which only works in Cycles renders.
Colours are linear, not the values a colour picker shows.
"""
import bpy

RUST = (0.17, 0.058, 0.016)
GRIME = (0.009, 0.006, 0.004)

CHIPPED = (0.46, 0.42, 0.36)       # metal showing through chipped paint

# Every surface is weathered paint or bare weathered metal. Nothing is glossy.
# type, colour, colour of the darker patches, how far wear reaches in from an edge
KINDS = {
    "paint": ("paint", (0.050, 0.170, 0.165), (0.026, 0.070, 0.064), 0.22),
    "panel": ("paint", (0.050, 0.170, 0.165), (0.026, 0.070, 0.064), 0.05),    # small parts
    "dark": ("paint", (0.058, 0.056, 0.046), (0.024, 0.021, 0.016), 0.11),
    "plate": ("paint", (0.058, 0.056, 0.046), (0.024, 0.021, 0.016), 0.05),
    "mustard": ("paint", (0.340, 0.185, 0.036), (0.150, 0.074, 0.018), 0.15),
    "ochre": ("paint", (0.330, 0.150, 0.022), (0.130, 0.052, 0.012), 0.05),
    "oxide": ("paint", (0.165, 0.062, 0.040), (0.068, 0.030, 0.021), 0.15),
    "oxide_part": ("paint", (0.165, 0.062, 0.040), (0.068, 0.030, 0.021), 0.05),
    "soot": ("paint", (0.020, 0.017, 0.014), (0.009, 0.008, 0.007), 0.02),
    "hot_metal": ("metal", (0.210, 0.160, 0.130), (0.085, 0.056, 0.042), 0.11),
    "weld": ("metal", (0.330, 0.265, 0.205), (0.130, 0.070, 0.042), 0.03),
    "scorch": ("paint", (0.040, 0.021, 0.013), (0.085, 0.034, 0.014), 0.0),
    "gunmetal": ("paint", (0.072, 0.080, 0.074), (0.034, 0.036, 0.032), 0.06),     # one dark working colour
    "casting": ("paint", (0.245, 0.245, 0.225), (0.165, 0.155, 0.132), 0.07),      # the pale grey of big castings
    "old_teal": ("paint", (0.050, 0.118, 0.112), (0.030, 0.056, 0.052), 0.05),      # what is left of the teal
    "insulator": ("paint", (0.230, 0.066, 0.036), (0.120, 0.036, 0.022), 0.0),      # brown ceramic, dull, no metal under it
    "iron": ("metal", (0.215, 0.200, 0.180), (0.085, 0.070, 0.056), 0.05),          # darker than steel
    "car_red": ("paint", (0.175, 0.046, 0.032), (0.098, 0.031, 0.023), 0.10),       # heavy-haul car: primer, kept in working order
    "car_part": ("paint", (0.175, 0.046, 0.032), (0.098, 0.031, 0.023), 0.04),
    "car_yellow": ("paint", (0.340, 0.175, 0.026), (0.190, 0.090, 0.016), 0.03),
    "engine": ("paint", (0.300, 0.290, 0.250), (0.205, 0.190, 0.155), 0.05),        # the diesel: warm pale grey
    "engine_part": ("paint", (0.190, 0.185, 0.165), (0.120, 0.112, 0.096), 0.035),
    "slate": ("paint", (0.112, 0.118, 0.124), (0.068, 0.071, 0.074), 0.06),         # its generator
    "slate_part": ("paint", (0.074, 0.078, 0.082), (0.044, 0.046, 0.048), 0.035),
    "air_pipe": ("metal", (0.330, 0.318, 0.292), (0.215, 0.200, 0.176), 0.03),      # drawn aluminium, gone dull
    "head_cover": ("paint", (0.360, 0.345, 0.295), (0.250, 0.230, 0.185), 0.03),    # paler, to be seen between the pipes
    "head_rod": ("metal", (0.520, 0.490, 0.430), (0.330, 0.300, 0.250), 0.03),
    "rubber": ("paint", (0.026, 0.025, 0.024), (0.015, 0.014, 0.013), 0.0),         # hoses, filters, dark openings: no rust
    "burnt": ("metal", (0.200, 0.128, 0.088), (0.082, 0.062, 0.070), 0.05),         # exhausts, stained by heat
    "red": ("paint", (0.260, 0.024, 0.014), (0.100, 0.014, 0.009), 0.03),
    "steel": ("metal", (0.500, 0.460, 0.395), (0.200, 0.165, 0.125), 0.11),
    "copper": ("metal", (0.470, 0.215, 0.108), (0.190, 0.084, 0.046), 0.11),
}

# How rough and speckled a surface is, from 0 to 1. Everything not named here is 1.
# Drawn pipes are smooth, so they shade evenly from light to dark.
GRAIN = {"copper": 0.25, "hot_metal": 0.5, "casting": 0.30, "insulator": 0.2,
         "engine": 0.30, "engine_part": 0.35, "slate": 0.35, "slate_part": 0.35, "air_pipe": 0.20, "burnt": 0.45,
         "head_cover": 0.25, "head_rod": 0.20, "rubber": 0.10}

# Calmer surfaces: how much of the usual blotches and of the usual rust streaks they get.
# Everything not named here gets all of both.
CALM = {"casting": (0.55, 0.90), "gunmetal": (0.70, 0.40), "old_teal": (0.80, 0.70), "insulator": (0.60, 0.0),
        "car_red": (0.65, 0.30), "car_part": (0.65, 0.30), "car_yellow": (0.60, 0.25),
        "engine": (0.55, 0.45), "engine_part": (0.60, 0.40), "slate": (0.60, 0.35), "slate_part": (0.60, 0.35), "air_pipe": (0.50, 0.15),
        "head_cover": (0.45, 0.25), "head_rod": (0.40, 0.0), "rubber": (0.50, 0.0)}

# How much of the grime in corners and gaps a surface gets. Everything not named here gets all of it.
GRIMY = {"head_cover": 0.35, "head_rod": 0.30, "engine": 0.75, "engine_part": 0.65}

# Metal that must not shine: how much duller than usual, from 0 to 1.
DULL = {"air_pipe": 0.55, "head_rod": 0.40}


class Graph:
    """Small helpers, so the recipe below reads from top to bottom."""

    def __init__(self, tree):
        self.nodes, self.links = tree.nodes, tree.links

    def node(self, kind, **settings):
        node = self.nodes.new(kind)
        for key, value in settings.items():
            setattr(node, key, value)
        return node

    def put(self, value, socket):
        if isinstance(value, bpy.types.NodeSocket):
            self.links.new(value, socket)
        else:
            socket.default_value = value

    def math(self, operation, a, b=0.0):
        node = self.node("ShaderNodeMath", operation=operation, use_clamp=operation != "SUBTRACT")
        self.put(a, node.inputs[0])
        self.put(b, node.inputs[1])
        return node.outputs[0]

    def ramp(self, value, low, high):
        """0 below low, 1 above high, smooth between. Works reversed too."""
        node = self.node("ShaderNodeMapRange", interpolation_type="SMOOTHSTEP")
        flip = low > high
        for name, v in (("Value", value), ("From Min", min(low, high)), ("From Max", max(low, high)),
                        ("To Min", float(flip)), ("To Max", float(not flip))):
            self.put(v, node.inputs[name])
        return node.outputs[0]

    def noise(self, position, scale, detail=4.0, stretch=None):
        if stretch:
            mapping = self.node("ShaderNodeMapping")
            self.put(position, mapping.inputs["Vector"])
            mapping.inputs["Scale"].default_value = stretch
            position = mapping.outputs[0]
        node = self.node("ShaderNodeTexNoise")
        self.put(position, node.inputs["Vector"])
        node.inputs["Scale"].default_value = scale
        node.inputs["Detail"].default_value = detail
        return node.outputs[0]

    def mix(self, amount, a, b):
        """Colour a where amount is 0, colour b where it is 1."""
        node = self.node("ShaderNodeMix", data_type="RGBA")
        self.put(amount, node.inputs[0])
        for value, socket in ((a, node.inputs[6]), (b, node.inputs[7])):
            self.put((*value, 1) if isinstance(value, tuple) else value, socket)
        return node.outputs[2]


def worn(name):
    kind, base, patch, reach = KINDS[name]
    painted = kind == "paint"
    grain = GRAIN.get(name, 1.0)
    blotches, streaks = CALM.get(name, (1.0, 1.0))
    mat = bpy.data.materials.new(name)
    g = Graph(mat.node_tree)
    bsdf = next(n for n in mat.node_tree.nodes if n.type == "BSDF_PRINCIPLED")

    where = g.node("ShaderNodeTexCoord").outputs["Object"]
    split = g.node("ShaderNodeSeparateXYZ")
    g.put(where, split.inputs[0])
    height = split.outputs[2]
    geometry = g.node("ShaderNodeNewGeometry")
    facing = g.node("ShaderNodeSeparateXYZ")
    g.put(geometry.outputs["Normal"], facing.inputs[0])

    patches = g.noise(where, 2.2)
    medium = g.noise(where, 7.0)
    fine = g.noise(where, 18.0, 6.0)

    # Outer edges: a rounded copy of the surface direction differs from the real one there.
    bevel = g.node("ShaderNodeBevel", samples=8)
    bevel.inputs["Radius"].default_value = reach
    dot = g.node("ShaderNodeVectorMath", operation="DOT_PRODUCT")
    g.put(bevel.outputs[0], dot.inputs[0])
    g.put(geometry.outputs["Normal"], dot.inputs[1])
    edge = g.ramp(dot.outputs["Value"], 0.998, 0.93)

    # Corners and gaps: places that see little open sky.
    cavity_node = g.node("ShaderNodeAmbientOcclusion", samples=8)
    cavity_node.inputs["Distance"].default_value = 0.6
    cavity = g.ramp(cavity_node.outputs["AO"], 0.92, 0.45)
    gap_node = g.node("ShaderNodeAmbientOcclusion", samples=8)
    gap_node.inputs["Distance"].default_value = 0.10
    gap = g.ramp(gap_node.outputs["AO"], 0.80, 0.35)

    # 1. Patchy base
    large = g.ramp(patches, 0.38, 0.60)
    if blotches < 1:
        large = g.math("MULTIPLY", large, blotches)
    colour = g.mix(large, base, patch)
    colour = g.mix(g.math("MULTIPLY", g.ramp(fine, 0.46, 0.60), 0.65 * grain), colour, patch)

    # 2. Streaks: noise stretched downward, only on upright sides
    streak = g.ramp(g.noise(where, 1.0, 3.0, (9.0, 9.0, 0.9)), 0.47, 0.60)
    upright = g.ramp(facing.outputs[2], 0.6, 0.2)
    colour = g.mix(g.math("MULTIPLY", g.math("MULTIPLY", streak, upright), (0.9 if painted else 0.35) * streaks), colour, RUST)

    # 3. Chips: likely at edges, rare elsewhere. Rust shows around the bare metal.
    chance = g.math("ADD", g.math("MULTIPLY", edge, 0.24),
                    g.math("ADD", g.math("MULTIPLY", medium, 0.6), g.math("MULTIPLY", fine, 0.4)))
    start = 0.63 if painted else 0.67
    rust = g.ramp(chance, start, start + 0.05)
    bare = g.ramp(chance, start + 0.06, start + 0.10)
    colour = g.mix(rust, colour, RUST)
    colour = g.mix(bare, colour, CHIPPED if painted else base)

    # 4. Grime in corners, near the ground, and a thin uneven film everywhere
    low = g.math("MULTIPLY", g.ramp(height, 0.50, 0.05), 0.45)
    film = g.math("MULTIPLY", g.ramp(medium, 0.45, 0.62), 0.55 * blotches)
    dirt = g.math("MAXIMUM", g.math("MULTIPLY", cavity, 0.97), g.math("MAXIMUM", low, film))
    dirt = g.math("MAXIMUM", dirt, gap)
    if name in GRIMY:
        dirt = g.math("MULTIPLY", dirt, GRIMY[name])
    colour = g.mix(dirt, colour, GRIME)
    g.put(colour, bsdf.inputs["Base Color"])

    # Bare metal is metallic with a soft, wide highlight. Paint, rust and grime are dull.
    rust_only = g.math("SUBTRACT", rust, bare)
    shiny = bare if painted else g.math("SUBTRACT", 1.0, rust_only)
    clean = g.math("SUBTRACT", 1.0, dirt)
    shiny = g.math("MULTIPLY", shiny, clean)
    if name in DULL:
        shiny = g.math("MULTIPLY", shiny, 1 - DULL[name])
    g.put(shiny, bsdf.inputs["Metallic"])
    g.put(g.math("SUBTRACT", 0.88, g.math("MULTIPLY", shiny, 0.33)), bsdf.inputs["Roughness"])
    bsdf.inputs["Specular IOR Level"].default_value = 0.25

    # Dents: uneven light on flat faces
    bump = g.node("ShaderNodeBump")
    bump.inputs["Strength"].default_value = 0.9 * grain
    bump.inputs["Distance"].default_value = 0.05
    g.put(g.math("ADD", g.math("MULTIPLY", medium, 0.6), g.math("MULTIPLY", fine, 0.4)),
          bump.inputs["Height"])
    g.put(bump.outputs[0], bsdf.inputs["Normal"])
    return mat


def liquid(name):
    """Dark sludge with paler scum in rings, as if stirred around the middle. Dull."""
    mat = bpy.data.materials.new(name)
    g = Graph(mat.node_tree)
    bsdf = next(n for n in mat.node_tree.nodes if n.type == "BSDF_PRINCIPLED")
    where = g.node("ShaderNodeTexCoord").outputs["Object"]
    # Stretch the noise around the middle: direction changes it slowly, distance quickly.
    flat = g.node("ShaderNodeVectorMath", operation="MULTIPLY")
    g.put(where, flat.inputs[0])
    flat.inputs[1].default_value = (1, 1, 0)
    direction = g.node("ShaderNodeVectorMath", operation="NORMALIZE")
    g.put(flat.outputs[0], direction.inputs[0])
    distance = g.node("ShaderNodeVectorMath", operation="LENGTH")
    g.put(flat.outputs[0], distance.inputs[0])
    lift = g.node("ShaderNodeCombineXYZ")
    far = g.node("ShaderNodeMath", operation="MULTIPLY")
    g.put(distance.outputs["Value"], far.inputs[0])
    far.inputs[1].default_value = 9.0
    g.put(far.outputs[0], lift.inputs[2])
    swirl = g.node("ShaderNodeVectorMath", operation="ADD")
    g.put(direction.outputs[0], swirl.inputs[0])
    g.put(lift.outputs[0], swirl.inputs[1])
    scum = g.math("MULTIPLY", g.ramp(g.noise(swirl.outputs[0], 1.3, 5.0), 0.46, 0.68), 0.6)
    g.put(g.mix(scum, (0.016, 0.019, 0.008), (0.085, 0.082, 0.034)), bsdf.inputs["Base Color"])
    bsdf.inputs["Roughness"].default_value = 0.6
    bump = g.node("ShaderNodeBump")
    bump.inputs["Distance"].default_value = 0.03
    g.put(g.noise(where, 6.0), bump.inputs["Height"])
    g.put(bump.outputs[0], bsdf.inputs["Normal"])
    return mat


# --- hot things --------------------------------------------------------------
# Cold is the normal state. set_control("HEAT", 0 to 1) heats everything at once.

DULL_RED = (0.30, 0.012, 0.002)
ORANGE = (1.25, 0.23, 0.018)
YELLOW = (2.40, 0.95, 0.20)


def control(g, name):
    """A number inside a material that a script can change later."""
    node = g.node("ShaderNodeValue", label=name)
    node.outputs[0].default_value = 0.0
    return node.outputs[0]


def set_control(name, value):
    for mat in bpy.data.materials:
        for node in mat.node_tree.nodes if mat.node_tree else ():
            if node.label == name:
                node.outputs[0].default_value = value


def heat_colour(g, heat):
    """Black, then dull red, orange and yellow as heat goes from 0 to 1."""
    colour = g.mix(g.ramp(heat, 0.12, 0.45), (0.0, 0.0, 0.0), DULL_RED)
    colour = g.mix(g.ramp(heat, 0.42, 0.82), colour, ORANGE)
    return g.mix(g.ramp(heat, 0.82, 1.0), colour, YELLOW)


def hot(name):
    """Weathered metal, or coals, that glow unevenly when heated."""
    coals = name == "coals"
    mat = worn("soot" if coals else name)
    mat.name = name
    g = Graph(mat.node_tree)
    bsdf = next(n for n in mat.node_tree.nodes if n.type == "BSDF_PRINCIPLED")
    where = g.node("ShaderNodeTexCoord").outputs["Object"]
    uneven = g.noise(where, 9.0 if coals else 3.0)
    low, spread = (0.05, 1.5) if coals else (0.12, 1.15)
    heat = g.math("MULTIPLY", control(g, "HEAT"), g.math("ADD", low, g.math("MULTIPLY", uneven, spread)))
    if not coals:       # cooler where the surface turns away, so round pipes look round
        edge = g.node("ShaderNodeLayerWeight")
        edge.inputs["Blend"].default_value = 0.5
        heat = g.math("MULTIPLY", heat, g.math("SUBTRACT", 1.06, g.math("MULTIPLY", edge.outputs["Facing"], 0.62)))
    g.put(heat_colour(g, heat), bsdf.inputs["Emission Color"])
    bsdf.inputs["Emission Strength"].default_value = 1.0
    return mat


def fire(name):
    """Flames on a flat sheet, 1 wide and 1 high. Only the camera sees them.

    FIRE_X and FIRE_Y move through the noise. Going around a circle brings the
    fire back to where it began, so the frames loop.
    """
    mat = bpy.data.materials.new(name)
    tree = mat.node_tree
    tree.nodes.clear()
    g = Graph(tree)
    split = g.node("ShaderNodeSeparateXYZ")
    g.put(g.node("ShaderNodeTexCoord").outputs["Object"], split.inputs[0])
    across, up = split.outputs[0], split.outputs[2]

    def plain(operation, a, b):         # math without limiting the result to 0..1
        node = g.node("ShaderNodeMath", operation=operation)
        g.put(a, node.inputs[0])
        g.put(b, node.inputs[1])
        return node.outputs[0]
    place = g.node("ShaderNodeCombineXYZ")
    g.put(plain("MULTIPLY", across, 5.5), place.inputs[0])
    g.put(control(g, "FIRE_X"), place.inputs[1])
    g.put(plain("MULTIPLY", up, 2.0), place.inputs[2])
    noise = g.node("ShaderNodeTexNoise", noise_dimensions="4D")
    g.put(place.outputs[0], noise.inputs["Vector"])
    g.put(control(g, "FIRE_Y"), noise.inputs["W"])
    noise.inputs["Scale"].default_value = 1.0
    noise.inputs["Detail"].default_value = 3.0
    side = plain("MULTIPLY", plain("ABSOLUTE", across, 0), 0.45)
    flame = plain("SUBTRACT", plain("SUBTRACT", plain("ADD", plain("MULTIPLY", noise.outputs[0], 1.5), 0.15),
                                    plain("MULTIPLY", up, 0.75)), side)
    colour = heat_colour(g, g.ramp(flame, 0.20, 0.95))
    path = g.node("ShaderNodeLightPath")
    light = g.node("ShaderNodeEmission")
    g.put(colour, light.inputs["Color"])
    g.put(plain("MULTIPLY", path.outputs["Is Camera Ray"], control(g, "FIRE")), light.inputs["Strength"])
    both = g.node("ShaderNodeAddShader")
    g.links.new(g.node("ShaderNodeBsdfTransparent").outputs[0], both.inputs[0])
    g.links.new(light.outputs[0], both.inputs[1])
    g.links.new(both.outputs[0], g.node("ShaderNodeOutputMaterial").inputs["Surface"])
    return mat
