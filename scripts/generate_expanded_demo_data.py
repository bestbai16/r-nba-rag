from __future__ import annotations

import json
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
OUTPUT_PATH = ROOT / "data" / "expanded_demo_threads.json"

SCENARIOS = [
    {
        "slug": "luka_lakers_aftershock",
        "season": "2024-25",
        "created_at": "2025-02-08T18:10:00",
        "team_tags": ["Los Angeles Lakers", "Dallas Mavericks"],
        "player_tags": ["Luka Doncic", "LeBron James", "Anthony Davis"],
        "title": "How are fans feeling about Luka Doncic joining the Lakers?",
        "selftext": "The thread kept circling around championship upside, how strange the trade still feels, and whether the defense can hold together in the playoffs.",
        "optimistic_take": "the offense suddenly has a much higher ceiling",
        "concern_take": "the roster still looks vulnerable on the defensive glass",
        "swing_factor": "Luka and LeBron could overwhelm teams late if the spacing works",
        "narrative_take": "Mavs fans sound stunned while Lakers fans are bouncing between disbelief and hope",
    },
    {
        "slug": "mavs_post_trade_identity",
        "season": "2024-25",
        "created_at": "2025-02-10T20:15:00",
        "team_tags": ["Dallas Mavericks"],
        "player_tags": ["Kyrie Irving", "Dereck Lively II"],
        "title": "Can the Mavericks rebuild their identity fast after the Luka shock?",
        "selftext": "A lot of the discussion sounded less like pure anger and more like fans trying to figure out what the next version of the team is supposed to be.",
        "optimistic_take": "there is at least a path to a more balanced roster over time",
        "concern_take": "nobody trusts the short-term shot creation burden",
        "swing_factor": "Kyrie can steady the offense for stretches, but the margin feels tiny",
        "narrative_take": "the fan mood feels bruised and skeptical rather than totally hopeless",
    },
    {
        "slug": "knicks_pacers_grit",
        "season": "2024-25",
        "created_at": "2025-04-29T05:20:00",
        "team_tags": ["New York Knicks", "Indiana Pacers"],
        "player_tags": ["Jalen Brunson", "Tyrese Haliburton"],
        "title": "Game thread reaction: Knicks survive another rock fight against the Pacers",
        "selftext": "Fans kept debating whether grit and shot-making can keep covering for the mileage on the rotation.",
        "optimistic_take": "Brunson keeps making the offense functional in ugly playoff possessions",
        "concern_take": "the rotation looks overextended every time the game slows down",
        "swing_factor": "if the supporting wings hit enough open threes, the Knicks feel dangerous",
        "narrative_take": "the thread sounds proud, stressed, and a little exhausted all at once",
    },
    {
        "slug": "celtics_nuggets_preview",
        "season": "2023-24",
        "created_at": "2024-03-08T17:00:00",
        "team_tags": ["Boston Celtics", "Denver Nuggets"],
        "player_tags": ["Jayson Tatum", "Nikola Jokic"],
        "title": "Do Celtics vs Nuggets still feel like the cleanest Finals preview?",
        "selftext": "A lot of the comments read like people trust Boston's depth but still default to Jokic when the series gets tense.",
        "optimistic_take": "Boston has enough spacing and depth to pressure Denver for a full series",
        "concern_take": "Jokic still makes every defensive answer feel temporary",
        "swing_factor": "the matchup flips if Boston wins the non-Jokic minutes comfortably",
        "narrative_take": "neutral fans respect Boston more than last year but still trust Denver's poise",
    },
    {
        "slug": "spurs_wemby_growth",
        "season": "2024-25",
        "created_at": "2025-01-18T20:45:00",
        "team_tags": ["San Antonio Spurs"],
        "player_tags": ["Victor Wembanyama"],
        "title": "Is the Spurs optimism around Victor Wembanyama getting out of control?",
        "selftext": "The comments split between people dreaming about a future contender and people warning that the roster still needs real creation.",
        "optimistic_take": "Wembanyama already warps games on defense in a star-level way",
        "concern_take": "the roster still needs more reliable perimeter creation",
        "swing_factor": "if the shooting around him stabilizes, the rebuild will look much faster",
        "narrative_take": "fans sound thrilled by the ceiling but aware that the timeline is still early",
    },
    {
        "slug": "warriors_after_klay",
        "season": "2024-25",
        "created_at": "2024-07-02T16:30:00",
        "team_tags": ["Golden State Warriors", "Dallas Mavericks"],
        "player_tags": ["Klay Thompson", "Stephen Curry"],
        "title": "What does Klay leaving mean for how fans see the Warriors now?",
        "selftext": "The discussion felt emotional and reflective, with a lot of back-and-forth over whether the ending was avoidable.",
        "optimistic_take": "a cleaner roster around Steph could still produce a credible playoff push",
        "concern_take": "the franchise aura feels smaller without the old core intact",
        "swing_factor": "how much shot creation they can add around Curry changes the whole vibe",
        "narrative_take": "the thread sounds nostalgic first and argumentative second",
    },
    {
        "slug": "thunder_contender_pressure",
        "season": "2024-25",
        "created_at": "2025-03-14T02:05:00",
        "team_tags": ["Oklahoma City Thunder"],
        "player_tags": ["Shai Gilgeous-Alexander", "Chet Holmgren", "Jalen Williams"],
        "title": "Have the Thunder moved from fun story to real title pressure?",
        "selftext": "Fans were mostly past the cute-upstart framing and were arguing about whether Oklahoma City already has enough playoff counters.",
        "optimistic_take": "the defense and decision-making look unusually mature for such a young core",
        "concern_take": "the half-court offense can still get a little light on size",
        "swing_factor": "Chet's shot profile and rim protection change the playoff ceiling",
        "narrative_take": "the mood feels confident, but the expectations are clearly heavier now",
    },
    {
        "slug": "wolves_defense_window",
        "season": "2024-25",
        "created_at": "2025-01-26T04:40:00",
        "team_tags": ["Minnesota Timberwolves"],
        "player_tags": ["Anthony Edwards", "Rudy Gobert", "Karl-Anthony Towns"],
        "title": "Do fans trust the Wolves' defense enough to believe in another deep run?",
        "selftext": "The thread mostly revolved around whether Anthony Edwards can be the steady offensive answer when the game gets cramped late.",
        "optimistic_take": "the defense still gives Minnesota a playoff baseline most teams would kill for",
        "concern_take": "the offense can flatten out when the shot diet gets predictable",
        "swing_factor": "Edwards taking another step as a late-clock scorer changes everything",
        "narrative_take": "fans sound more serious about contention now, which also makes them more impatient",
    },
    {
        "slug": "bucks_fit_questions",
        "season": "2024-25",
        "created_at": "2025-02-21T06:10:00",
        "team_tags": ["Milwaukee Bucks"],
        "player_tags": ["Giannis Antetokounmpo", "Damian Lillard"],
        "title": "Are Bucks fans buying the Giannis-Dame fit yet?",
        "selftext": "Plenty of comments recognized the firepower, but the debate kept drifting back toward defense, age, and whether the rhythm ever fully clicked.",
        "optimistic_take": "the two-man offense still scares people when the spacing is clean",
        "concern_take": "the defensive margin looks thinner than a true contender usually wants",
        "swing_factor": "if the supporting cast defends above expectation, the entire outlook changes",
        "narrative_take": "the discussion feels half reassurance and half anxiety about the championship clock",
    },
    {
        "slug": "sixers_embiid_maxey_balance",
        "season": "2024-25",
        "created_at": "2025-01-10T03:25:00",
        "team_tags": ["Philadelphia 76ers"],
        "player_tags": ["Joel Embiid", "Tyrese Maxey"],
        "title": "Have the Sixers finally found a cleaner Embiid-Maxey balance?",
        "selftext": "The comments sounded impressed by Maxey's growth but still tense about how fragile the top-end outcome feels if Embiid isn't fully right.",
        "optimistic_take": "Maxey gives the offense much more pace and elasticity than before",
        "concern_take": "everyone is still holding their breath over Embiid's health",
        "swing_factor": "if the role players hit enough catch-and-shoot looks, the stars become a nightmare",
        "narrative_take": "fans sound encouraged by the shape of the team and worried by the usual postseason questions",
    },
    {
        "slug": "suns_balance_talk",
        "season": "2024-25",
        "created_at": "2025-02-02T01:55:00",
        "team_tags": ["Phoenix Suns"],
        "player_tags": ["Kevin Durant", "Devin Booker", "Bradley Beal"],
        "title": "Why does every Suns debate come back to balance and depth?",
        "selftext": "The thread turned into a referendum on whether star talent alone can cover for lineup instability over a full playoff series.",
        "optimistic_take": "Booker and Durant still generate enough tough-shot offense to scare anybody",
        "concern_take": "the connective pieces still do not feel settled",
        "swing_factor": "Beal's health and willingness to scale his role affect the whole ecosystem",
        "narrative_take": "fans sound intrigued by the talent and tired of the same structural question",
    },
    {
        "slug": "heat_playoff_belief",
        "season": "2024-25",
        "created_at": "2025-03-02T23:10:00",
        "team_tags": ["Miami Heat"],
        "player_tags": ["Jimmy Butler", "Bam Adebayo", "Tyler Herro"],
        "title": "Do fans still fear the Heat in spring, or has the aura faded?",
        "selftext": "The comments were less about regular-season numbers and more about whether people still buy Miami's playoff identity on instinct.",
        "optimistic_take": "Miami still looks dangerous whenever the defense and shot quality lock in together",
        "concern_take": "the margin for error feels thinner than the old playoff runs",
        "swing_factor": "how much downhill pressure Butler can still create swings the entire tone",
        "narrative_take": "the thread mixes respect, fatigue, and a lot of trust in Spoelstra",
    },
    {
        "slug": "cavs_backcourt_questions",
        "season": "2024-25",
        "created_at": "2025-01-30T02:45:00",
        "team_tags": ["Cleveland Cavaliers"],
        "player_tags": ["Donovan Mitchell", "Darius Garland", "Evan Mobley"],
        "title": "Is the Cavaliers' ceiling more about the backcourt or Mobley's jump?",
        "selftext": "Fans kept splitting between short-term win-now arguments and the bigger developmental case for a more versatile frontcourt future.",
        "optimistic_take": "Mitchell still gives Cleveland a dependable star scoring gear",
        "concern_take": "the smaller backcourt questions never stay buried for long",
        "swing_factor": "Mobley's offensive growth changes the geometry of the whole roster",
        "narrative_take": "the discussion sounds ambitious, but not fully aligned on the best team-building path",
    },
    {
        "slug": "rockets_young_core",
        "season": "2024-25",
        "created_at": "2025-02-15T05:00:00",
        "team_tags": ["Houston Rockets"],
        "player_tags": ["Alperen Sengun", "Jalen Green", "Amen Thompson"],
        "title": "Are Rockets fans ready to lock in on this young core?",
        "selftext": "The thread felt like a tug-of-war between excitement about the talent and uncertainty over which pieces feel most scalable long term.",
        "optimistic_take": "the defense and energy level look dramatically more coherent than a year ago",
        "concern_take": "shot creation hierarchy still feels unsettled on some nights",
        "swing_factor": "Sengun's offensive hub role raises the baseline if the spacing around him is real",
        "narrative_take": "fans sound energized, but they still want proof before declaring the rebuild solved",
    },
    {
        "slug": "magic_paolo_franz_leap",
        "season": "2024-25",
        "created_at": "2025-03-08T01:20:00",
        "team_tags": ["Orlando Magic"],
        "player_tags": ["Paolo Banchero", "Franz Wagner"],
        "title": "How real is the Magic leap with Paolo and Franz driving it?",
        "selftext": "The comments were heavy on defense, size, and whether Orlando has enough offensive polish to matter past round one.",
        "optimistic_take": "the size and defensive effort give Orlando a real nightly identity",
        "concern_take": "the half-court spacing still feels fragile",
        "swing_factor": "Paolo becoming a more efficient late-game creator would open everything up",
        "narrative_take": "the thread sounds proud of the progress and honest about the offensive limits",
    },
    {
        "slug": "grizzlies_ja_return",
        "season": "2024-25",
        "created_at": "2025-01-05T00:50:00",
        "team_tags": ["Memphis Grizzlies"],
        "player_tags": ["Ja Morant", "Jaren Jackson Jr.", "Desmond Bane"],
        "title": "Does Ja's return make the Grizzlies feel dangerous again right away?",
        "selftext": "A lot of the thread focused on how quickly Memphis can recover its edge after such a jagged stretch of roster instability.",
        "optimistic_take": "the pace and downhill pressure come back immediately when Ja is on the floor",
        "concern_take": "people still worry about lineup continuity and availability",
        "swing_factor": "Bane and Jaren give the team a strong backbone if the health finally settles",
        "narrative_take": "fans sound relieved to have their identity back and cautious about expecting too much too fast",
    },
    {
        "slug": "kings_playoff_ceiling",
        "season": "2024-25",
        "created_at": "2025-02-28T04:30:00",
        "team_tags": ["Sacramento Kings"],
        "player_tags": ["De'Aaron Fox", "Domantas Sabonis", "Keegan Murray"],
        "title": "Why do Kings debates keep landing on playoff ceiling instead of regular-season fun?",
        "selftext": "The comments mostly agreed the offense is enjoyable, but the sharper argument was whether Sacramento has enough counters against elite defenses.",
        "optimistic_take": "Fox still gives Sacramento a speed advantage few teams can match",
        "concern_take": "the defense remains hard to fully trust in a long series",
        "swing_factor": "Keegan Murray's growth as a two-way wing changes the seriousness of the roster",
        "narrative_take": "fans still enjoy the identity, but they want proof it scales in May",
    },
    {
        "slug": "clippers_health_tax",
        "season": "2024-25",
        "created_at": "2025-03-20T03:45:00",
        "team_tags": ["Los Angeles Clippers"],
        "player_tags": ["Kawhi Leonard", "Paul George", "James Harden"],
        "title": "Are Clippers fans tired of every conversation ending at health?",
        "selftext": "The thread had plenty of praise for the talent, but almost every optimistic case got interrupted by availability anxiety within a few comments.",
        "optimistic_take": "the half-court shot creation still looks playoff-caliber when everyone is available",
        "concern_take": "nobody trusts the roster to stay whole long enough",
        "swing_factor": "Kawhi's rhythm changes whether the team feels imposing or fragile",
        "narrative_take": "the mood feels weary because the theoretical upside is obvious and the trust is not",
    },
    {
        "slug": "pelicans_zion_shape",
        "season": "2024-25",
        "created_at": "2025-01-22T02:35:00",
        "team_tags": ["New Orleans Pelicans"],
        "player_tags": ["Zion Williamson", "Brandon Ingram", "CJ McCollum"],
        "title": "Can the Pelicans ever reach stability, or does every Zion stretch restart the same debate?",
        "selftext": "The comments bounced between excitement about the force Zion creates and frustration that the larger roster picture still feels unsettled.",
        "optimistic_take": "Zion bends the defense in ways very few players can replicate",
        "concern_take": "the roster hierarchy still feels fuzzy when the big names are all active",
        "swing_factor": "consistent health would let the team settle into something much cleaner",
        "narrative_take": "fans sound fascinated by the upside and exhausted by how temporary it can feel",
    },
    {
        "slug": "hawks_direction_check",
        "season": "2024-25",
        "created_at": "2025-02-12T01:05:00",
        "team_tags": ["Atlanta Hawks"],
        "player_tags": ["Trae Young", "Dejounte Murray"],
        "title": "What is the Hawks' actual direction right now?",
        "selftext": "A lot of the thread sounded like people trying to decide whether the team needs patience, a bigger trade, or a total reshaping of the core.",
        "optimistic_take": "Trae can still manufacture a strong offense almost by himself for stretches",
        "concern_take": "the roster fit questions still feel louder than the results",
        "swing_factor": "clarity around the backcourt pairing would calm a lot of the discourse",
        "narrative_take": "the mood is restless because the talent is real but the path still looks blurry",
    },
]


