from dataclasses import dataclass


@dataclass(frozen=True)
class BoardTemplate:
    key: str
    name: str
    offset_in: tuple[int, int]        # added to height in inches -> (min, max) board length
    length_clamp_in: tuple[int, int]  # board length is never outside this range
    volume_per_kg: tuple[float, float]  # liters per kg of body weight -> (min, max)
    fins_key: str
    why: str


@dataclass(frozen=True)
class FinSetup:
    name: str
    why: str


FINS: dict[str, FinSetup] = {
    "two_plus_one": FinSetup(
        name="2+1 (center fin plus two side fins)",
        why="Steady and forgiving, which helps while you learn to control the board.",
    ),
    "thruster": FinSetup(
        name="Thruster (three fins)",
        why="The all-round setup: good grip and drive, and easy to turn.",
    ),
    "quad": FinSetup(
        name="Quad (four fins)",
        why="Fast and loose, with extra speed in smaller or softer waves.",
    ),
    "twin": FinSetup(
        name="Twin (two fins)",
        why="Very quick and skatey, best once you are comfortable in the water.",
    ),
}

LEASH_CORD: dict[str, str] = {
    "beginner": "standard",
    "intermediate": "standard",
    "expert": "comp",
}

LEASH_WHY: dict[str, str] = {
    "standard": "A thicker cord that holds up well to the knocks of everyday surfing.",
    "comp": "A thinner cord that creates less drag, for surfers who rarely fall.",
}

# Starting ratios. These are rules of thumb, tuned by hand, not shop advice.
BOARD_TEMPLATES: dict[str, list[BoardTemplate]] = {
    "beginner": [
        BoardTemplate(
            key="soft_top_longboard",
            name="Soft-top longboard",
            offset_in=(26, 38),
            length_clamp_in=(84, 114),
            volume_per_kg=(0.90, 1.05),
            fins_key="two_plus_one",
            why="Lots of volume and length make it very stable, so catching waves is easy. The foam top is forgiving when you fall.",
        ),
        BoardTemplate(
            key="soft_top_mini_mal",
            name="Soft-top mini-mal",
            offset_in=(16, 26),
            length_clamp_in=(84, 100),
            volume_per_kg=(0.85, 1.00),
            fins_key="two_plus_one",
            why="Still stable, but shorter and easier to carry and turn. A good next step as your balance improves.",
        ),
        BoardTemplate(
            key="soft_top_funboard",
            name="Soft-top funboard",
            offset_in=(12, 22),
            length_clamp_in=(84, 96),
            volume_per_kg=(0.80, 0.95),
            fins_key="thruster",
            why="A shorter foam board that turns more easily. It suits you if you are fit and learning quickly.",
        ),
    ],
    "intermediate": [
        BoardTemplate(
            key="funboard",
            name="Funboard",
            offset_in=(6, 16),
            length_clamp_in=(78, 96),
            volume_per_kg=(0.60, 0.75),
            fins_key="thruster",
            why="Plenty of float to catch waves early, with enough shape to start turning properly.",
        ),
        BoardTemplate(
            key="mid_length",
            name="Mid-length",
            offset_in=(12, 24),
            length_clamp_in=(84, 102),
            volume_per_kg=(0.60, 0.75),
            fins_key="two_plus_one",
            why="Smooth and fast down the line, and still easy to paddle. Great for flowing, relaxed surfing.",
        ),
        BoardTemplate(
            key="fish",
            name="Fish",
            offset_in=(-2, 6),
            length_clamp_in=(66, 84),
            volume_per_kg=(0.55, 0.68),
            fins_key="quad",
            why="Short and wide, so it paddles well and has speed in smaller waves.",
        ),
    ],
    "expert": [
        BoardTemplate(
            key="shortboard",
            name="Shortboard",
            offset_in=(-4, 2),
            length_clamp_in=(60, 80),
            volume_per_kg=(0.35, 0.45),
            fins_key="thruster",
            why="The high-performance standard: quick, responsive and built for sharp turns.",
        ),
        BoardTemplate(
            key="hybrid",
            name="Hybrid",
            offset_in=(-2, 4),
            length_clamp_in=(62, 82),
            volume_per_kg=(0.40, 0.50),
            fins_key="quad",
            why="A little more volume than a shortboard, so it catches waves earlier in softer conditions.",
        ),
        BoardTemplate(
            key="fish",
            name="Fish",
            offset_in=(-6, 0),
            length_clamp_in=(60, 76),
            volume_per_kg=(0.42, 0.50),
            fins_key="twin",
            why="Short, wide and fast, with a loose and playful feel in small to medium waves.",
        ),
    ],
}