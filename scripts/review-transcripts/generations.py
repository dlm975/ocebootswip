"""Boot generations OCEBOOTS stocks, keyed by store collection handle.

Each entry: handle -> (search phrase, title regex). Titles are lower-cased and
roman numerals after a line name are turned into digits before matching
("Superfly IV" -> "superfly 4"). Handles without a store collection are marked
with a leading "_" (kept because buyers ask about them).
"""
import re

N = r"(?:\b|\+|\.1)"  # end of a generation number: "17", "17+", "17.1"

GENERATIONS = {
    # Nike Mercurial Vapor / Superfly
    **{f"nike-mercurial-vapor-{n}": (f"Nike Mercurial Vapor {n}", rf"vapor {n}\b") for n in [3, 5, 7, 8, 9, 10, 11, 12, 13, 14, 15, 16, 17]},
    **{f"nike-mercurial-superfly-{n}": (f"Nike Mercurial Superfly {n}", rf"superfly {n}\b") for n in range(3, 12)},
    # Nike Hypervenom / Phantom
    "nike-hypervenom-phantom-1": ("Nike Hypervenom Phantom", r"hypervenom phantom(?! ?(2|3|vsn|vnm))|hypervenom 1\b"),
    "nike-hypervenom-phantom-2": ("Nike Hypervenom Phantom 2", r"hypervenom (phantom )?2\b"),
    "nike-hypervenom-phantom-3": ("Nike Hypervenom Phantom 3", r"hypervenom (phantom )?3\b|phantom 3 df"),
    "nike-phantom-venom": ("Nike Phantom Venom", r"phantom (venom|vnm)"),
    "nike-phantom-vision": ("Nike Phantom Vision", r"phantom (vision|vsn)(?! 2)"),
    "nike-phantom-vision-2": ("Nike Phantom Vision 2", r"phantom (vision|vsn) 2"),
    "nike-phantom-gt": ("Nike Phantom GT", r"phantom gt(?! ?2)"),
    "nike-phantom-gt-2": ("Nike Phantom GT2", r"phantom gt ?2"),
    "nike-phantom-gx": ("Nike Phantom GX", r"phantom gx(?! ?2)"),
    "nike-phantom-gx-2": ("Nike Phantom GX 2", r"phantom gx ?2"),
    "nike-phantom-6": ("Nike Phantom 6", r"phantom 6\b"),
    "nike-phantom-luna": ("Nike Phantom Luna", r"phantom luna"),
    # Nike Tiempo / control
    **{f"nike-tiempo-legend-{n}": (f"Nike Tiempo Legend {n}", rf"legend {n}\b") for n in range(3, 11)},
    "nike-tiempo-maestro": ("Nike Tiempo Maestro", r"tiempo maestro"),
    "nike-magista-obra-1": ("Nike Magista Obra", r"magista obra(?! 2)"),
    "nike-magista-obra-2": ("Nike Magista Obra 2", r"magista obra 2"),
    "nike-magista-opus-1": ("Nike Magista Opus", r"magista opus(?! 2)"),
    "nike-magista-opus-2": ("Nike Magista Opus 2", r"magista opus 2"),
    "nike-ctr360-maestri-1": ("Nike CTR360 Maestri", r"maestri(?! (2|3))"),
    "nike-ctr360-maestri-2": ("Nike CTR360 Maestri 2", r"maestri 2"),
    "nike-ctr360-maestri-3": ("Nike CTR360 Maestri 3", r"maestri 3"),
    "nike-total-90-laser-3": ("Nike Total 90 Laser 3", r"laser 3"),
    "nike-total-90-laser-4": ("Nike Total 90 Laser 4", r"laser 4"),
    # adidas
    "adidas-adipure-11pro": ("adidas adiPure 11Pro", r"adipure 11 ?pro"),
    "adidas-11pro": ("adidas 11Pro", r"(?<!adipure )\b11 ?pro\b"),
    "adidas-ace-15": ("adidas Ace 15.1", rf"\bace ?15{N}"),
    "adidas-ace-16": ("adidas Ace 16+", rf"\bace ?16{N}"),
    "adidas-ace-17": ("adidas Ace 17+", rf"\bace ?17{N}"),
    "adidas-copa-19": ("adidas Copa 19+", rf"copa ?19{N}"),
    "adidas-copa-20": ("adidas Copa 20+", rf"copa ?20{N}"),
    "adidas-copa-sense": ("adidas Copa Sense", r"copa sense"),
    "adidas-copa-pure": ("adidas Copa Pure", r"copa pure"),
    "_adidas-copa-mundial": ("adidas Copa Mundial", r"copa mundial"),
    "adidas-f50-adizero": ("adidas F50 adizero", r"f50 adizero|adizero f50|f50 primeknit"),
    "adidas-f50-itunit": ("adidas F50 tunit", r"f50 i?tunit"),
    "adidas-f50-hyperfast": ("adidas F50 Hyperfast", r"f50 hyperfast"),
    "adidas-f50-elite": ("adidas F50 Elite 2024", r"f50 elite|f50\+|\bf50 (?!adizero|i?tunit|hyperfast|primeknit)"),
    "adidas-nemeziz-17": ("adidas Nemeziz 17+", rf"nemeziz ?17{N}"),
    "adidas-nemeziz-18": ("adidas Nemeziz 18+", rf"nemeziz ?18{N}"),
    "adidas-nemeziz-19": ("adidas Nemeziz 19+", rf"nemeziz ?19{N}"),
    "adidas-predator-lz": ("adidas Predator LZ", r"predator lz|lethal zones"),
    "adidas-predator-instinct": ("adidas Predator Instinct", r"predator instinct"),
    "_adidas-predator-18": ("adidas Predator 18+", rf"predator ?18{N}"),
    "_adidas-predator-19": ("adidas Predator 19+", rf"predator ?19{N}"),
    "_adidas-predator-20": ("adidas Predator 20+", rf"predator ?20{N}|predator mutator"),
    "_adidas-predator-freak": ("adidas Predator Freak", r"predator freak"),
    "adidas-predator-accuracy": ("adidas Predator Accuracy", r"predator accuracy"),
    "_adidas-predator-edge": ("adidas Predator Edge", r"predator edge"),
    "adidas-predator-ft": ("adidas Predator Elite FT", r"predator (elite )?(ft\b|fold|tongue)|predator (24|25|elite)\b"),
    "adidas-x-15": ("adidas X 15.1", rf"\bx ?15{N}"),
    "adidas-x-16": ("adidas X 16+", rf"\bx ?16{N}"),
    "adidas-x-17": ("adidas X 17+", rf"\bx ?17{N}"),
    "adidas-x-18": ("adidas X 18+", rf"\bx ?18{N}"),
    "adidas-x-19": ("adidas X 19+", rf"\bx ?19{N}"),
    "adidas-x-ghosted": ("adidas X Ghosted", r"ghosted"),
    "adidas-x-speedflow": ("adidas X Speedflow", r"speedflow"),
    "adidas-x-speedportal": ("adidas X Speedportal", r"speedportal"),
    "adidas-x-crazyfast": ("adidas X Crazyfast", r"crazyfast"),
    # Puma / Mizuno
    "puma-evopower": ("Puma evoPOWER", r"evo ?power"),
    "puma-future": ("Puma Future Ultimate", r"puma future|future (z|\d)"),
    "puma-ultra": ("Puma Ultra Ultimate", r"puma ultra|ultra (ultimate|\d)"),
    "mizuno-morelia": ("Mizuno Morelia", r"morelia"),
}

