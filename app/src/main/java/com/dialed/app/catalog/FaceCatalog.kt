package com.dialed.app.catalog

import com.dialed.app.R

/**
 * The owner said "Improve it" to the faces in [WAITING] (30 Dec 2026). True: they are nowhere in the app, not on the wall, in a group, in a
 * number, in the shop or in the bundle (tools/wardrobe.py and build.yml read these two values). A watch that wears one still gets its name.
 */
const val HIDE_WAITING = false
private val WAITING = setOf(
    "sextant", "sector", "dome",
    "openwork",
    "sequin",
    "beach", "duck", "water",
    "city", "planets", "medusa",
    "wheels", "hourglass", "radio", "mixer", "dominoes",
    "eclipse", "disco", "plasma", "holo", "meter", "orbit",
    "columns", "loop", "pulse", "pace",
    "bubble", "marble",
    "kintsugi", "shutter", "overprint", "iris", "giant",
)

/** Their folders are not in the faces yet. They have a place, but they are nowhere in the app and in no bundle, as if they wait. Empty when all are there. */
private val NOT_READY = setOf("skyline", "lightning")

/** The groups with many new faces: they carry the word "New" on the first page. */
private val FRESH = setOf("group_wrist", "group_sport", "group_orb")

/** The faces that are new, or were made again, in 1.13.0: the line below them says "new". */
private val NEW = setOf("cockpit", "palace", "straw", "prism", "knot", "peacock", "opal", "chateau", "velodrome", "skyline", "firstsnow", "turbine", "flip", "lightning", "fluff", "donut", "ramen", "buddy", "keys", "crane", "tunnel", "rope")

