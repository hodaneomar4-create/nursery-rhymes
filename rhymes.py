"""Traditional (public-domain) nursery rhymes with their melodies.

Each line is a string of tokens "syllable/NOTE/beats".
A syllable ending in "-" joins the next one with no space (Twin- kle).
Notes use scientific pitch (C4 = middle C). Add rhymes freely: the daily
job rotates through every entry in RHYMES.
"""

RHYMES = [
    {
        "title": "Twinkle Twinkle Little Star",
        "bpm": 100,
        "lines": [
            "Twin-/C4/1 kle/C4/1 twin-/G4/1 kle/G4/1 lit-/A4/1 tle/A4/1 star/G4/2",
            "How/F4/1 I/F4/1 won-/E4/1 der/E4/1 what/D4/1 you/D4/1 are/C4/2",
            "Up/G4/1 a-/G4/1 bove/F4/1 the/F4/1 world/E4/1 so/E4/1 high/D4/2",
            "Like/G4/1 a/G4/1 dia-/F4/1 mond/F4/1 in/E4/1 the/E4/1 sky/D4/2",
            "Twin-/C4/1 kle/C4/1 twin-/G4/1 kle/G4/1 lit-/A4/1 tle/A4/1 star/G4/2",
            "How/F4/1 I/F4/1 won-/E4/1 der/E4/1 what/D4/1 you/D4/1 are/C4/2",
        ],
    },
    {
        "title": "Mary Had a Little Lamb",
        "bpm": 112,
        "lines": [
            "Ma-/E4/1 ry/D4/1 had/C4/1 a/D4/1 lit-/E4/1 tle/E4/1 lamb/E4/2",
            "lit-/D4/1 tle/D4/1 lamb/D4/2",
            "lit-/E4/1 tle/G4/1 lamb/G4/2",
            "Ma-/E4/1 ry/D4/1 had/C4/1 a/D4/1 lit-/E4/1 tle/E4/1 lamb,/E4/1 its/E4/1",
            "fleece/D4/1 was/D4/1 white/E4/1 as/D4/1 snow/C4/4",
        ],
    },
    {
        "title": "Row Row Row Your Boat",
        "bpm": 96,
        "lines": [
            "Row,/C4/1.5 row,/C4/1.5 row/C4/1 your/D4/0.5 boat/E4/1.5",
            "Gent-/E4/1 ly/D4/0.5 down/E4/1 the/F4/0.5 stream/G4/3",
            "Mer-/C5/0.5 ri-/C5/0.5 ly/C5/0.5 mer-/G4/0.5 ri-/G4/0.5 ly/G4/0.5 "
            "mer-/E4/0.5 ri-/E4/0.5 ly/E4/0.5 mer-/C4/0.5 ri-/C4/0.5 ly/C4/0.5",
            "Life/G4/1 is/F4/0.5 but/E4/1 a/D4/0.5 dream/C4/3",
        ],
    },
    {
        "title": "London Bridge Is Falling Down",
        "bpm": 108,
        "lines": [
            "Lon-/G4/1.5 don/A4/0.5 Bridge/G4/1 is/F4/1 fall-/E4/1 ing/F4/1 down/G4/2",
            "fall-/D4/1 ing/E4/1 down/F4/2",
            "fall-/E4/1 ing/F4/1 down/G4/2",
            "Lon-/G4/1.5 don/A4/0.5 Bridge/G4/1 is/F4/1 fall-/E4/1 ing/F4/1 down/G4/2",
            "My/D4/2 fair/G4/2 la-/E4/1 dy/C4/3",
        ],
    },
    {
        "title": "Old MacDonald Had a Farm",
        "bpm": 116,
        "lines": [
            "Old/G4/1 Mac-/G4/1 Don-/G4/1 ald/D4/1 had/E4/1 a/E4/1 farm/D4/2",
            "E-/B4/1 I-/B4/1 E-/A4/1 I-/A4/1 O/G4/3",
            "And/D4/1 on/G4/1 that/G4/1 farm/G4/1 he/D4/1 had/E4/1 a/E4/1 cow/D4/2",
            "E-/B4/1 I-/B4/1 E-/A4/1 I-/A4/1 O/G4/3",
        ],
    },
    {
        "title": "Are You Sleeping, Brother John?",
        "bpm": 104,
        "lines": [
            "Are/C4/1 you/D4/1 sleep-/E4/1 ing,/C4/1 are/C4/1 you/D4/1 sleep-/E4/1 ing,/C4/1",
            "Bro-/E4/1 ther/F4/1 John,/G4/2 Bro-/E4/1 ther/F4/1 John?/G4/2",
            "Morn-/G4/0.5 ing/A4/0.5 bells/G4/0.5 are/F4/0.5 ring-/E4/1 ing,/C4/1 "
            "morn-/G4/0.5 ing/A4/0.5 bells/G4/0.5 are/F4/0.5 ring-/E4/1 ing,/C4/1",
            "Ding,/C4/1 dang,/G3/1 dong!/C4/2 Ding,/C4/1 dang,/G3/1 dong!/C4/2",
        ],
    },
    {
        "title": "Hot Cross Buns",
        "bpm": 100,
        "lines": [
            "Hot/E4/1 cross/D4/1 buns!/C4/2",
            "Hot/E4/1 cross/D4/1 buns!/C4/2",
            "One/C4/0.5 a/C4/0.5 pen-/C4/0.5 ny,/C4/0.5 two/D4/0.5 a/D4/0.5 pen-/D4/0.5 ny,/D4/0.5",
            "Hot/E4/1 cross/D4/1 buns!/C4/2",
        ],
    },
    {
        "title": "Rain Rain Go Away",
        "bpm": 100,
        "lines": [
            "Rain,/G4/2 rain,/E4/2 go/G4/1 a-/G4/1 way/E4/2",
            "Come/G4/1 a-/G4/1 gain/E4/1 an-/E4/1 oth-/G4/1 er/G4/1 day/E4/2",
            "Lit-/G4/1 tle/G4/1 Jen-/E4/1 ny/E4/1 wants/G4/1 to/G4/1 play/E4/2",
            "Rain,/G4/2 rain,/E4/2 go/G4/1 a-/G4/1 way/E4/2",
        ],
    },
]


def parse_line(line):
    out = []
    for tok in line.split():
        syl, note, beats = tok.rsplit("/", 2)
        out.append((syl, note, float(beats)))
    return out