COMPILED = {h: re.compile(rx) for h, (_, rx) in GENERATIONS.items()}

ROMAN = {"ii": "2", "iii": "3", "iv": "4", "v": "5", "vi": "6", "vii": "7", "viii": "8", "ix": "9", "x": "10", "xi": "11"}
_ROMAN_RX = re.compile(r"\b(vapor|superfly|legend|maestri|laser|obra|opus|phantom|hypervenom)\s+(ii|iii|iv|vi{0,3}|ix|xi?)\b")

# Takedowns, turf/indoor and kids models fit or feel differently from the elites we sell
EXCLUDE = re.compile(
    r"\b(academy|club|veloce|victory|vortex|phade|phelon|phatal|phinish|kids?|junior|jr|"
    r"tf|ic|turf|indoor|futsal|street|astro|league|ligera|roshe|rio|genio|umbro)\b"
    r"|(?<!adidas 11 )(?<!adipure 11 )(?<!adizero 11 )\bpro\b(?! (footballer|player)s?\b)|\b\d{2}\.[234]\b"
)


def normalise(title: str) -> str:
    t = title.lower().replace("’", "'")
    t = _ROMAN_RX.sub(lambda m: f"{m.group(1)} {ROMAN[m.group(2)]}", t)
    t = re.sub(r"\s+", " ", t)
    return t


def tag(title: str):
    """Generation handles a title is about (empty if none or excluded)."""
    t = normalise(title)
    if EXCLUDE.search(t):
        return []
    return [h for h, rx in COMPILED.items() if rx.search(t)]