/** The groups in store order. In a group the star stands first, and it is locked; the free face stands second. All faces, in this order, must match tools/line.json (LineTest checks it). */
object FaceCatalog {
    /** Everything we have, also what waits. Only for names, and for what a watch wears. */
    internal val whole: List<Group> = listOf(
        group("group_classics", "The Classics", "Quiet watches with real hands", free = "soleil",
            face("soleil", "Soleil", "Sunray dial", "Wake it, and the hours light up one by one. Tip it, and the light runs round the metal.", R.drawable.preview_lucent_soleil),
            face("tourbillon", "Tourbillon", "Open movement", "The turning cage counts the seconds. The small hand on top is your battery.", R.drawable.preview_lucent_tourbillon),
            face("selene", "Selene", "Moon watch", "This is tonight’s real moon. When the small pearl is at the bottom, the moon is full.", R.drawable.preview_lucent_selene),
            face("abyss", "Abyss", "Dive watch", "Light moves over the water. From eight in the evening until six, the hands and dots glow.", R.drawable.preview_lucent_abyss),
            face("summit", "Summit", "Field watch", "Big hands for a long day outside. The left ring is your heart, the right one your battery.", R.drawable.preview_lucent_summit),
            face("sextant", "Sextant", "Ship's instrument", "The small needle on top is your battery. It leans left as the power runs out.", R.drawable.preview_lucent_sextant),
            face("sector", "Sector", "Fine rings", "Walk, and the left ring grows, up to 10,000 steps. The right ring is your battery.", R.drawable.preview_lucent_sector),
            face("dome", "Dome", "Round stone", "A soft light drifts over the stone. The arc below grows with your steps.", R.drawable.preview_lucent_dome),
        ),
        group("group_chrono", "Chronographs", "Metal, glass and small dials that know your day", free = "nightwatch",
            face("gt", "GT", "Racing chronograph", "The small dials are your battery and your steps. The low needle goes round once a day.", R.drawable.preview_lucent_gt),
            face("nightwatch", "Night Watch", "Pilot’s watch", "Let your hand rest, and the paint glows. Three needles show your heart, steps and battery.", R.drawable.preview_lucent_nightwatch),
            face("sunray", "Sunray", "Rays of light", "Tip your wrist, and the rays run round the dial. The lowest needle is your battery.", R.drawable.preview_lucent_sunray),
            face("regatta", "Regatta", "Sailing watch", "Five lamps at the top are your battery. As the power runs out, they go dark one by one.", R.drawable.preview_lucent_regatta),
            face("spiral", "Spiral", "Speed spiral", "Start at the top and drive one kilometre. The thin hand points at your speed.", R.drawable.preview_lucent_spiral),
            face("doctor", "Doctor", "Pulse scale", "Start when the thin hand is on top. Count 15 heartbeats, and it points at the pulse.", R.drawable.preview_lucent_doctor),
            face("runway", "Runway", "Big glowing numbers", "Read it in one look. The large eye counts your steps, the small eye your heart.", R.drawable.preview_lucent_runway),
            face("rally", "Rally", "Racing dashboard", "Your battery is the fuel, and your heart is the engine. When the left needle falls, fill up.", R.drawable.preview_lucent_rally),
            face("nightdrive", "Night Drive", "Old car dial", "The needle climbs for a minute, then it falls back. The fuel is your battery, the heat your heart.", R.drawable.preview_lucent_nightdrive),
            face("cockpit", "Cockpit", "Flight panel", "The big ball stays level while your hand turns. The small dials are battery and steps.", R.drawable.preview_lucent_cockpit),
            face("openwork", "Openwork", "Open machine", "There is no dial, only the machine. The wheel on top swings, and the small ones turn.", R.drawable.preview_lucent_openwork),
        ),
        group("group_tailor", "The Tailor", "Fine suit cloth, with hands of metal", free = "birdseye",
            face("houndstooth", "Houndstooth", "Classic check", "A small stone never rests. It runs round the time, once a minute.", R.drawable.preview_lucent_houndstooth),
            face("birdseye", "Birdseye", "Fine dots", "The cloth is full of tiny eyes. Turn your wrist, and they catch the light.", R.drawable.preview_lucent_birdseye),
            face("tweed", "Tweed", "Country wool", "Look close, and you find drops of colour in the wool. Four leather buttons hold the day.", R.drawable.preview_lucent_tweed),
            face("glencheck", "Glen Check", "Country suit", "It has no hand for the seconds. The button turns instead, once a minute.", R.drawable.preview_lucent_glencheck),
            face("chalkstripe", "Chalk Stripe", "Banker’s suit", "The time is sewn onto the stripes. One pearl keeps the hour from the minutes.", R.drawable.preview_lucent_chalkstripe),
            face("blacktie", "Black Tie", "Dinner jacket", "Always dressed for the evening. Turn your wrist, and light slides over the satin.", R.drawable.preview_lucent_blacktie),
            face("herringbone", "Herringbone", "Winter coat", "The threads lean left and right. Turn your wrist, and light and dark change places.", R.drawable.preview_lucent_herringbone),
            face("windowpane", "Windowpane", "Window check", "The time stands in four windows. The small ones hold your day, and one counts the seconds.", R.drawable.preview_lucent_windowpane),
        ),
        group("group_wrist", "Jewels", "Stone, glass and gold", free = "straw",
            face("palace", "Palace", "Flowers of stone", "Turn your wrist, and light runs over the gold. The words on the edge are your day.", R.drawable.preview_lucent_palace),
            face("straw", "Straw", "Star of straw", "Every strip lies another way. Turn your wrist, and each one has its own moment of light.", R.drawable.preview_lucent_straw),
            face("prism", "Prism", "Crystals on plaster", "Your hand is the sun here. Turn it, and twelve rainbows turn round their crystals.", R.drawable.preview_lucent_prism),
            face("knot", "Knot", "Line without end", "The red ball needs one minute for a round. Tilt your wrist, and it runs ahead or back.", R.drawable.preview_lucent_knot),
            face("kaleido", "Kaleido", "Rings of jewels", "Three rings of jewels creep round, very slowly. Move your hand, and they flash.", R.drawable.preview_lucent_kaleido),
            face("pleat", "Pleat", "Folds of silk", "Turn your wrist, and light runs over the silk. The dots in the brooch are your battery.", R.drawable.preview_lucent_pleat),
            face("peacock", "Peacock", "Waves in silver", "Waves are cut in silver under coloured glass. Turn your wrist, and light walks over them.", R.drawable.preview_lucent_peacock),
            face("opal", "Opal", "Stone of fire", "There is fire inside the stone. Turn your wrist, and other colours wake up.", R.drawable.preview_lucent_opal),
            face("sequin", "Sequin", "Turned sequins", "A soft hand strokes the sequins. The ones that turned over show the time.", R.drawable.preview_lucent_sequin),
        ),
        group("group_flowers", "Flowers and Pearls", "Petals, silk and pearls", free = "magnolia",
            face("necklace", "Necklace", "Cut stone", "Twelve drops hang on the edge. The big one shows the hour.", R.drawable.preview_lucent_necklace),
            face("magnolia", "Magnolia", "Opening flower", "Each hour gives one more petal its colour. The small leaf on the edge walks the minutes.", R.drawable.preview_lucent_magnolia),
            face("pearls", "Pearls", "String of pearls", "Each minute adds one more pearl, and a ring marks it. The light runs with the seconds.", R.drawable.preview_lucent_pearls),
            face("garden", "Garden", "Growing vine", "The dew sits on the petal of this hour. The petals on the ground still wait for theirs.", R.drawable.preview_lucent_garden),
            face("butterfly", "Butterfly", "Living wings", "The hour is on one wing, the minute on the other. Each minute lights one more dot.", R.drawable.preview_lucent_butterfly),
            face("blossom", "Blossom", "Glass flowers", "Each minute opens a new flower. When the hour is full, they all begin again.", R.drawable.preview_lucent_blossom),
            face("ribbon", "Ribbon", "Silk dance", "One ribbon dances for the hour, one for the minute.", R.drawable.preview_lucent_ribbon),
            face("velvet", "Velvet", "Gold on cloth", "The pearl holds your battery. A thin bright thread grows round the edge with the minutes.", R.drawable.preview_lucent_velvet),
        ),
        group("group_sport", "Seen from Above", "You look down like a bird", free = "betta",
            face("aloft", "Aloft", "Hot-air balloons", "Four small balloons carry your numbers. Turn your wrist, and they drift over the fields.", R.drawable.preview_lucent_aloft),
            face("betta", "Betta", "Two fish", "Follow their noses. The big fish shows the minute, the small one the hour.", R.drawable.preview_lucent_betta),
            face("chateau", "Chateau", "Palace garden", "Twelve trees stand for the hours. Turn your wrist, and their shadows walk over the paths.", R.drawable.preview_lucent_chateau),
            face("map", "Map", "Mountain path", "The blinking dot is you. Walk, and it climbs. At 10,000 steps, you stand on the top.", R.drawable.preview_lucent_map),
            face("whale", "Whale", "Holes in the ice", "A whale and her child swim round under the ice. One round is one minute.", R.drawable.preview_lucent_whale),
            face("velodrome", "Velodrome", "Wooden track", "Four riders go round once a minute. Turn your wrist, and they race ahead or fall back.", R.drawable.preview_lucent_velodrome),
            face("skyline", "Skyline", "City of pins", "A city of small pins, seen from above. The pins of the time stand up and shine.", R.drawable.preview_lucent_skyline),
            face("firstsnow", "First Snow", "Fox in the snow", "The fox takes one step each minute. Turn your wrist, and it slips on the snow.", R.drawable.preview_lucent_firstsnow),
            face("beach", "Beach", "Time in the sand", "Each minute, a wave takes the time and writes it again. The sun crosses with your day.", R.drawable.preview_lucent_beach),
            face("duck", "Duck", "Bath time", "Tip your wrist, and the duck swims to the low side. Wait a little, and it winks.", R.drawable.preview_lucent_duck),
            face("water", "Water", "Two tanks", "Each second, one drop falls. When the top is empty, the hour is over.", R.drawable.preview_lucent_water),
        ),
        group("group_worlds", "Little Worlds", "Small places where something happens", free = "harbor",
            face("canyon", "Canyon", "Cut paper", "Paper hills, one behind the other. Turn your wrist, and look deep into the valley.", R.drawable.preview_lucent_canyon),
            face("harbor", "Harbour", "Two-sided boards", "At seven in the evening, its day turns to night. Turn your wrist to see the other side.", R.drawable.preview_lucent_harbor),
            face("horizon", "Horizon", "Living sky", "The sky lives your day with you, hour by hour. When it rains outside, it rains here too.", R.drawable.preview_lucent_horizon),
            face("lantern", "Lantern", "Night walk", "A man walks his dog past the time. There and back takes one minute.", R.drawable.preview_lucent_lantern),
            face("insomnia", "Insomnia", "Dark house", "Everyone who cannot sleep leaves a light on. Their windows tell you the time.", R.drawable.preview_lucent_insomnia),
            face("flurry", "Flurry", "Snow globe", "It always snows here. Tip your wrist, and the snow drifts to the low side.", R.drawable.preview_lucent_flurry),
            face("theatre", "Theatre", "Time on stage", "When a minute ends, its number walks off the stage. The next one walks on.", R.drawable.preview_lucent_theatre),
            face("cablecar", "Cable Car", "Mountain ride", "Each minute, a new car comes up the line. The little one crosses twice a minute.", R.drawable.preview_lucent_cablecar),
            face("city", "City", "Lit windows", "Each minute lights one more window. The taxi takes one minute to cross the town.", R.drawable.preview_lucent_city),
            face("planets", "Planets", "Small sun", "The planets are your clock hands. The near one is the hour, the far one the minute.", R.drawable.preview_lucent_planets),
            face("medusa", "Medusa", "Jellyfish of light", "The jellyfish swims all by itself. Its long arms follow your hand.", R.drawable.preview_lucent_medusa),
        ),
        group("group_machines", "Machines", "Wheels, needles and glass", free = "tape",
            face("aperture", "Aperture", "Camera lens", "Two rings turn, and the time is at the mark on top. The words round the glass are your day.", R.drawable.preview_lucent_aperture),
            face("tape", "Tape", "Turning reels", "The tape runs from the right reel to the left. When the left one is full, the hour is over.", R.drawable.preview_lucent_tape),
            face("record", "Record", "Spinning vinyl", "Each hour is one side of the record. The arm moves in with the minutes.", R.drawable.preview_lucent_record),
            face("filament", "Filament", "Glow tubes", "The time burns in thin wire. A spark runs round the edge, one step each second.", R.drawable.preview_lucent_filament),
            face("turbine", "Turbine", "Jet engine", "The big fan goes round once a minute. Turn your wrist, and you turn it further.", R.drawable.preview_lucent_turbine),
            face("flip", "Flip", "Board of tiles", "A wave runs through the small tiles at each new minute, and when you turn your wrist.", R.drawable.preview_lucent_flip),
            face("scales", "Scales", "Twenty-four coins", "Each hour, one coin goes over to the other side. At noon, both sides weigh the same.", R.drawable.preview_lucent_scales),
            face("pendulums", "Pendulums", "Swinging wave", "Count to the big ball, and you have the hour. The small weight on top is your battery.", R.drawable.preview_lucent_pendulums),
            face("wheels", "Wheels", "Number wheels", "Watch the small tooth. It gives a push, and the next wheel rolls.", R.drawable.preview_lucent_wheels),
            face("hourglass", "Hourglass", "Running sand", "The sand falls for one minute. When the glass turns over, a new minute begins.", R.drawable.preview_lucent_hourglass),
            face("radio", "Radio", "Glowing needle", "The needle looks for a song, once a minute. The arc at the foot is your battery.", R.drawable.preview_lucent_radio),
            face("mixer", "Mixer", "Sound desk", "The sliders are hour, minute, second, steps and battery. The needle just loves to dance.", R.drawable.preview_lucent_mixer),
            face("dominoes", "Dominoes", "Falling stones", "The stone that shakes falls next, when this minute ends. At the full hour, all stand again.", R.drawable.preview_lucent_dominoes),
        ),
        group("group_dark", "After Dark", "Black faces with their own light", free = "zip",
            face("midnight", "Midnight", "Black cat", "The time is in the eyes of the cat. Count four blinks, and a minute is gone.", R.drawable.preview_lucent_midnight),
            face("zip", "Zip", "Opening zip", "The zip slides down all hour long. When a new hour comes, it goes up again.", R.drawable.preview_lucent_zip),
            face("raven", "Raven", "Black feathers", "Twelve feathers for twelve hours. Colour climbs up one, until its hour is over.", R.drawable.preview_lucent_raven),
            face("serpent", "Serpent", "One long snake", "The head of the snake is the minute. The end of its tail is the hour.", R.drawable.preview_lucent_serpent),
            face("lightning", "Lightning", "Two bolts", "Two bolts jump from the middle. The short one finds the hour, the long one the minute.", R.drawable.preview_lucent_lightning),
            face("circuit", "Circuit", "Running track", "Your steps paint the track. One full lap is 10,000. The light runs just for fun.", R.drawable.preview_lucent_circuit),
            face("eclipse", "Eclipse", "The black sun", "The bright bead is not the time. Your wrist rolls it along the edge of the black sun.", R.drawable.preview_lucent_eclipse),
            face("disco", "Disco", "Mirror ball", "Move your hand just a little. Other small mirrors wake up and shine.", R.drawable.preview_lucent_disco),
            face("plasma", "Plasma", "Lightning in glass", "Lightning runs to the low side. Tilt your hand, and you lead the storm.", R.drawable.preview_lucent_plasma),
            face("holo", "Holo", "Rainbow foil", "Hold still, and it sleeps. Move, and a rainbow runs over every little disc.", R.drawable.preview_lucent_holo),
            face("meter", "Meter", "Sixty marks", "Each minute lights one more mark. The bright one that jumps is the second.", R.drawable.preview_lucent_meter),
            face("orbit", "Orbit", "Bright point", "The bright point runs with the seconds. When the watch rests, it stops at the minute.", R.drawable.preview_lucent_orbit),
        ),
        group("group_glance", "At a Glance", "Your day in colour, many numbers at a time", free = "swirl",
            face("pebbles", "Pebbles", "Filled stones", "Water rises in the stones. One fills with your steps, one with the days of the week.", R.drawable.preview_lucent_pebbles),
            face("swirl", "Swirl", "Glass blades", "Each blade opens wider as its number grows. The small dot counts the seconds.", R.drawable.preview_lucent_swirl),
            face("groove", "Groove", "Balls in stone", "Three balls roll in the stone: gold for your steps, a pearl for the battery, red for your heart.", R.drawable.preview_lucent_groove),
            face("facet", "Facet", "Cut gem", "Light grows out from the heart of the gem. The farther it comes, the higher the number.", R.drawable.preview_lucent_facet),
            face("elixir", "Elixir", "Glass bottles", "Your steps fill one bottle. Your battery is another, and the day drinks it slowly.", R.drawable.preview_lucent_elixir),
            face("weave", "Weave", "Silk ribbons", "Colour runs along each ribbon as its number grows. The thin line fills once a minute.", R.drawable.preview_lucent_weave),
            face("columns", "Columns", "Small towers", "Walk, and one tower grows. The tower of your battery slowly sinks.", R.drawable.preview_lucent_columns),
            face("loop", "Loop", "Endless line", "A small light visits all four rings. When it is home again, a minute is gone.", R.drawable.preview_lucent_loop),
            face("pulse", "Pulse", "Heart light", "It beats as fast as your heart. Calm is blue, and when your heart runs, it turns red.", R.drawable.preview_lucent_pulse),
            face("pace", "Pace", "Big and quick", "Your steps fill the long arc, up to 10,000. The small bead runs along it once a minute.", R.drawable.preview_lucent_pace),
        ),
        group("group_orb", "Just for Fun", "They make you smile", free = "donut",
            face("fluff", "Fluff", "Furry friend", "It holds the time in its laugh. Turn your wrist, and it laughs more and looks that way.", R.drawable.preview_lucent_fluff),
            face("donut", "Donut", "Sweet icing", "The time is in the hole. Turn your wrist, and the shine runs round the icing.", R.drawable.preview_lucent_donut),
            face("ramen", "Ramen", "Hot noodle soup", "The two chopsticks are the hands. Turn your wrist, and everything swims in the soup.", R.drawable.preview_lucent_ramen),
            face("buddy", "Buddy", "Small cat", "The cat winks and wags its tail. Tip your wrist, and it walks to the low side.", R.drawable.preview_lucent_buddy),
            face("keys", "Keys", "Small keyboard", "It types all day, all by itself. The four big keys are the time.", R.drawable.preview_lucent_keys),
            face("bubble", "Bubble", "Soap bubble", "The colours swim by themselves. Tip your wrist, and they swim with you.", R.drawable.preview_lucent_bubble),
            face("marble", "Marble", "Glass with ribbons", "The ribbons go round once a minute. Tilt your hand, and the glass ball rolls.", R.drawable.preview_lucent_marble),
        ),
        group("group_art", "Moving Art", "Posters that tell the time", free = "bloc",
            face("poise", "Poise", "Hanging mobile", "The big disc is the hour, the small one the minute. The tiny seed is the seconds.", R.drawable.preview_lucent_poise),
            face("bloc", "Bloc", "Living painting", "Each minute paints a new picture. The big square on the lower line is the seconds.", R.drawable.preview_lucent_bloc),
            face("crane", "Crane", "Birds over the sea", "White birds fly over a gold sea. Their wings beat, and the waves roll.", R.drawable.preview_lucent_crane),
            face("paper", "Paper", "Folded numbers", "A paper plane flies for one minute. When it lands, the number folds into the next one.", R.drawable.preview_lucent_paper),
            face("words", "Words", "Spoken time", "The time in words, as a friend would say it. The dot draws one line each minute.", R.drawable.preview_lucent_words),
            face("tunnel", "Tunnel", "Way down", "The squares go down and down. Turn your wrist, and each deeper one turns further.", R.drawable.preview_lucent_tunnel),
            face("rope", "Rope", "Tied numbers", "The time is tied in climbing rope. The small ball rolls round the edge with the seconds.", R.drawable.preview_lucent_rope),
            face("kintsugi", "Kintsugi", "Gold in the cracks", "Each minute mends one crack with gold. The piece that glows is the minute now.", R.drawable.preview_lucent_kintsugi),
            face("shutter", "Shutter", "Camera blades", "It breathes as you do. When it blinks, a new minute is there.", R.drawable.preview_lucent_shutter),
            face("overprint", "Overprint", "Two inks", "Light paper by day, black paper from seven in the evening. The dots walk with the seconds.", R.drawable.preview_lucent_overprint),
            face("iris", "Iris", "A living eye", "It opens and closes like a slow breath. Tip your wrist, and the eye looks that way.", R.drawable.preview_lucent_iris),
            face("giant", "Giant", "A great planet", "A day on this planet is one minute long. Tip your wrist, and you move its sun.", R.drawable.preview_lucent_giant),
        ),
    )