def build_comments(scenario: dict[str, object]) -> list[dict[str, object]]:
    slug = str(scenario["slug"])
    created_at = str(scenario["created_at"])
    players = list(scenario["player_tags"])
    first_player = players[0] if players else "the star"
    second_player = players[1] if len(players) > 1 else first_player
    teams = list(scenario["team_tags"])
    lead_team = teams[0] if teams else "the team"
    season = str(scenario["season"])

    comment_bodies = [
        (
            f"The optimistic case is that {scenario['optimistic_take']}. "
            f"A lot of fans are basically saying {first_player} raises the floor enough "
            f"that {lead_team} stops feeling like a cute story and starts feeling dangerous."
        ),
        (
            f"The pushback is still {scenario['concern_take']}. "
            f"That is the part of the roster discussion people keep returning to even when "
            f"the short-term results look strong."
        ),
        (
            f"The swing factor feels like this: {scenario['swing_factor']}. "
            f"If that piece lands, the entire conversation around {second_player} and this group changes fast."
        ),
        (
            f"The bigger narrative is that {scenario['narrative_take']}. "
            f"It feels like a very {season} thread where people are balancing upside against scars from earlier runs."
        ),
    ]

    comments = []
    for index, body in enumerate(comment_bodies, start=1):
        comments.append(
            {
                "id": f"{slug}_comment_{index}",
                "body": body,
                "author": f"sample_fan_{slug}_{index}",
                "score": 90 + (index * 17),
                "created_at": created_at,
                "permalink": (
                    f"https://www.reddit.com/r/nba/comments/{slug}/comment/{slug}_comment_{index}"
                ),
            }
        )
    return comments


def build_thread(scenario: dict[str, object]) -> dict[str, object]:
    slug = str(scenario["slug"])
    return {
        "id": slug,
        "title": scenario["title"],
        "selftext": scenario["selftext"],
        "author": f"sample_author_{slug}",
        "score": 420 + len(str(scenario["title"])),
        "created_at": scenario["created_at"],
        "permalink": f"https://www.reddit.com/r/nba/comments/{slug}",
        "url": f"https://www.reddit.com/r/nba/comments/{slug}",
        "season": scenario["season"],
        "team_tags": scenario["team_tags"],
        "player_tags": scenario["player_tags"],
        "comments": build_comments(scenario),
    }


def main() -> None:
    OUTPUT_PATH.parent.mkdir(parents=True, exist_ok=True)
    threads = [build_thread(scenario) for scenario in SCENARIOS]
    OUTPUT_PATH.write_text(json.dumps(threads, indent=2), encoding="utf-8")
    print(f"Wrote {len(threads)} synthetic threads to {OUTPUT_PATH}")


if __name__ == "__main__":
    main()
