package com.dialed.app.catalog

/** Made by tools/colours.py. Do not change by hand. */
internal object Shades {
    /** For each colour: the faces that can wear it, its star first, then the strongest, and the look that does it. */
    val LOOKS: Map<String, String> = mapOf(
        "BLACK" to "lucent_nightwatch look=0|lucent_pearls look=0|lucent_herringbone look=3|lucent_words look=1|lucent_blossom look=0|lucent_necklace look=0|lucent_soleil tone=10;finish=2|lucent_linen look=3|lucent_ribbon look=0|lucent_circuit look=0|lucent_velvet look=1|lucent_runway look=0|lucent_scales look=0|lucent_sunray look=3|lucent_summit look=0|lucent_pendulums look=0|lucent_garden look=0|lucent_tape look=0|lucent_pleat look=3|lucent_windowpane look=2|lucent_betta look=0|lucent_groove look=0|lucent_selene tone=1;side=1|lucent_map look=0|lucent_midnight look=0|lucent_paper look=2|lucent_magnolia look=0|lucent_butterfly look=4|lucent_library look=3|lucent_lantern look=0|lucent_aperture look=0|lucent_lightning look=0|lucent_serpent look=0|lucent_insomnia look=0|lucent_nightdrive look=0|lucent_turbine look=1|lucent_cablecar look=3|lucent_regatta look=3|lucent_blacktie look=0|lucent_flip look=0|lucent_birdseye look=1|lucent_raven look=3|lucent_cockpit look=0|lucent_spiral look=1|lucent_goldenseam look=1|lucent_tourbillon tone=2|lucent_chalkstripe look=1|lucent_rope look=2|lucent_rally look=0|lucent_gt tone=1;lume=0|lucent_denim look=1",
        "GREY" to "lucent_gt tone=5;lume=0|lucent_soleil tone=3;finish=2|lucent_flannel look=0|lucent_poise room=1|lucent_camel look=1|lucent_nightwatch look=3|lucent_doctor look=2|lucent_prism look=3|lucent_stonegarden look=3|lucent_ghost look=0|lucent_turbine look=0|lucent_herringbone look=0|lucent_aperture look=1|lucent_topplate look=0|lucent_cockpit look=1|lucent_daylight look=1|lucent_abyss tone=1;lume=0|lucent_regatta look=2",
        "WHITE" to "lucent_summit look=3|lucent_words look=2|lucent_pearls look=1|lucent_map look=1|lucent_circuit look=3|lucent_pendulums look=4|lucent_paper look=0|lucent_veranda look=0|lucent_spiral look=0|lucent_elixir look=0|lucent_cablecar look=4|lucent_tape look=4|lucent_jewelbox look=1|lucent_magnolia look=1|lucent_poise room=0|lucent_morningpaper look=2",
        "CREAM" to "lucent_spiral look=3|lucent_words look=0|lucent_scales look=4|lucent_summit look=1|lucent_cablecar look=0|lucent_garden look=1|lucent_nightdrive look=1|lucent_morningpaper look=0|lucent_linen look=0|lucent_magnolia look=1",
        "GOLD" to "lucent_straw look=0|lucent_poise room=3|lucent_linen look=1|lucent_soleil tone=5;finish=2|lucent_camel look=3|lucent_peacock look=3|lucent_sherwani look=0|lucent_silk look=3|lucent_collector look=2|lucent_nightwatch look=2|lucent_stonegarden look=2|lucent_railway look=2|lucent_facet look=3|lucent_frontdesk look=2|lucent_skyline look=3|lucent_blacktie look=3|lucent_chateau look=1|lucent_topplate look=2|lucent_mixingdesk look=0|lucent_observatory look=2|lucent_spiral look=3|lucent_goldenseam look=1|lucent_flip look=0|lucent_serpent look=3",
        "BROWN" to "lucent_rally look=3|lucent_soleil tone=7;finish=2|lucent_tweed look=0|lucent_herringbone look=1|lucent_denim look=2|lucent_runway look=2|lucent_straw look=0|lucent_chalkstripe look=2|lucent_camel look=0|lucent_frontdesk look=0|lucent_glencheck look=1|lucent_donut look=1|lucent_abyss tone=4;lume=0|lucent_rope look=3|lucent_library look=1|lucent_eclipse look=1|lucent_map look=4|lucent_selene tone=2;side=1|lucent_butterfly look=1|lucent_raven look=3",
        "ORANGE" to "lucent_tempo look=1|lucent_soleil tone=4;finish=2|lucent_swing look=1|lucent_corduroy look=0|lucent_opal look=2|lucent_tweed look=3|lucent_doctor look=0|lucent_breeze look=1|lucent_fluff look=1|lucent_tunnel look=3|lucent_canyon look=3|lucent_lanes look=1|lucent_record look=2|lucent_rope look=0",
        "RED" to "lucent_soleil tone=2;finish=2|lucent_denim look=3|lucent_silk look=2|lucent_pleat look=0|lucent_tempo look=0|lucent_straw look=2|lucent_blueprint look=2|lucent_groove look=3|lucent_sunray look=2|lucent_windowpane look=3|lucent_peacock look=2|lucent_birdseye look=3|lucent_knot look=3|lucent_railway look=0|lucent_flurry look=3|lucent_abyss tone=3;lume=0|lucent_sherwani look=2|lucent_houndstooth look=2|lucent_glencheck look=2|lucent_crane look=1|lucent_tourbillon tone=4|lucent_gt tone=4;lume=0|lucent_rally look=2|lucent_tartan look=3|lucent_neonalley look=0|lucent_nightsky look=2|lucent_blacktie look=2|lucent_worldtime look=1|lucent_skyline look=2|lucent_collector look=1|lucent_ramen look=2|lucent_filament gas=4|lucent_velodrome look=2|lucent_theatre look=0|lucent_zip look=2|lucent_record look=0|lucent_eclipse look=3|lucent_raven look=1|lucent_tape look=2|lucent_serpent look=1|lucent_flip look=1|lucent_butterfly look=2|lucent_garden look=4",
        "PINK" to "lucent_donut look=0|lucent_poise room=5|lucent_veranda look=1|lucent_flurry look=1|lucent_swing look=0|lucent_observatory look=3|lucent_lido look=1|lucent_buddy look=2|lucent_kaleido look=2|lucent_typist look=2|lucent_weave look=3|lucent_pebbles look=3|lucent_firstsnow look=1|lucent_harbor look=2|lucent_swirl look=2|lucent_pinball look=1|lucent_saturn look=2|lucent_passport look=2|lucent_canyon look=0|lucent_whale look=2|lucent_prism look=2|lucent_theatre look=3|lucent_zip look=0|lucent_lightning look=2|lucent_magnolia look=0|lucent_paper look=3|lucent_lantern look=2|lucent_garden look=0",
        "PURPLE" to "lucent_tunnel look=2|lucent_soleil tone=8;finish=2|lucent_fluff look=0|lucent_abyss tone=5;lume=0|lucent_elixir look=3|lucent_knot look=2|lucent_velvet look=4|lucent_eightstones look=3|lucent_breeze look=3|lucent_passport look=1|lucent_lighthouse look=3|lucent_filament gas=2|lucent_whale look=2|lucent_still look=2|lucent_selene tone=4;side=0|lucent_neonalley look=3|lucent_ribbon look=4|lucent_buddy look=3|lucent_serpent look=2|lucent_midnight look=3|lucent_pendulums look=3|lucent_garden look=2|lucent_betta look=1",
        "NAVY" to "lucent_regatta look=0|lucent_buddy look=1|lucent_soleil tone=0;finish=1|lucent_pleat look=2|lucent_groove look=2|lucent_blossom look=1|lucent_flip look=2|lucent_denim look=0|lucent_blueprint look=0|lucent_sunray look=1|lucent_corduroy look=2|lucent_flannel look=1|lucent_cupola look=3|lucent_herringbone look=2|lucent_straw look=3|lucent_silk look=1|lucent_tunnel look=1|lucent_nightdrive look=3|lucent_peacock look=1|lucent_tweed look=2|lucent_windowpane look=1|lucent_nightsky look=0|lucent_velvet look=3|lucent_metro look=1|lucent_birdseye look=0|lucent_doctor look=3|lucent_cockpit look=2|lucent_camel look=2|lucent_worldtime look=0|lucent_aperture look=3|lucent_crane look=2|lucent_runway look=3|lucent_turbine look=3|lucent_tourbillon tone=0|lucent_sherwani look=1|lucent_nightwatch look=1|lucent_barograph look=1|lucent_theatre look=1|lucent_windrose look=2|lucent_chalkstripe look=0|lucent_railway look=3|lucent_blacktie look=1|lucent_houndstooth look=1|lucent_butterfly look=0|lucent_kaleido look=1|lucent_selene tone=0;side=0|lucent_topplate look=3|lucent_necklace look=4|lucent_filament gas=1|lucent_still look=3|lucent_pearls look=4|lucent_glencheck look=0",
        "BLUE" to "lucent_linen look=2|lucent_poise room=2|lucent_swing look=2|lucent_facet look=2|lucent_firstsnow look=2|lucent_soleil tone=0;finish=2|lucent_blueprint look=0|lucent_tempo look=3|lucent_flurry look=0|lucent_horizon ink=0|lucent_wintergarden look=2|lucent_lido look=2|lucent_tunnel look=1|lucent_ghost look=2|lucent_seawindow look=3|lucent_peacock look=1|lucent_gt tone=3;lume=0|lucent_buddy look=0|lucent_saturn look=1|lucent_donut look=2|lucent_doctor look=1|lucent_turbine look=3|lucent_observatory look=1|lucent_breeze look=2|lucent_lanes look=2|lucent_tourbillon tone=5|lucent_fluff look=3|lucent_spiral look=2|lucent_harbor look=0|lucent_rope look=1|lucent_whale look=0|lucent_tartan look=2|lucent_record look=1|lucent_magnolia look=2|lucent_zip look=1|lucent_eclipse look=2|lucent_paper look=1|lucent_lantern look=1|lucent_midnight look=2|lucent_insomnia look=3|lucent_lightning look=1",
        "TEAL" to "lucent_peacock look=0|lucent_soleil tone=6;finish=2|lucent_neonalley look=2|lucent_tempo look=2|lucent_blueprint look=3|lucent_straw look=1|lucent_flurry look=2|lucent_whale look=1|lucent_canyon look=1|lucent_opal look=3|lucent_veranda look=2|lucent_pleat look=1|lucent_fluff look=2|lucent_velodrome look=3|lucent_silk look=0|lucent_weave look=2|lucent_breeze look=0|lucent_regatta look=1|lucent_abyss tone=0;lume=0|lucent_lanes look=0|lucent_lido look=0|lucent_railway look=1|lucent_swirl look=3|lucent_level look=0|lucent_skyline look=1|lucent_harbor look=0|lucent_still look=1|lucent_lighthouse look=1|lucent_selene tone=3;side=0|lucent_raven look=2",
        "GREEN" to "lucent_sunray look=0|lucent_facet look=1|lucent_soleil tone=1;finish=2|lucent_poise room=4|lucent_veranda look=3|lucent_groove look=1|lucent_cablecar look=2|lucent_sherwani look=3|lucent_flip look=3|lucent_swing look=3|lucent_tweed look=1|lucent_oneline look=3|lucent_donut look=3|lucent_silk look=0|lucent_corduroy look=1|lucent_nightdrive look=2|lucent_runway look=1|lucent_lanes look=3|lucent_eightstones look=0|lucent_pebbles look=2|lucent_aperture look=2|lucent_gt tone=2;lume=0|lucent_level look=3|lucent_chateau look=0|lucent_controlroom look=1|lucent_canyon look=1|lucent_abyss tone=2;lume=0|lucent_rally look=1|lucent_crane look=3|lucent_windowpane look=0|lucent_nightsky look=1|lucent_birdseye look=2|lucent_cockpit look=3|lucent_tourbillon tone=3|lucent_pinball look=2|lucent_filament gas=3|lucent_goldenseam look=2|lucent_keys look=3|lucent_theatre look=2|lucent_record look=3|lucent_glencheck look=3|lucent_lantern look=3|lucent_map look=2|lucent_kaleido look=3|lucent_zip look=3|lucent_magnolia look=3|lucent_midnight look=1|lucent_serpent look=0|lucent_rope look=2|lucent_flannel look=3|lucent_insomnia look=2|lucent_butterfly look=3|lucent_scales look=3",
    )

