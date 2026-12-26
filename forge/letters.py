"""Each font of the line asks for a weight of its own, so that a watch never mixes two of them up.

Android's Typeface.create(font, weight, italic) remembers its answers by the font's place in memory, the weight and the slant. When a
watch changes its face, the fonts of the old one are freed, and a font of the new one can land on the same place: then the time stands
there in the letters of the face before (lab, 26 Dec 2026: 2 of 40 photos; other makers see it too, "wrong font on first apply").
With another weight the old answer does not fit. Each file holds one weight only, so the weight asked for changes nothing else, as long as it
is under 600 or less than 200 above the file's own (else Android paints it fat).
"""
import re

WEIGHT = {
    'jost_600': 'SEMI_BOLD', 'outfit_600': 'BOLD', 'archivo_700': 'EXTRA_BOLD', 'archivo_600': 'EXTRA_LIGHT', 'jost_500': 'MEDIUM', 'jost_400': 'NORMAL',
    'outfit_300': 'LIGHT', 'jost_300': 'THIN', 'archivo_500': 'THIN', 'bodonimoda_600': 'LIGHT', 'bodonimoda_400': 'EXTRA_LIGHT', 'spacegrotesk_500': 'THIN',
    'archivo_black': 'BLACK', 'bigshouldersdisplay_800': 'BLACK', 'bigshouldersdisplay_600': 'LIGHT', 'bigshouldersdisplay_400': 'THIN',
    'sairasemicondensed_700': 'BOLD', 'sairasemicondensed_600': 'MEDIUM', 'barlow_condensed_bold': 'EXTRA_BOLD', 'barlow_condensed_semibold': 'LIGHT',
    'marcellus_400': 'LIGHT', 'marcellus_regular': 'LIGHT', 'ibm_plex_mono_semibold': 'MEDIUM', 'ibm_plex_mono_medium': 'EXTRA_LIGHT', 'ibm_plex_mono_regular': 'THIN',
    'archivo_700_time': 'NORMAL', 'barlowsemicondensed_500': 'THIN', 'barlowsemicondensed_600': 'LIGHT',
    'cormorant_garamond_medium_italic': 'MEDIUM', 'cormorant_garamond_semibold_italic': 'THIN',
}


def own_weights(xml):
    """The face's XML with a weight in each <Font>. A font that is not in the list stops the build: give it a weight above."""
    def one(m):
        family = re.search(r'\bfamily="([^"]+)"', m[0])
        if not family or family[1] == 'SYNC_TO_DEVICE' or re.search(r'\bweight="', m[0]):
            return m[0]
        return m[0].replace(family[0], f'{family[0]} weight="{WEIGHT[family[1]]}"', 1)
    return re.sub(r'<Font\b[^>]*>', one, xml)
