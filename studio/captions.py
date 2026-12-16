"""Captions: bold white with a black outline, one to three words, about 70% down the frame."""

from PIL import ImageFont

from studio.config import HEIGHT, REPO_ROOT, WIDTH

FONT_FILE = REPO_ROOT / "assets" / "fonts" / "Poppins-ExtraBold.ttf"
FONT_NAME = "Poppins ExtraBold"
FONT_SIZE = 112
OUTLINE = 9
CENTRE_Y = 0.70
BAND = (CENTRE_Y - 0.04, CENTRE_Y + 0.04)  # the share of the frame height the text covers
MAX_WORDS = 2
# On-screen text a Shot asks for: {"text": {"lines": [...], "from": seconds, "to": seconds}}, times in the Short.
TITLE_SIZE = 230  # the ASS size, which is the height of one line of text
TITLE_SIZE_MIN = 180  # a title too wide at TITLE_SIZE is set smaller, to keep the margins, down to this
TITLE_OUTLINE = 12
TITLE_TOP = 80  # pixels from the frame's top to the first line's box
TITLE_MARGIN = 120  # pixels kept clear at each side
FIT = 0.96  # the widest a caption may be, as a share of the frame width
KEYWORDS = {
    "gas", "deadly", "safety", "hood", "morgan", "hesitate", "disguise", "smoke",
    "twenty", "minutes", "explosion", "spark", "trapping", "killing", "rescuers",
    "four", "low", "survivor", "breathe", "cleaner", "air", "sponge", "trapped",
    "valve", "venting", "stale", "fresh", "rescue", "saved", "lives",
}


def fits(text: str) -> bool:
    """Whether the text, with its outline, stays inside the frame at the caption size."""
    font = ImageFont.truetype(str(FONT_FILE), FONT_SIZE)
    return font.getlength(text) * 1.12 + 2 * OUTLINE <= WIDTH * FIT


def group(words: list) -> list:
    """Split timed words into captions, breaking at punctuation, at the end of each line and at the frame's width."""
    captions = []
    for word in words:
        current = captions[-1] if captions else None
        if (current and len(current) < MAX_WORDS and current[-1]["line"] == word["line"]
                and current[-1]["word"].rstrip("\"'\u201d\u2019)")[-1:] not in tuple(".,!?;:\u2026\u2014")
                and fits(" ".join(w["word"] for w in current + [word]))):
            current.append(word)
        else:
            captions.append([word])
    return captions


def timed(words: list) -> list:
    """(start, end, text) for each caption. A caption stays up until the next one unless there is a pause."""
    groups = group(words)
    result = []
    for number, caption in enumerate(groups):
        end = caption[-1]["end"]
        if number + 1 < len(groups):
            following = groups[number + 1][0]["start"]
            end = following if following - end < 0.4 else end + 0.15
        else:
            end += 0.15
        result.append((caption[0]["start"], end, " ".join(w["word"] for w in caption)))
    return result


def too_wide(captions: list) -> list:
    """Captions whose text would be cut off by the frame."""
    return [text for _, _, text in captions if not fits(text)]


def titles(shots: list) -> list:
    """(start, end, lines) for each Shot that has on-screen text."""
    return [(text["from"], text["to"], text["lines"]) for text in (shot.get("text") for shot in shots) if text]


def _half_width(lines: list, size: int) -> float:
    font = ImageFont.truetype(str(FONT_FILE), size)
    # An ASS size is the font's line height, not its em, so the text is narrower than PIL draws it at that size.
    return max(font.getlength(line) for line in lines) / 2 * size / sum(font.getmetrics()) + TITLE_OUTLINE


def title_size(lines: list) -> int:
    """TITLE_SIZE, or the largest size below it at which the lines keep the side margins."""
    size = TITLE_SIZE
    while size > TITLE_SIZE_MIN and WIDTH / 2 - _half_width(lines, size) < TITLE_MARGIN:
        size -= 2
    return size


def title_box(lines: list) -> tuple:
    """(left, top, right, bottom) a title covers at most, as shares of the frame."""
    size = title_size(lines)
    half = _half_width(lines, size)
    return ((WIDTH / 2 - half) / WIDTH, (TITLE_TOP - TITLE_OUTLINE) / HEIGHT,
            (WIDTH / 2 + half) / WIDTH, (TITLE_TOP + size * len(lines) + TITLE_OUTLINE) / HEIGHT)


def title_fits(lines: list) -> bool:
    return title_box(lines)[0] * WIDTH >= TITLE_MARGIN


def _stamp(seconds: float) -> str:
    centiseconds = round(seconds * 100)
    minutes, centiseconds = divmod(centiseconds, 6000)
    return f"0:{minutes:02d}:{centiseconds / 100:05.2f}"


def _style_word(word: str) -> str:
    safe = word.replace("{", "(").replace("}", ")")
    bare = safe.strip(".,!?;:\"'()[]-—–…“”‘’").lower()
    if bare in KEYWORDS:
        return f"{{\\c&H0048DEFF&\\fscx112\\fscy112}}{safe}{{\\c&H00FFFFFF&\\fscx100\\fscy100}}"
    return safe


def ass(captions: list, on_screen: list = ()) -> str:
    """The captions, and the Shots' on-screen text, as an ASS subtitle file."""
    position = f"{{\\pos({WIDTH // 2},{round(HEIGHT * CENTRE_Y)})}}"
    events = "".join(
        f"Dialogue: 0,{_stamp(start)},{_stamp(end)},Caption,,0,0,0,,"
        f"{position}{' '.join(_style_word(w) for w in text.split())}\n"
        for start, end, text in captions)
    style = ""
    if on_screen:
        style = (f"\nStyle: Title,{FONT_NAME},{TITLE_SIZE},&H00FFFFFF,&H00FFFFFF,&H00000000,&H00000000,0,0,0,0,100,100,0,0,1,"
                 f"{TITLE_OUTLINE},0,8,0,0,0,1")
        events += "".join(f"Dialogue: 0,{_stamp(start)},{_stamp(end)},Title,,0,0,0,,{{\\pos({WIDTH // 2},{TITLE_TOP})}}"
                          + (f"{{\\fs{title_size(lines)}}}" if title_size(lines) != TITLE_SIZE else "")
                          + "\\N".join(lines) + "\n" for start, end, lines in on_screen)
    return f"""[Script Info]
ScriptType: v4.00+
PlayResX: {WIDTH}
PlayResY: {HEIGHT}
WrapStyle: 2

[V4+ Styles]
Format: Name, Fontname, Fontsize, PrimaryColour, SecondaryColour, OutlineColour, BackColour, Bold, Italic, Underline, StrikeOut, ScaleX, ScaleY, Spacing, Angle, BorderStyle, Outline, Shadow, Alignment, MarginL, MarginR, MarginV, Encoding
Style: Caption,{FONT_NAME},{FONT_SIZE},&H00FFFFFF,&H00FFFFFF,&H00000000,&H00000000,0,0,0,0,100,100,0,0,1,{OUTLINE},0,5,0,0,0,1{style}

[Events]
Format: Layer, Start, End, Style, Name, MarginL, MarginR, MarginV, Effect, Text
{events}"""