    /** How many facts (steps, heart, battery, date ...) a face shows at once. */
    val FACTS: Map<String, Int> = mapOf(
        "lucent_soleil" to 1,
        "lucent_tourbillon" to 1,
        "lucent_selene" to 2,
        "lucent_abyss" to 2,
        "lucent_summit" to 3,
        "lucent_daylight" to 5,
        "lucent_veranda" to 0,
        "lucent_gt" to 3,
        "lucent_nightwatch" to 4,
        "lucent_sunray" to 4,
        "lucent_regatta" to 4,
        "lucent_spiral" to 3,
        "lucent_doctor" to 3,
        "lucent_runway" to 3,
        "lucent_rally" to 4,
        "lucent_nightdrive" to 4,
        "lucent_cockpit" to 3,
        "lucent_topplate" to 7,
        "lucent_ghost" to 7,
        "lucent_paddock" to 7,
        "lucent_barograph" to 5,
        "lucent_controlroom" to 8,
        "lucent_oneline" to 5,
        "lucent_windrose" to 8,
        "lucent_level" to 8,
        "lucent_nightsky" to 6,
        "lucent_still" to 4,
        "lucent_seawindow" to 5,
        "lucent_cupola" to 8,
        "lucent_saturn" to 6,
        "lucent_worldtime" to 6,
        "lucent_lighthouse" to 8,
        "lucent_lido" to 6,
        "lucent_palace" to 4,
        "lucent_straw" to 2,
        "lucent_prism" to 2,
        "lucent_knot" to 4,
        "lucent_goldenseam" to 8,
        "lucent_jewelbox" to 7,
        "lucent_eightstones" to 8,
        "lucent_kaleido" to 2,
        "lucent_pleat" to 3,
        "lucent_peacock" to 2,
        "lucent_opal" to 2,
        "lucent_silk" to 1,
        "lucent_linen" to 1,
        "lucent_tartan" to 1,
        "lucent_camel" to 1,
        "lucent_corduroy" to 1,
        "lucent_sherwani" to 1,
        "lucent_denim" to 1,
        "lucent_flannel" to 1,
        "lucent_houndstooth" to 1,
        "lucent_birdseye" to 1,
        "lucent_tweed" to 1,
        "lucent_glencheck" to 1,
        "lucent_chalkstripe" to 1,
        "lucent_blacktie" to 1,
        "lucent_herringbone" to 1,
        "lucent_windowpane" to 7,
        "lucent_library" to 8,
        "lucent_passport" to 6,
        "lucent_morningpaper" to 7,
        "lucent_frontdesk" to 8,
        "lucent_collector" to 8,
        "lucent_blueprint" to 8,
        "lucent_typist" to 8,
        "lucent_aloft" to 5,
        "lucent_betta" to 2,
        "lucent_chateau" to 2,
        "lucent_cargo" to 7,
        "lucent_lanes" to 8,
        "lucent_stonegarden" to 8,
        "lucent_observatory" to 6,
        "lucent_map" to 2,
        "lucent_whale" to 2,
        "lucent_velodrome" to 4,
        "lucent_skyline" to 4,
        "lucent_firstsnow" to 3,
        "lucent_aperture" to 4,
        "lucent_tape" to 1,
        "lucent_record" to 1,
        "lucent_filament" to 2,
        "lucent_railway" to 6,
        "lucent_mixingdesk" to 8,
        "lucent_tempo" to 1,
        "lucent_turbine" to 2,
        "lucent_flip" to 2,
        "lucent_scales" to 1,
        "lucent_pendulums" to 2,
        "lucent_midnight" to 2,
        "lucent_zip" to 2,
        "lucent_neonalley" to 6,
        "lucent_raven" to 2,
        "lucent_serpent" to 2,
        "lucent_lightning" to 4,
        "lucent_circuit" to 4,
        "lucent_eclipse" to 3,
        "lucent_pebbles" to 7,
        "lucent_swirl" to 7,
        "lucent_colourworks" to 6,
        "lucent_metro" to 8,
        "lucent_deepsix" to 7,
        "lucent_colourfan" to 8,
        "lucent_groove" to 4,
        "lucent_facet" to 7,
        "lucent_elixir" to 6,
        "lucent_weave" to 6,
        "lucent_necklace" to 1,
        "lucent_magnolia" to 1,
        "lucent_pearls" to 2,
        "lucent_garden" to 1,
        "lucent_butterfly" to 1,
        "lucent_blossom" to 1,
        "lucent_ribbon" to 1,
        "lucent_velvet" to 2,
        "lucent_canyon" to 2,
        "lucent_harbor" to 2,
        "lucent_horizon" to 3,
        "lucent_wintergarden" to 4,
        "lucent_lantern" to 2,
        "lucent_insomnia" to 2,
        "lucent_flurry" to 2,
        "lucent_theatre" to 2,
        "lucent_cablecar" to 1,
        "lucent_fluff" to 2,
        "lucent_donut" to 2,
        "lucent_pinball" to 7,
        "lucent_paintbox" to 8,
        "lucent_swing" to 1,
        "lucent_breeze" to 0,
        "lucent_ramen" to 2,
        "lucent_buddy" to 2,
        "lucent_keys" to 2,
        "lucent_poise" to 1,
        "lucent_bloc" to 2,
        "lucent_crane" to 2,
        "lucent_paper" to 2,
        "lucent_words" to 1,
        "lucent_tunnel" to 2,
        "lucent_rope" to 2,
    )

