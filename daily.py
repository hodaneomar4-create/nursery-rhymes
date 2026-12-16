"""Make today's video and upload it. Run once a day (see .github/workflows/daily.yml).

Rotates through every rhyme in rhymes.py; each time round, the theme, key,
tempo and instrument change. Set DRY_RUN=1 to render without uploading.
"""
import datetime, os, subprocess, sys
from rhymes import RHYMES

START = datetime.date(2026, 12, 15)   # day 0
TITLE_STYLES = [
    "{t} | Sing-Along Nursery Rhyme for Kids",
    "{t} | Nursery Rhymes & Kids Songs with Lyrics",
    "{t} | Bouncing Ball Sing-Along for Toddlers",
    "{t} | Classic Nursery Rhyme with Lyrics",
]


def main():
    if os.environ.get("CHECK_ONLY") == "true":
        from upload import access_token
        access_token()
        print("YouTube sign-in works. No video uploaded (check only).")
        return
    day = (datetime.date.today() - START).days
    if len(sys.argv) > 1:
        day = int(sys.argv[1])
    n = len(RHYMES)
    ri, variant = day % n, day // n + day   # variant shifts each lap so combos keep changing
    rhyme = RHYMES[ri]
    out, thumb = "video.mp4", "thumb.png"
    subprocess.run([sys.executable, "make_video.py", str(ri), str(variant), out, thumb], check=True)

    title = TITLE_STYLES[(day // n) % len(TITLE_STYLES)].format(t=rhyme["title"])
    lyrics = "\n".join(
        "".join(s[:-1] if s.endswith("-") else s + " " for s in (tok.rsplit("/", 2)[0] for tok in line.split())).strip()
        for line in rhyme["lines"])
    desc = (f"Sing along to \"{rhyme['title']}\", a classic nursery rhyme! "
            "Follow the bouncing ball and sing every word.\n\n"
            f"Lyrics:\n{lyrics}\n\n"
            "A new sing-along rhyme every day. Subscribe for more!\n\n"
            "#nurseryrhymes #kidssongs #singalong")
    tags = ["nursery rhymes", "kids songs", "sing along", "toddler songs",
            "lyrics", "preschool", rhyme["title"]]
    print(f"Day {day}: {title}")
    if os.environ.get("DRY_RUN"):
        print(desc)
        return
    from upload import upload
    upload(out, title, desc, tags, privacy=os.environ.get("YT_PRIVACY", "public"), thumbnail=thumb)


if __name__ == "__main__":
    main()