    /** What the app shows. */
    val groups: List<Group> = shown(whole, HIDE_WAITING)

    val faces: List<Face> = groups.flatMap { it.faces }

    /** All faces, also those that wait. */
    val every: List<Face> = whole.flatMap { it.faces }

    /** Soleil: the setup puts it on the watch, and the watch app brings it along (DefaultFace.kt). */
    val first: Face = every.first { it.id == "lucent_soleil" }

    internal fun shown(all: List<Group>, hide: Boolean): List<Group> =
        all.map { g -> g.copy(faces = g.faces.filter { it.id.removePrefix("lucent_") !in NOT_READY && !(hide && it.waits) }) }

    /** These read the pulse. The first one that a watch wears makes it ask "Allow Wear Watch Face Format Runtime to access heart rate?" (LineTest checks the list). */
    private val pulse = setOf("aloft", "aperture", "circuit", "columns", "doctor", "elixir", "facet", "groove", "knot", "loop", "meter", "nightdrive", "nightwatch", "openwork", "orbit", "pace", "palace", "pebbles", "pulse", "rally", "regatta", "runway", "spiral", "summit", "sunray", "swirl", "turbine", "velodrome", "weave", "windowpane", "woofer")

    fun readsPulse(face: Face) = face.id.removePrefix("lucent_") in pulse

    fun groupOf(face: Face): Group = whole.first { g -> g.faces.any { it.id == face.id } }.id.let { id -> groups.first { it.id == id } }

    private fun group(id: String, name: String, line: String, free: String, vararg faces: Face) =
        Group(id, name, line, faces.map { if (it.id == "lucent_$free") it.copy(free = true) else it }, fresh = id in FRESH)

    private fun face(key: String, name: String, kind: String, line: String, preview: Int) = Face(
        id = "lucent_$key",
        name = name,
        kind = kind,
        line = line,
        previewRes = preview,
        packageName = "com.dialedfaces.app.watchfacepush.lucent.$key",
        apkAsset = "faces/lucent_$key.apk",
        fresh = key in NEW,
        waits = key in WAITING,
    )
}
