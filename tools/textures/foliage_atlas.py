"""Atlas layout shared by the painter (foliage.py) and the modeller (blender/nature.py). No dependencies."""
ATLAS = 4096
GRID = 16  # layout unit = 256 px

# name: (col, row, width, height) in 256 px units, row counted from the TOP of the image
CELLS = {
    "mango": (0, 0, 4, 4),
    "ashoka": (4, 0, 4, 4),
    "banyan": (8, 0, 4, 4),
    "kadamba": (12, 0, 4, 4),
    "parijata": (0, 4, 4, 4),
    "palasha": (4, 4, 4, 4),
    "champak": (8, 4, 4, 4),
    "creeper": (12, 4, 4, 4),
    "coconut_frond": (0, 8, 8, 2),
    "parijata_blossom": (8, 8, 4, 4),
    "clump_banyan": (12, 8, 2, 2),
    "clump_kadamba": (14, 8, 2, 2),
    "banana_leaf": (0, 10, 4, 2),
    "clump_mango": (4, 10, 2, 2),
    "clump_ashoka": (6, 10, 2, 2),
    "clump_parijata": (12, 10, 2, 2),
    "clump_palasha": (14, 10, 2, 2),
    "clump_champak": (0, 12, 2, 2),
    "jasmine": (2, 12, 2, 2),
    "hibiscus": (4, 12, 2, 2),
    "tulsi": (6, 12, 2, 2),
    "fern": (8, 12, 2, 2),
    "grass": (10, 12, 2, 2),
    "reeds": (12, 12, 2, 2),
    "lotus_pad": (14, 12, 2, 2),
    "bed_white": (0, 14, 2, 2),
    "bed_red": (2, 14, 2, 2),
    "bed_yellow": (4, 14, 2, 2),
    "ashoka_bloom": (6, 14, 2, 2),
    "lotus_petal_pink": (8, 14, 1, 2),
    "lotus_petal_white": (9, 14, 1, 2),
    "lotus_petal_blue": (10, 14, 1, 2),
    "lotus_petal_red": (11, 14, 1, 2),
    "kadamba_ball": (12, 14, 1, 1),
    "parijata_flower": (12, 15, 1, 1),
    "champak_flower": (13, 14, 1, 1),
    "hibiscus_flower": (13, 15, 1, 1),
    "palm_trunk": (14, 14, 1, 1),
    "swatches": (14, 15, 1, 1),
    "banana_stem": (15, 14, 0.5, 2),
    "coconut_leaflet": (15.5, 14, 0.5, 2),
}

# 4 x 4 solid gradients inside "swatches", index = row * 4 + col, row from the top
SWATCHES = ["stem_green", "stem_brown", "stamen_gold", "pod_green",
            "banana_green", "banana_yellow", "banana_bract", "coconut_green",
            "coconut_brown", "mango_fruit", "fig_red", "twig",
            "calyx_dark", "petal_white", "straw", "moss"]


def cell_uv(name):
    """(u0, v0, u1, v1) with v measured UP from the bottom of the image (Blender convention)."""
    c, r, w, h = CELLS[name]
    return (c / GRID, 1 - (r + h) / GRID, (c + w) / GRID, 1 - r / GRID)


def swatch_uv(name):
    u0, v0, u1, v1 = cell_uv("swatches")
    i = SWATCHES.index(name)
    c, r = i % 4, i // 4
    du, dv = (u1 - u0) / 4, (v1 - v0) / 4
    pad = 0.22
    return (u0 + (c + pad) * du, v1 - (r + 1 - pad) * dv, u0 + (c + 1 - pad) * du, v1 - (r + pad) * dv)


def cell_table():
    out = {}
    for k in CELLS:
        u0, v0, u1, v1 = cell_uv(k)
        c, r, w, h = CELLS[k]
        out[k] = {"px": [int(c * 256), int(r * 256), int(w * 256), int(h * 256)],
                  "uv_gltf": [round(u0, 6), round(1 - v1, 6), round(u1, 6), round(1 - v0, 6)]}
    return out
