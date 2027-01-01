"""Each font of the line asks for a weight of its own, so that a watch never mixes two of them up.

Android's Typeface.create(font, weight, italic) remembers its answers by the font's place in memory, the weight and the slant. When a
watch changes its face, the fonts of the old one are freed, and a font of the new one can land on the same place: then the time stands
there in the letters of the face before (lab, 26 Dec 2026: 2 of 40 photos; other makers see it too, "wrong font on first apply").
With another weight the old answer does not fit. Each file holds one weight only, so the weight asked for changes nothing else, as long as it
is under 600 or less than 200 above the file's own (else Android paints it fat).
"""
import glob, os, re, struct

# There are more fonts than weights, so some share one. Only fonts that look alike do (lab, 27 Dec 2026: 1 of 467 photos had the letters of
# another face with the same weight, a narrow sports letter on the jewels): when it happens all the same, nobody sees it.
WEIGHT = {
    # one alone: the letters of most faces
    'jost_600': 'SEMI_BOLD', 'outfit_600': 'BOLD', 'archivo_700': 'EXTRA_BOLD', 'archivo_700_time': 'EXTRA_BOLD', 'archivo_black': 'BLACK',
    # typewriter
    'ibm_plex_mono_semibold': 'THIN', 'ibm_plex_mono_medium': 'THIN', 'ibm_plex_mono_regular': 'THIN',
    # plain
    'archivo_600': 'EXTRA_LIGHT', 'archivo_500': 'EXTRA_LIGHT', 'spacegrotesk_500': 'EXTRA_LIGHT',
    # elegant
    'marcellus_400': 'LIGHT', 'marcellus_regular': 'LIGHT', 'bodonimoda_600': 'LIGHT', 'bodonimoda_stamp': 'LIGHT', 'bodonimoda_400': 'LIGHT',
    'cormorant_garamond_medium_italic': 'LIGHT', 'cormorant_garamond_semibold_italic': 'LIGHT',
    # round and light
    'jost_500': 'NORMAL', 'jost_400': 'NORMAL', 'jost_300': 'NORMAL', 'outfit_300': 'NORMAL',
    # an old print letter: Morning Paper has it beside bodonimoda_600, so not LIGHT
    'oldstandard_700': 'NORMAL', 'oldstandard_400': 'NORMAL',
    # Golden Seam, Colour Fan (two of one family: two weights)
    'jost_650': 'BOLD', 'mincho_850': 'LIGHT', 'mincho_800': 'LIGHT', 'manrope_600': 'NORMAL', 'manrope_800': 'BOLD', 'barlowsemicondensed_700': 'MEDIUM',
    # narrow
    'bigshouldersdisplay_800': 'MEDIUM', 'bigshoulders_650': 'BLACK', 'barlowsc_700': 'MEDIUM', 'bigshouldersdisplay_600': 'MEDIUM', 'bigshouldersdisplay_400': 'MEDIUM',
    'sairasemicondensed_700': 'MEDIUM', 'sairasemicondensed_600': 'MEDIUM', 'barlow_condensed_bold': 'MEDIUM', 'barlow_condensed_semibold': 'MEDIUM',
    'barlowsemicondensed_500': 'MEDIUM', 'barlowsemicondensed_600': 'MEDIUM',
    # Mixing Desk: a pen; Railway: the narrow one stands beside barlowsemicondensed_700
    'marker_400': 'LIGHT', 'bigshoulders_rail': 'BLACK',
    # One Line: whole rings as letters, and the words beside them
    'oneline_600': 'MEDIUM',
    # Lanes: one figure in twelve waves; whichever the watch takes, it is the same figure
    **{f'lanes_{k}': 'NORMAL' for k in ('rest', *(f'w{i}' for i in range(8)), *(f's{i}' for i in range(4)))}, 'barlow_lanes': 'MEDIUM',
    # Lido: one figure in six waves, the same one dot smaller, the thin one of the night (beside jost_600)
    **{f'lido_{k}': 'NORMAL' for k in (*(f'w{i}' for i in range(6)), *(f'i{i}' for i in range(6)))}, 'lido_rest': 'LIGHT',
    # Neon Alley: figures that are bent from tubes, and the same in the wet street
    **{f'level_{k}': 'NORMAL' for k in 'agnhm'},
    **{f'neon_{k}': 'NORMAL' for k in ('t', 'c', 'g', 'h')}, **{f'neon_{k}': 'LIGHT' for k in ('line',)},
    # Top Plate: the narrow letter of the steps, the thin figures of the night
    'topplate_tall': 'BLACK', 'topplate_line': 'LIGHT',
    # Observatory: the brass line round the figures that are cut into the stone (beside barlow_condensed_semibold)
    'barlow_condensed_brass': 'BLACK',
    # Sea Window: the thin figures of the night
    'seawindow_line': 'LIGHT',
    # Metro: the thin figures of the night
    'metro_line': 'LIGHT',
    # Control Room: one letter with its two soft lights, the large figures, the thin ones of the night
    'control_t': 'MEDIUM', 'control_g': 'MEDIUM', 'control_h': 'MEDIUM', 'control_big': 'NORMAL', 'control_bigg': 'NORMAL', 'control_bigm': 'NORMAL', 'control_bigh': 'NORMAL', 'control_bigl': 'NORMAL', 'control_bigi': 'NORMAL', 'control_bigx': 'NORMAL', 'control_thin': 'LIGHT',
}

