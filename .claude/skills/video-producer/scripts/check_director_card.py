"""Gate: the Director's card must be complete and approved by the user before any shot list,
previz or critique. Exit code 1 = stop and ask the user.

  python3 .claude/skills/video-producer/scripts/check_director_card.py projects/<name>/DIRECTOR.md
"""
import re, sys

FIELDS = {
    "IDEA": (8, "One sentence: what the film is about."),
    "FEELING": (3, "What the viewer must feel at the end (1-3 words)."),
    "IMAGE": (8, "The one image the viewer remembers."),
    "SOUND": (5, "The sound idea at the key moment."),
    "ARC": (8, "How the feeling changes over time, with seconds."),
    "MOOD": (3, "Mood words for the key shots."),
    "NEVER": (2, "What the user does not want ('none' only if the user said so)."),
    "APPROVED_BY_USER": (4, "The user's own words of approval, with the date."),
}
PLACEHOLDER = re.compile(r"^(tbd|todo|tba|\?+|\.\.\.|xxx|n/?a|-+|<.*>|placeholder|later)$", re.I)


def main(path):
    try:
        text = open(path).read()
    except FileNotFoundError:
        print(f"FAIL: {path} does not exist. Copy .claude/skills/video-producer/templates/DIRECTOR.md and ask the user.")
        return 1
    text = re.sub(r"<!--.*?-->", "", text, flags=re.S)
    bad = []
    for key, (min_len, why) in FIELDS.items():
        m = re.search(rf"^{key}:[ \t]*(.*)$", text, re.M)  # the value is on the same line
        val = (m.group(1).strip() if m else "")
        if not val or PLACEHOLDER.match(val) or len(val) < min_len:
            bad.append(f"  {key}: {why}")
        elif key == "IDEA" and len(val.split()) < 4:
            bad.append(f"  {key}: too short. {why}")
        elif key == "ARC" and not re.search(r"\d", val):
            bad.append(f"  ARC: give seconds for each beat. {why}")
        elif key == "APPROVED_BY_USER" and not re.search(r"\d{4}-\d{2}-\d{2}", val):
            bad.append(f"  APPROVED_BY_USER: add the date (YYYY-MM-DD) next to the user's words.")
    if bad:
        print(f"FAIL: the Director's card is not complete ({path}). Stop. Ask the user for:")
        print("\n".join(bad))
        return 1
    print(f"PASS: Director's card complete and approved ({path}).")
    return 0


if __name__ == "__main__":
    if len(sys.argv) != 2:
        print(__doc__); sys.exit(2)
    sys.exit(main(sys.argv[1]))