    /** The looks that have a small picture of their own in assets/looks. */
    val PICTURES: Set<String> = (
        "abyss-lume0-tone1 abyss-lume0-tone2 abyss-lume0-tone3 abyss-lume0-tone4 abyss-lume0-tone5 aperture-look1 aperture-look2 aperture-look3 barograph-look1 betta-look1 birdseye-look1 birdseye-look2 " +
        "birdseye-look3 blacktie-look1 blacktie-look2 blacktie-look3 blossom-look1 blueprint-look2 blueprint-look3 breeze-look1 breeze-look2 breeze-look3 buddy-look1 buddy-look2 " +
        "buddy-look3 butterfly-look1 butterfly-look2 butterfly-look3 butterfly-look4 cablecar-look2 cablecar-look3 cablecar-look4 camel-look1 camel-look2 camel-look3 canyon-look1 " +
        "canyon-look3 chalkstripe-look1 chalkstripe-look2 chateau-look1 circuit-look3 cockpit-look1 cockpit-look2 cockpit-look3 collector-look1 collector-look2 controlroom-look1 corduroy-look1 " +
        "corduroy-look2 crane-look1 crane-look2 crane-look3 cupola-look3 daylight-look1 denim-look1 denim-look2 denim-look3 doctor-look1 doctor-look2 doctor-look3 " +
        "donut-look1 donut-look2 donut-look3 eclipse-look1 eclipse-look2 eclipse-look3 eightstones-look3 elixir-look3 facet-look1 facet-look2 facet-look3 filament-gas1 " +
        "filament-gas2 filament-gas3 filament-gas4 firstsnow-look1 firstsnow-look2 flannel-look1 flannel-look3 flip-look1 flip-look2 flip-look3 fluff-look1 fluff-look2 " +
        "fluff-look3 flurry-look1 flurry-look2 flurry-look3 frontdesk-look2 garden-look1 garden-look2 garden-look4 ghost-look2 glencheck-look1 glencheck-look2 glencheck-look3 " +
        "goldenseam-look1 goldenseam-look2 groove-look1 groove-look2 groove-look3 gt-lume0-tone1 gt-lume0-tone2 gt-lume0-tone3 gt-lume0-tone4 gt-lume0-tone5 harbor-look2 herringbone-look1 " +
        "herringbone-look2 herringbone-look3 houndstooth-look1 houndstooth-look2 insomnia-look2 insomnia-look3 jewelbox-look1 kaleido-look1 kaleido-look2 kaleido-look3 keys-look3 knot-look2 " +
        "knot-look3 lanes-look1 lanes-look2 lanes-look3 lantern-look1 lantern-look2 lantern-look3 level-look3 library-look1 library-look3 lido-look1 lido-look2 " +
        "lighthouse-look1 lighthouse-look3 lightning-look1 lightning-look2 linen-look1 linen-look2 linen-look3 magnolia-look1 magnolia-look2 magnolia-look3 map-look1 map-look2 " +
        "map-look4 metro-look1 midnight-look1 midnight-look2 midnight-look3 morningpaper-look2 necklace-look4 neonalley-look2 neonalley-look3 nightdrive-look1 nightdrive-look2 nightdrive-look3 " +
        "nightsky-look1 nightsky-look2 nightwatch-look1 nightwatch-look2 nightwatch-look3 observatory-look1 observatory-look2 observatory-look3 oneline-look3 opal-look2 opal-look3 paper-look1 " +
        "paper-look2 paper-look3 passport-look1 passport-look2 peacock-look1 peacock-look2 peacock-look3 pearls-look1 pearls-look4 pebbles-look2 pebbles-look3 pendulums-look3 " +
        "pendulums-look4 pinball-look1 pinball-look2 pleat-look1 pleat-look2 pleat-look3 poise-room1 poise-room2 poise-room3 poise-room4 poise-room5 prism-look2 " +
        "prism-look3 railway-look1 railway-look2 railway-look3 rally-look1 rally-look2 rally-look3 ramen-look2 raven-look1 raven-look2 raven-look3 record-look1 " +
        "record-look2 record-look3 regatta-look1 regatta-look2 regatta-look3 ribbon-look4 rope-look1 rope-look2 rope-look3 runway-look1 runway-look2 runway-look3 " +
        "saturn-look1 saturn-look2 scales-look3 scales-look4 seawindow-look3 selene-side0-tone3 selene-side0-tone4 selene-side1-tone1 selene-side1-tone2 serpent-look1 serpent-look2 serpent-look3 " +
        "sherwani-look1 sherwani-look2 sherwani-look3 silk-look1 silk-look2 silk-look3 skyline-look1 skyline-look2 skyline-look3 soleil-finish1-tone0 soleil-finish2-tone0 soleil-finish2-tone1 " +
        "soleil-finish2-tone10 soleil-finish2-tone2 soleil-finish2-tone3 soleil-finish2-tone4 soleil-finish2-tone5 soleil-finish2-tone6 soleil-finish2-tone7 soleil-finish2-tone8 spiral-look1 spiral-look2 spiral-look3 still-look1 " +
        "still-look2 still-look3 stonegarden-look2 stonegarden-look3 straw-look1 straw-look2 straw-look3 summit-look1 summit-look3 sunray-look1 sunray-look2 sunray-look3 " +
        "swing-look1 swing-look2 swing-look3 swirl-look2 swirl-look3 tape-look2 tape-look4 tartan-look2 tartan-look3 tempo-look1 tempo-look2 tempo-look3 " +
        "theatre-look1 theatre-look2 theatre-look3 topplate-look2 topplate-look3 tourbillon-tone2 tourbillon-tone3 tourbillon-tone4 tourbillon-tone5 tunnel-look1 tunnel-look2 tunnel-look3 " +
        "turbine-look1 turbine-look3 tweed-look1 tweed-look2 tweed-look3 typist-look2 velodrome-look2 velodrome-look3 velvet-look1 velvet-look3 velvet-look4 veranda-look1 " +
        "veranda-look2 veranda-look3 weave-look2 weave-look3 whale-look1 whale-look2 windowpane-look1 windowpane-look2 windowpane-look3 windrose-look2 wintergarden-look2 words-look1 " +
        "words-look2 worldtime-look1 zip-look1 zip-look2 zip-look3 " +
            ""
        ).trim().split(' ').toSet()
}