# A lane of their own for the fonts whose figures make no sense in another face: other sizes, pieces, boxes, rings, masks. In the lab of 1 Jan 2027, Neon Alley
# stood at night in the segments of Ghost, twice too large: nobody could read the time (1 of 108 photos). Android remembers the slant too. So these ask for
# ITALIC, and lane() writes into the font files that they ARE italic and as heavy as can be: then Android has nothing to slant and nothing to thicken.
LANE = {
    **{f'ghost_{k}': 'THIN' for k in ('t', 'big', *(f't{i}' for i in range(6)))}, **{f'ghost_{k}': 'EXTRA_LIGHT' for k in ('thin', 'line')},
    **{f'ghost_{k}': 'LIGHT' for k in ('s', *(f's{i}' for i in range(6)))},
    'cargo_box': 'NORMAL', 'cargo_line': 'MEDIUM', 'oneline_rings': 'SEMI_BOLD', 'level_o': 'BOLD',
    **{f'neon_m{i}': 'EXTRA_BOLD' for i in range(6)}, **{f'neon_r{i}': 'BLACK' for i in range(12)},
}


def lane(folder):
    """Marks the fonts of LANE in this folder (a copy that is being packed) as italic and 900 heavy. The letters stay as they are."""
    add = lambda b: sum(struct.unpack(f'>{(len(b) + 3) // 4}I', bytes(b) + bytes(-len(b) % 4))) & 0xffffffff
    for p in glob.glob(f'{folder}/*.ttf'):
        if os.path.basename(p)[:-4] not in LANE: continue
        b = bytearray(open(p, 'rb').read()); at = {}
        for i in range(12, 12 + 16 * struct.unpack_from('>H', b, 4)[0], 16):
            at[bytes(b[i:i + 4])] = i, *struct.unpack_from('>II', b, i + 8)
        put = lambda where, v: struct.pack_into('>H', b, where, v); get = lambda where: struct.unpack_from('>H', b, where)[0]
        os2, head = at[b'OS/2'][1], at[b'head'][1]
        put(os2 + 4, 900); put(os2 + 62, get(os2 + 62) & ~(1 << 6) | 1); put(head + 44, get(head + 44) | 2)
        struct.pack_into('>I', b, head + 8, 0)
        for k in (b'OS/2', b'head'): i, o, n = at[k]; struct.pack_into('>I', b, i + 4, add(b[o:o + n]))
        struct.pack_into('>I', b, head + 8, 0xB1B0AFBA - add(b) & 0xffffffff)
        open(p, 'wb').write(b)


def own_weights(xml):
    """The face's XML with a weight in each <Font>. A font that is not in the list stops the build: give it a weight above."""
    def one(m):
        family = re.search(r'\bfamily="([^"]+)"', m[0])
        if not family or family[1] == 'SYNC_TO_DEVICE' or re.search(r'\bweight="', m[0]):
            return m[0]
        if family[1] in LANE:
            return m[0].replace(family[0], f'{family[0]} weight="{LANE[family[1]]}" slant="ITALIC"', 1)
        return m[0].replace(family[0], f'{family[0]} weight="{WEIGHT[family[1]]}"', 1)
    return re.sub(r'<Font\b[^>]*>', one, xml)
