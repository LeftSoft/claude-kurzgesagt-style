"""Hand-made, auditable topic labels for Kurzgesagt main films.

Each label was assigned by reading the title AND the description summary
paragraph of the video's .info.json. One primary topic per film.
`story` marks films told through one named person's own story
(only meaningful inside body_health).

Edit this file to re-classify; channel_stats.py re-reads it.
"""

TOPICS = {
    "space_physics": "Space, cosmos & physics",
    "body_health": "Body & health",
    "mind_brain": "Mind & brain",
    "drugs": "Drugs & substances",
    "society_countries": "Society, countries & ethics",
    "history_civilization": "History & civilization",
    "technology_ai": "Technology & AI",
    "nature_animals": "Nature & animals",
    "other": "Other / formats",
}

# id: (topic, story_of_one_person, reason)
LABELS = {
    # --- space / physics ---
    "BmUZ2wp1lM8": ("space_physics", False, "gravastars, black-hole alternative"),
    "dCiMUWw1BBc": ("space_physics", False, "what aliens on other worlds might look like"),
    "zozEm4f_dlw": ("space_physics", False, "cosmology crisis, JWST data"),
    "VMm-U2pHrXE": ("space_physics", False, "heat death of the universe"),
    "dKm7T13X7n4": ("space_physics", False, "planetary defence vs asteroids"),
    "yDAAlojz8NU": ("space_physics", False, "cosmic voids"),
    "8qQW4LTWgtc": ("space_physics", False, "exoplanet / super-Earth habitability"),
    "Cyl3X88KEgg": ("space_physics", False, "interstellar travel limits"),
    "QW_jlUn4gA8": ("space_physics", False, "Barrow scale, godlike civilizations (cosmic-future genre)"),
    "or7HNFrK3Lg": ("space_physics", False, "Neptune interior"),
    "dBxxi5XAm3U": ("space_physics", False, "relativity / twin paradox time travel"),
    "7wK4peez9zE": ("space_physics", False, "quantum immortality / many-worlds (physics thought experiment)"),
    # --- body & health ---
    "GFLb5h2O2Ww": ("body_health", False, "tuberculosis"),
    "cRZOUcpiOxY": ("body_health", False, "fever as immune defence"),
    "vSSkDos2hzo": ("body_health", False, "exercise & calorie burn (re-upload)"),
    "SbvAaDN1bpE": ("body_health", False, "human virome"),
    "oTx-GSF3cts": ("body_health", False, "everyday causes of death next week"),
    "9zCH37330f8": ("body_health", False, "allergies & worms"),
    "efOW5NUTYB8": ("body_health", False, "autoimmune disease"),
    "Zpq1GbPqhy4": ("body_health", False, "pregnancy biology"),
    "Mo1A45ShcMo": ("body_health", False, "stress biology"),
    "sOsqXKr4l30": ("body_health", False, "fat as an organ / obesity"),
    "H4KMQuyxH_Y": ("body_health", False, "tattoo laser removal & immune system"),
    "TYhNHX372ek": ("body_health", False, "Ozempic / GLP-1 (updated re-upload)"),
    "fEjvSbI_PT4": ("body_health", False, "what happens to cells when you die"),
    "0NY2gAftzJE": ("body_health", True, "virologist Beata Halassy treats her own cancer"),
    "5_Fayfx2NUM": ("body_health", True, "founder Philipp Dettmer's own chemo story"),
    # --- mind & brain ---
    "wo_e0EvEZn8": ("mind_brain", False, "perception is prediction, saccadic blindness"),
    "dl0-TveDDGA": ("mind_brain", False, "the human mind"),
    "PqtggjVAi8M": ("mind_brain", False, "how memories are stored"),
    # --- drugs ---
    "qBRaI0ZeAf8": ("drugs", False, "cannabis"),
    "Brm71uCWr-I": ("drugs", False, "cannabis (quitting)"),
    "cHEOsKddURQ": ("drugs", False, "vaping / nicotine"),
    "m6KnVTYtSc0": ("drugs", False, "fentanyl / opioids"),
    "aOwmt39L2IQ": ("drugs", False, "alcohol"),
    "u4LUix-BU0s": ("drugs", False, "amphetamines"),
    # --- society / countries / ethics ---
    "Ufmu1WD2TSk": ("society_countries", False, "South Korea demographic collapse"),
    "n-gYFcVx-8Y": ("society_countries", False, "Germany demographic / economic decline"),
    "reSfF60-2S4": ("society_countries", False, "global violence trend, revisit of 2014 video"),
    "5sVfTPaxRwk": ("society_countries", False, "factory farming & meat ethics"),
    "c1nYtX-NUsc": ("society_countries", False, "optimistic story for dark times (humanity's outlook)"),
    # --- history / civilization ---
    "E55uSCO5D2w": ("history_civilization", False, "Project Sundial, Cold War doomsday bomb"),
    "h3DCdWyb0cc": ("history_civilization", False, "Project Plowshare, Cold War nuclear engineering"),
    "NYNBAxDfgrY": ("history_civilization", False, "deep-time Earth history survival (time-travel framing)"),
    "_y9JuojAIg0": ("history_civilization", False, "prehistory / first civilization"),
    "KNwMiydCYA4": ("history_civilization", False, "1-hour human history movie"),
    # --- technology / AI ---
    "fa8k8IQ1_X0": ("technology_ai", False, "artificial superintelligence"),
    "_zfN9wnPvU0": ("technology_ai", False, "AI-generated content on the internet"),
    "ujkD4SxPKOI": ("technology_ai", False, "AI agents incident (news-driven)"),
    # --- nature / animals ---
    "VD6xJq8NguY": ("nature_animals", False, "deep biosphere microbes"),
    "zxq60I5RSW8": ("nature_animals", False, "screwworm & sterile-insect technique"),
    "gtDKKJq9u30": ("nature_animals", False, "ocean sunfish"),
    "ZSch_NgZpQs": ("nature_animals", False, "trees"),
    "pHJIhxZEoxg": ("nature_animals", False, "trees & roots (part 2)"),
    # --- other ---
    "tRXy-b6_lBc": ("other", False, "absurd viewer what-if questions"),
    "bgo7rm5Maqg": ("other", False, "fact-check journey: '100,000 km of blood vessels' myth (meta/research story)"),
}
