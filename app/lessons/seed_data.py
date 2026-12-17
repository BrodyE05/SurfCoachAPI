"""Seed data for the 14 approved lessons (Stage 12).

The text is shown to users in the app. It follows
claude/lessons-outline-approved.md. The recap page with "Mark as done" is not
listed here: the app builds it from each lesson's key_points.
"""


def paragraph(text: str) -> dict:
    return {"type": "paragraph", "text": text}


def bullets(*items: str) -> dict:
    return {"type": "bullets", "items": list(items)}


def tip(text: str) -> dict:
    return {"type": "tip", "text": text}


def warning(text: str) -> dict:
    return {"type": "warning", "text": text}


def video(title: str, url: str, note: str) -> dict:
    return {"title": title, "url": url, "note": note}


def text_page(title: str, *blocks: dict) -> dict:
    return {"kind": "text", "title": title, "blocks": list(blocks)}


def video_page(title: str, intro: str, *videos: dict) -> dict:
    return {
        "kind": "video",
        "title": title,
        "blocks": [paragraph(intro)],
        "videos": list(videos),
    }


def mistakes_page(*items: str) -> dict:
    return {"kind": "mistakes", "title": "Common mistakes", "blocks": [bullets(*items)]}


LESSONS: list[dict] = [
    # ---------------------------------------------------------- getting started
    {
        "slug": "choosing-your-first-board",
        "topic": "getting-started",
        "title": "Choosing your first board",
        "summary": "Soft-top or hard board, and what the numbers on a board mean.",
        "skill_level": "beginner",
        "read_minutes": 6,
        "sort_order": 1,
        "key_points": [
            "Most beginners start on a soft-top.",
            "Volume is how much space a board takes up, and more volume floats better.",
            "Don't go small too soon.",
        ],
        "pages": [
            text_page(
                "Soft-top or hard board",
                paragraph(
                    "Most beginners start on a soft-top, a board with a foam surface. "
                    "It is more forgiving while you learn, and softer if it bumps you."
                ),
                paragraph(
                    "A hard board has a hard outer shell. Many surfers move to one "
                    "once the basics feel comfortable."
                ),
                tip(
                    "Volume is how much space a board takes up, measured in liters. "
                    "More volume floats you better."
                ),
            ),
            video_page(
                "Sizing your board",
                "A board is described by its length, width and volume. These videos "
                "show how to think about all three.",
                video(
                    "Best Surfboard for Beginners: How to Choose the Right Size (ISA Coach Guide)",
                    "https://www.youtube.com/watch?v=FWtdjKbFqaU",
                    "Watch for how board size relates to the surfer.",
                ),
                video(
                    "What Size Surfboard Do I Need?",
                    "https://www.youtube.com/watch?v=Xgw8Wi2aIe4",
                    "Watch for how to read the numbers on a board.",
                ),
            ),
            video_page(
                "Foam board basics",
                "A closer look at foam boards and taking your first steps on one.",
                video(
                    "How to Choose Your First Foamie Surfboard",
                    "https://www.youtube.com/watch?v=Dfzev9WktSU",
                    "Watch for what to look for in a first foam board.",
                ),
                video(
                    "Kale Brock: First Steps To Start Surfing (older)",
                    "https://www.youtube.com/watch?v=GwUXJIX1wXM",
                    "Watch for the first steps before you get in the water.",
                ),
            ),
            mistakes_page(
                "Going too small too soon.",
                "Buying for the surfer you want to be, not the one you are today.",
                "Ignoring volume.",
            ),
        ],
    },
    {
        "slug": "reading-the-beach",
        "topic": "getting-started",
        "title": "Before you paddle out: reading the beach",
        "summary": "Watch the water, know the flags, check the tide and bring a buddy.",
        "skill_level": "beginner",
        "read_minutes": 5,
        "sort_order": 2,
        "key_points": [
            "Watch the water for 10 to 20 minutes before paddling out.",
            "Check the flags and signs at your beach.",
            "Check the tide, surf with a friend and tell someone your plan.",
        ],
        "pages": [
            text_page(
                "Watch first",
                paragraph(
                    "Before you paddle out, spend 10 to 20 minutes watching the water "
                    "from the beach."
                ),
                bullets(
                    "How big are the waves?",
                    "Where are the currents?",
                    "Are there any hazards?",
                    "How crowded is it?",
                ),
            ),
            text_page(
                "Know the flags",
                paragraph("These are the standard US Lifesaving Association flags."),
                bullets(
                    "Green: low hazard.",
                    "Yellow: medium hazard, with moderate surf and/or currents.",
                    "Red: high hazard.",
                    "Double red: the water is closed to the public.",
                    "Purple: marine pests such as jellyfish.",
                ),
                paragraph(
                    "In Southern California, a black ball flag marks an area where "
                    "hard boards like surfboards are not allowed."
                ),
                warning(
                    "Flags are not used everywhere and their meanings can vary. "
                    "Check the signs at your beach."
                ),
            ),
            text_page(
                "Tides and a buddy",
                paragraph(
                    "Check the tide so you don't get trapped walking around a point. "
                    "Rip currents are often strongest at low tide."
                ),
                tip(
                    "Surf with a friend, and tell someone where you are going and when "
                    "you will be back."
                ),
            ),
            video_page(
                "Watch it",
                "Reading the water and staying safe before you paddle out.",
                video(
                    "Why Watching It For 20 Minutes Will x2 Your Wave Count + Save You Energy",
                    "https://www.youtube.com/watch?v=cSD1U-diprk",
                    "Watch for what to look at while you wait on the beach.",
                ),
                video(
                    "Surf Safety Tips Every Beginner Must Know Before Paddling Out",
                    "https://www.youtube.com/watch?v=A3VXnVCe4jU",
                    "Watch for the checks to make before you get in.",
                ),
                video(
                    "Beach Safety: How to Read Beach Signs (lifeguard Mick Di Betta)",
                    "https://www.youtube.com/watch?v=Cz-VZ-lTkJw",
                    "An Australian lifeguard, so signs may differ here. Check the signs "
                    "at your beach.",
                ),
            ),
            mistakes_page(
                "Skipping the beach check.",
                "Ignoring flags and signs.",
                "Surfing alone.",
                "Surfing above your ability.",
            ),
        ],
    },
    {
        "slug": "paddling",
        "topic": "getting-started",
        "title": "Paddling",
        "summary": "Where to lie on the board and how to paddle well.",
        "skill_level": "beginner",
        "read_minutes": 5,
        "sort_order": 3,
        "key_points": [
            "Lie centered, with your back arched, head up and feet together.",
            "Avoid wide, splashy strokes.",
            "Keep your head up.",
        ],
        "pages": [
            text_page(
                "Where to lie on the board",
                bullets(
                    "Lie along the middle of the board.",
                    "Arch your back.",
                    "Keep your head up.",
                    "Keep your feet together.",
                ),
                tip("A good sign is the nose sitting just clear of the water."),
            ),
            video_page(
                "The stroke",
                "A stroke has three parts: your hand goes in, pulls, then comes back "
                "around.",
                video(
                    "How to Paddle on a Surfboard: Catch More Waves With Less Effort (ISA Coach Guide)",
                    "https://www.youtube.com/watch?v=pOYhIflR8ms",
                    "Watch for how the hand enters the water.",
                ),
                video(
                    "Maximize your propulsion with the proper paddling technique",
                    "https://www.youtube.com/watch?v=VVUI2npmMuY",
                    "Watch for the pull and the recovery.",
                ),
            ),
            video_page(
                "Paddling faster with less effort",
                "Good technique gets you more speed than splashing harder.",
                video(
                    "How to paddle as fast as other surfers in the line up?",
                    "https://www.youtube.com/shorts/bHyGBTTgdpg",
                    "Watch for what helps you keep up.",
                ),
            ),
            mistakes_page(
                "Lying too far back or too far forward.",
                "Wide, splashy strokes.",
                "Keeping your head down.",
            ),
        ],
    },
    {
        "slug": "the-pop-up",
        "topic": "getting-started",
        "title": "The pop-up",
        "summary": "Get from lying to standing in one smooth motion.",
        "skill_level": "beginner",
        "read_minutes": 6,
        "sort_order": 4,
        "key_points": [
            "The pop-up takes you from lying to standing in one motion.",
            "Practice it on land first.",
            "Look ahead, not down.",
        ],
        "pages": [
            text_page(
                "What the pop-up is and why it matters",
                paragraph(
                    "The pop-up is the move from lying on your board to standing on it, "
                    "in one motion."
                ),
                paragraph("Every wave you ride starts with it, so it is worth practicing."),
            ),
            video_page(
                "Step by step",
                "Pay attention to where the hands and feet go.",
                video(
                    "How to Pop Up on a Surfboard: Stand Up every Time (ISA Coach Guide)",
                    "https://www.youtube.com/watch?v=zfuwLErA4vo",
                    "Watch for hand and foot placement.",
                ),
                video(
                    "Master Your Pop-Up: Technique & Timing",
                    "https://www.youtube.com/watch?v=2XOIFuBhz2U",
                    "Watch for when to start the pop-up.",
                ),
                video(
                    "How To Pop Up on a Surfboard: Made Easy (2 methods)",
                    "https://www.youtube.com/watch?v=17IcozvuqWo",
                    "Watch both methods and see which suits you.",
                ),
                video(
                    "Kale Brock: The Secrets To A Great Pop Up (older)",
                    "https://www.youtube.com/watch?v=7bUHWccn7vs",
                    "Watch for the faults to fix.",
                ),
            ),
            text_page(
                "Practice on land first",
                paragraph(
                    "Drill the movement on the beach or at home before you try it in "
                    "the water."
                ),
                tip("Go slowly at first, then speed up as the movement feels natural."),
            ),
            mistakes_page(
                "Going to your knees.",
                "Looking down.",
                "Placing your hands too far forward or too far back.",
            ),
        ],
    },
    # ------------------------------------------------------------- in the water
    {
        "slug": "surf-etiquette",
        "topic": "in-the-water",
        "title": "Surf etiquette and right of way",
        "summary": "Who gets the wave, and how to share the water.",
        "skill_level": "beginner",
        "read_minutes": 7,
        "sort_order": 5,
        "key_points": [
            "The surfer closest to the peak has priority.",
            "Don't drop in and don't snake.",
            "Hold on to your board.",
        ],
        "pages": [
            text_page(
                "Right of way",
                paragraph(
                    "The peak is the steepest part of the wave, where it is breaking. "
                    "The surfer closest to the peak has priority, and everyone else "
                    "gives way."
                ),
                paragraph(
                    "A surfer already riding a wave has right of way over someone "
                    "paddling."
                ),
                tip("Watch the lineup before you join it. Local habits vary."),
            ),
            text_page(
                "Don't drop in, don't snake",
                bullets(
                    "Dropping in means taking off ahead of a surfer who has priority.",
                    "Snaking means paddling around someone to get closer to the peak.",
                ),
            ),
            text_page(
                "Paddling out and loose boards",
                paragraph(
                    "Paddle wide around the breaking zone, not through the path of "
                    "people riding waves."
                ),
                warning("Hold on to your board. A loose board is a hard projectile."),
            ),
            video_page(
                "Etiquette in action",
                "See priority play out on real waves.",
                video(
                    "Surf Etiquette and Priority Rules",
                    "https://www.youtube.com/shorts/svheX7uVdp4",
                    "Watch for who has priority.",
                ),
                video(
                    "This is What Good Surf Etiquette Looks Like",
                    "https://www.youtube.com/watch?v=fMKRhEeX-rI",
                    "Watch how surfers give way to each other.",
                ),
                video(
                    "Surfing Priority Explained: Know Who Has Right of Way",
                    "https://www.youtube.com/watch?v=eYV9l38Jf1g",
                    "Watch for where each surfer is compared with the peak.",
                ),
            ),
            mistakes_page(
                "Hogging waves.",
                "Not calling your direction.",
                "Going for waves above your level.",
                "Not apologizing. If you drop in or get in someone's way, apologize quickly.",
            ),
        ],
    },
    {
        "slug": "getting-past-the-whitewater",
        "topic": "in-the-water",
        "title": "Getting out past the whitewater",
        "summary": "Get through breaking waves with the turtle roll.",
        "skill_level": "beginner",
        "read_minutes": 5,
        "sort_order": 6,
        "key_points": [
            "Use a turtle roll on a big board.",
            "Duck dives are for smaller boards.",
            "Keep hold of your board.",
        ],
        "pages": [
            text_page(
                "Why this matters",
                paragraph(
                    "To catch green waves you first have to get past the breaking ones."
                ),
                paragraph("A large beginner board is hard to push under the water."),
            ),
            video_page(
                "The turtle roll",
                "Roll over so the board is above you and the wave passes over. It works "
                "best with big soft-tops and longboards.",
                video(
                    "How to Turtle Roll on a Longboard: Get Through Any Wave (ISA Coach Guide)",
                    "https://www.youtube.com/watch?v=Ez9TbXFS2yk",
                    "Watch for grip, timing and body position.",
                ),
                video(
                    "How to turtle roll through white water",
                    "https://www.youtube.com/watch?v=4sueyMK_C7M",
                    "Watch for when the roll starts.",
                ),
                video(
                    "How to Surf: The Turtle Dive",
                    "https://www.youtube.com/shorts/N9J1CnQaSy8",
                    "Watch the whole movement from start to finish.",
                ),
            ),
            text_page(
                "Duck dive vs turtle roll",
                paragraph(
                    "A duck dive pushes the board under the wave. It suits smaller "
                    "boards with less volume."
                ),
                paragraph(
                    "Boards with a lot of volume are very hard to push underwater, so "
                    "use a turtle roll instead."
                ),
            ),
            mistakes_page(
                "Letting go of the board.",
                "Starting too late.",
                "Not building speed first.",
            ),
        ],
    },
    {
        "slug": "catching-your-first-wave",
        "topic": "in-the-water",
        "title": "Catching your first wave (whitewater)",
        "summary": "Learn your timing on broken waves first.",
        "skill_level": "beginner",
        "read_minutes": 6,
        "sort_order": 7,
        "key_points": [
            "Start in the whitewater.",
            "Look, paddle hard, then pop up.",
            "Look toward the beach, not at your board.",
        ],
        "pages": [
            text_page(
                "Start in the whitewater",
                paragraph(
                    "Broken waves, the whitewater, are the safest place to learn timing "
                    "and the pop-up."
                ),
                paragraph(
                    "Whitewater pushes you forward. Green (unbroken) waves move on their "
                    "own energy, and you have to match their speed."
                ),
            ),
            video_page(
                "Timing and wave choice",
                "When to start paddling, and which waves to pick.",
                video(
                    "How To Master Inside Waves",
                    "https://www.youtube.com/watch?v=20G5R-bzvV0",
                    "Watch for whitewater skills close to shore.",
                ),
                video(
                    "How to Catch Whitewash Waves: Beginner Surfing Tips for Faster Progress",
                    "https://www.youtube.com/shorts/gKi62vTGVzY",
                    "Watch for when the paddling starts.",
                ),
                video(
                    "Kale Brock: How To Paddle Into Waves Like A Pro (older)",
                    "https://www.youtube.com/watch?v=cPHHjp59NPg",
                    "Watch for paddle timing.",
                ),
            ),
            text_page(
                "Look, paddle, pop up",
                bullets(
                    "Look over your shoulder to see the wave coming.",
                    "Paddle hard as the wave reaches you.",
                    "Pop up once you feel it pick you up.",
                ),
            ),
            mistakes_page(
                "Standing up too early.",
                "Paddling too late.",
                "Looking at your board instead of the beach.",
                "Paddling too weakly or lying in the wrong spot, which causes missed "
                "waves or nosedives.",
            ),
        ],
    },
    {
        "slug": "catching-green-waves",
        "topic": "in-the-water",
        "title": "Catching green (unbroken) waves",
        "summary": "Step up from whitewater to unbroken waves.",
        "skill_level": "intermediate",
        "read_minutes": 8,
        "sort_order": 8,
        "key_points": [
            "Start on small, slow waves around waist high.",
            "Paddle fast enough to match the wave.",
            "If someone is deeper than you, don't paddle.",
        ],
        "pages": [
            text_page(
                "Are you ready?",
                paragraph(
                    "Trying green waves too early is a common beginner mistake. It leads "
                    "to frustration and bad habits."
                ),
                paragraph(
                    "This is one of the hardest steps up for beginners and intermediates, "
                    "so give it time."
                ),
            ),
            text_page(
                "Why green waves are different",
                paragraph(
                    "Whitewater pushes you. A green wave moves on its own energy, so you "
                    "need to paddle fast enough to match its speed."
                ),
                paragraph("A bigger board makes this easier."),
                tip("Start on small, slow green waves around waist high."),
            ),
            text_page(
                "Position and priority",
                paragraph(
                    "Look over your inside shoulder to check your position and who has "
                    "priority."
                ),
                warning(
                    "If another surfer is deeper (closer to the peak), they have "
                    "priority. Do not paddle."
                ),
            ),
            video_page(
                "Paddle for it",
                "Keep the board perpendicular to the wave and keep paddling as it lifts "
                "the tail. When you feel yourself speed up, start your pop-up and aim to "
                "be standing on the top half of the wave.",
                video(
                    "Beginner surf tutorial: how to catch a green wave (Lapoint Costa Rica)",
                    "https://www.youtube.com/watch?v=NcId9_Cjrdw",
                    "Watch the whole take-off.",
                ),
                video(
                    "Part One: How To Surf Green Waves",
                    "https://www.youtube.com/watch?v=Cb-OCVmCnew",
                    "Watch for how the surfer sets up for the wave.",
                ),
                video(
                    "How to Surf: Catching Unbroken Waves",
                    "https://www.youtube.com/watch?v=m-iL-ZD_TJc",
                    "Watch for paddle speed as the wave arrives.",
                ),
                video(
                    "How to position yourself to catch unbroken waves?",
                    "https://www.youtube.com/shorts/R6MwCVa4hrg",
                    "Watch for where to sit.",
                ),
                video(
                    "Kale Brock: How To Surf Unbroken Waves (older)",
                    "https://www.youtube.com/watch?v=11VpiZO-zZQ",
                    "Watch for timing and commitment.",
                ),
            ),
            mistakes_page(
                "Paddling too late.",
                "Not committing.",
                "Taking off over someone with priority.",
                "Going out when you are not ready.",
            ),
        ],
    },
    {
        "slug": "basic-turns",
        "topic": "in-the-water",
        "title": "Basic turns",
        "summary": "Use your eyes and back foot to start turning.",
        "skill_level": "intermediate",
        "read_minutes": 7,
        "sort_order": 9,
        "key_points": [
            "Look where you want to go.",
            "Your back foot is the main pivot.",
            "Bend your knees for the bottom turn.",
        ],
        "pages": [
            text_page(
                "Where your eyes go, the board goes",
                paragraph(
                    "Turn your head to look where you want to go, and keep looking there."
                ),
            ),
            text_page(
                "The back foot steers",
                paragraph(
                    "Your back foot is the main pivot point for turning. Your front foot "
                    "controls speed and where the nose points."
                ),
                bullets(
                    "More weight on the back foot makes a tighter pivot.",
                    "More weight on the front foot makes a longer, flowing arc.",
                ),
            ),
            text_page(
                "The bottom turn",
                paragraph("This is the first real turn on most waves."),
                bullets(
                    "Bend your knees to compress.",
                    "Look where you want to go.",
                    "Press on your back foot and engage the rail (the edge of the board).",
                    "Stand a little taller as you come back up the face of the wave.",
                ),
            ),
            video_page(
                "Watch it",
                "Trimming and turning on a wave.",
                video(
                    "How To Trim On A Wave: Beginner Surfing Tips You Need To Know! (Women + Waves)",
                    "https://www.youtube.com/watch?v=IQ2yles0GW8",
                    "Watch for how to hold your line along the wave.",
                ),
                video(
                    "How to transform your turns: top ten turning mistakes (Barefoot Surf Travel)",
                    "https://www.youtube.com/watch?v=TV30Mjy9Xx0",
                    "Watch for the mistakes you recognize.",
                ),
                video(
                    "How to improve your forehand and backhand bottom turn",
                    "https://www.youtube.com/watch?v=BVPkWeoXqas",
                    "Watch for the difference between forehand and backhand.",
                ),
                video(
                    "Kale Brock: Start Performing Big Turns In The Surf With These Tips (older)",
                    "https://www.youtube.com/watch?v=jgb46TbmNWE",
                    "Watch for body position through the turn.",
                ),
            ),
            mistakes_page(
                "Looking at your nose instead of the wave.",
                "Standing too tall.",
                "Not enough back-foot pressure, so you jump instead of turn.",
                "Leaning back during the turn, which costs speed.",
            ),
        ],
    },
    # -------------------------------------------------------- waves and safety
    {
        "slug": "rip-currents",
        "topic": "waves-and-safety",
        "title": "Rip currents",
        "summary": "What they are, how to spot one and what to do if caught.",
        "skill_level": "beginner",
        "read_minutes": 6,
        "sort_order": 10,
        "key_points": [
            "A rip pulls you away from shore, not under.",
            "If caught, relax and float first.",
            "Never swim straight back against the current.",
        ],
        "pages": [
            text_page(
                "What a rip current is",
                paragraph(
                    "A rip current is a channel of water flowing away from the shore at "
                    "surf beaches. It pulls you out, not under."
                ),
                paragraph(
                    "Rip currents account for more than 80% of rescues by surf beach "
                    "lifeguards."
                ),
                tip("People often call them riptides or undertow, but those names are wrong."),
            ),
            text_page(
                "How to spot one",
                bullets(
                    "A difference in water color.",
                    "A line of foam or debris moving out to sea.",
                    "A narrow gap of darker, calm-looking water between breaking waves.",
                ),
                tip("They are easier to see from a high spot, such as a dune or beach access."),
            ),
            text_page(
                "If you're caught",
                paragraph("First, relax and float."),
                paragraph(
                    "If you feel you can safely swim, swim out of the current by "
                    "following the shoreline, or toward breaking waves, then at an angle "
                    "toward the beach."
                ),
                paragraph("If you cannot reach shore, yell or wave for help."),
                warning("Do not swim straight back against the current."),
                paragraph(
                    "Swimming parallel to the shore and floating can both be right, "
                    "depending on the situation."
                ),
            ),
            video_page(
                "Watch it",
                "See what rip currents look like and how to get out of one.",
                video(
                    "\"Don't panic!\" How to survive rip currents and save fellow swimmers from them",
                    "https://www.youtube.com/watch?v=woxysERCh5E",
                    "Watch for how to stay calm and get help.",
                ),
                video(
                    "New guidance to spot and escape a rip current (ABC News)",
                    "https://www.youtube.com/watch?v=lofVgAzut6w",
                    "Watch for how to spot a rip before you get in.",
                ),
                video(
                    "How to Escape a Rip Current",
                    "https://www.youtube.com/shorts/xqVJA_QkIOw",
                    "Watch for the direction to swim.",
                ),
            ),
            mistakes_page(
                "Fighting the current.",
                "Panicking.",
                "Swimming straight in.",
                "Going in alone.",
                "Trying to rescue someone without a flotation device.",
            ),
        ],
    },
    {
        "slug": "reading-waves-and-the-lineup",
        "topic": "waves-and-safety",
        "title": "Reading waves and the lineup",
        "summary": "The parts of a wave and where to sit.",
        "skill_level": "beginner",
        "read_minutes": 6,
        "sort_order": 11,
        "key_points": [
            "The peak is where a wave breaks first.",
            "Watch before you paddle for a wave.",
            "Use the channel to paddle back out.",
        ],
        "pages": [
            text_page(
                "Parts of a wave",
                bullets(
                    "Peak: the first part of the wave to break.",
                    "Shoulder: the unbroken slope beside the peak.",
                    "Whitewater: the broken, foamy part.",
                ),
            ),
            video_page(
                "Reading a wave",
                "Learn to see what a wave will do before it reaches you.",
                video(
                    "How To Read Waves Surfing",
                    "https://www.youtube.com/watch?v=MYP6glYcAPs",
                    "Watch for wave structure and position in the lineup.",
                ),
                video(
                    "HOW TO READ WAVES | HOW TO SURF (Beginners Tutorial)",
                    "https://www.youtube.com/watch?v=V_zkno4DWc8",
                    "Watch for where the wave starts to break.",
                ),
                video(
                    "How to Read Waves, Part 1: Improving Wave Selection",
                    "https://www.youtube.com/watch?v=X3PDQCMvIWY",
                    "Watch for how to choose a wave.",
                ),
                video(
                    "Kale Brock: How to position yourself in the surf lineup (older)",
                    "https://www.youtube.com/watch?v=Zftjj9GV4kM",
                    "Watch for where to sit.",
                ),
            ),
            text_page(
                "Reading the lineup",
                bullets(
                    "Find the take-off spot, where waves are caught.",
                    "See where people are sitting.",
                    "Find the channel, the path for paddling back out.",
                ),
                tip(
                    "One coach tip: sit just inside the peak and watch 10 waves break "
                    "before you paddle for one."
                ),
            ),
            mistakes_page(
                "Paddling out through the peak.",
                "Sitting too deep.",
                "Sitting too far inside.",
            ),
        ],
    },
    {
        "slug": "falling-safely",
        "topic": "waves-and-safety",
        "title": "Falling safely",
        "summary": "Fall flat and protect your head.",
        "skill_level": "beginner",
        "read_minutes": 4,
        "sort_order": 12,
        "key_points": [
            "Fall flat so you don't go in deep.",
            "Cover your head and the base of your neck.",
            "Never dive in head first.",
        ],
        "pages": [
            text_page(
                "Land flat, cover your head",
                paragraph(
                    "Try to fall flat, so you don't go in deep: a belly flop on your "
                    "front, or a starfish shape on your back."
                ),
                tip("Use your arms to protect your head and the base of your neck."),
            ),
            video_page(
                "Watch it",
                "How to handle a wipeout.",
                video(
                    "How to fall safely while surfing",
                    "https://www.youtube.com/watch?v=u6uCqWhQc_g",
                    "Watch for how to land.",
                ),
                video(
                    "6 Easy Tips For Handling WIPEOUTS While Surfing",
                    "https://www.youtube.com/watch?v=1Iw12k4z8RU",
                    "Watch for what to do once you are under the water.",
                ),
                video(
                    "Surf Safety Tips Every Beginner Must Know Before Paddling Out",
                    "https://www.youtube.com/watch?v=A3VXnVCe4jU",
                    "Watch for the part on falling safely.",
                ),
            ),
            mistakes_page(
                "Diving in head first.",
                "Throwing your board away.",
                "Standing up too early in shallow water.",
            ),
        ],
    },
    # --------------------------------------------------------------- gear care
    {
        "slug": "setting-up-your-board",
        "topic": "gear-care",
        "title": "Setting up your board: wax, leash, fins",
        "summary": "Fit your leash and fins, and wax your board.",
        "skill_level": "beginner",
        "read_minutes": 6,
        "sort_order": 13,
        "key_points": [
            "The leash goes on your back ankle.",
            "Check your fins are the right way round.",
            "Wax the top of the board, never the bottom.",
        ],
        "pages": [
            text_page(
                "What you need",
                paragraph("The basic kit:"),
                bullets("Board", "Fins", "Leash", "Wax", "Sunscreen", "Wetsuit"),
            ),
            text_page(
                "The leash",
                paragraph(
                    "Fasten the cuff snugly on your back ankle, the one that trails when "
                    "you surf."
                ),
                bullets(
                    "Regular-foot surfers: right ankle.",
                    "Goofy-foot surfers: left ankle.",
                ),
                paragraph(
                    "To attach it, feed the string through the leash plug to make a "
                    "double loop, then fasten the velcro through both loops."
                ),
                warning(
                    "Don't leave the string so long that it hangs across the rail (the "
                    "edge of the board). It can cut grooves into it."
                ),
            ),
            text_page(
                "The fins",
                paragraph(
                    "Pop-in systems such as FCS II slot into the fin boxes. Longboard "
                    "fins use a screw."
                ),
                tip(
                    "Keep the fin box clean. A little wax on the base of the fin helps "
                    "it slide in."
                ),
            ),
            video_page(
                "Waxing",
                "Wax the deck (top), not the bottom. Find shade first, outline the area, "
                "cross-hatch it, then build up bumps.",
                video(
                    "How to Wax a Surfboard",
                    "https://www.youtube.com/watch?v=PdaIZ5etvmY",
                    "Watch for the order of the steps.",
                ),
                video(
                    "How To Properly Wax Your Surfboard",
                    "https://www.youtube.com/watch?v=2bwSK4EEcVI",
                    "Watch for how the bumps build up.",
                ),
                video(
                    "Proper Way To Install Your Legrope On Your Surfboard",
                    "https://www.youtube.com/watch?v=tsm-fm3U1Vw",
                    "About the leash (also called a legrope). Watch how it is tied on.",
                ),
                video(
                    "Kale Brock: SET UP YOUR NEW SURFBOARD (older)",
                    "https://www.youtube.com/watch?v=oZwFo093RKk",
                    "Watch for a full board setup.",
                ),
            ),
            mistakes_page(
                "Wearing the leash on the wrong leg.",
                "Fitting the fins backwards.",
                "Waxing the bottom of the board.",
                "Wrapping the leash around the fins, which causes tangles.",
            ),
        ],
    },
    {
        "slug": "wetsuits",
        "topic": "gear-care",
        "title": "Wetsuits: thickness, fit and care",
        "summary": "What the numbers mean, what to wear and how to look after it.",
        "skill_level": "beginner",
        "read_minutes": 5,
        "sort_order": 14,
        "key_points": [
            "In a 3/2, the torso is 3 mm and the arms and legs are 2 mm.",
            "Pick thickness by water temperature.",
            "Rinse your wetsuit in cold fresh water after use.",
        ],
        "pages": [
            text_page(
                "What \"3/2\" means",
                paragraph(
                    "Wetsuit numbers are neoprene thickness. In a 3/2, the torso is 3 mm "
                    "and the arms and legs are 2 mm."
                ),
                paragraph(
                    "The thicker torso keeps you warm. The thinner arms and legs make "
                    "paddling easier."
                ),
            ),
            text_page(
                "Thickness by water temperature",
                bullets(
                    "58 to 64°F: 3/2 fullsuit, often called the California standard.",
                    "52 to 58°F: 4/3 fullsuit.",
                    "43 to 52°F: 5/4 hooded fullsuit.",
                ),
                tip("Use this as a starting point. Brand size and temperature charts differ."),
            ),
            video_page(
                "Fit and choosing",
                "A wetsuit has to fit well to keep you warm.",
                video(
                    "Everything you need to know before BUYING A WETSUIT",
                    "https://www.youtube.com/watch?v=WnUf-mbRhKc",
                    "Watch for what to check before you buy.",
                ),
                video(
                    "How to choose a wetsuit? Tips for the perfect fit and warmth!",
                    "https://www.youtube.com/watch?v=c1kYmK4ouWQ",
                    "Watch for signs of a good fit.",
                ),
                video(
                    "Decathlon x Surfing England: How to Choose a Surf Wetsuit",
                    "https://www.youtube.com/watch?v=4ywbYp9OfkQ",
                    "Watch for how to pick the right suit.",
                ),
            ),
            text_page(
                "Care",
                paragraph(
                    "Rinse your wetsuit with cold, clean, fresh water as soon after use "
                    "as you can."
                ),
            ),
        ],
    },
]