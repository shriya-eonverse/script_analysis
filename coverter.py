import json

MOVIE_YEARS = {
    "Pokiri": 2006,
    "Temper": 2015,
    "Businessman": 2012,
    "Nuvvu Naaku Nachchaav": 2001,
    "Athadu": 2005,
    "Baahubali: The Beginning": 2015,
    "Magadheera": 2009,
    "Ala Vaikunthapurramuloo": 2020,
    "Srimanthudu": 2015,
    "Dookudu": 2011,
    "Gabbar Singh": 2012,
    "Race Gurram": 2014,
    "Janatha Garage": 2016,
    "Pushpa: The Rise": 2021,
    "Pushpa 2: The Rule": 2024,
    "Waltair Veerayya": 2023,
    "Sarileru Neekevvaru": 2020,
    "Simhadri": 2003,
    "Tagore": 2003,
    "Desamuduru": 2007,
    "Kondaveeti Donga": 1990,
    "Gharana Mogudu": 1992,
    "Stalin": 2006,
    "Indra": 2002,
    "Bobbili Raja": 1990,
    "Narasimha Naidu": 2001,
    "Samarasimha Reddy": 1999,
    "Vikramarkudu": 2006,
    "Pelli Choopulu": 2016,
    "Fidaa": 2017,
    "Geetha Govindam": 2018,
    "Nuvvostanante Nenoddantana": 2005,
    "Arya": 2004,
    "Republic": 2021,
    "Bharat Ane Nenu": 2018,
    "Leader": 2010,
    "Hello Brother": 1994,
    "Adhurs": 2010,
    "Rayalaseema Ramanna Chowdary": 2000,
    "Jayam Manadera": 2000,
    "Chennakesava Reddy": 2002,
    "Attarintiki Daredi": 2013,
    "Bommarillu": 2006,
    "Murari": 2001,
    "Okkadu": 2003,
    "Aadi": 2002,
    "Chatrapathi": 2005,
    "Legend": 2014
}


def interval_pattern(text):
    t = text.lower()

    if any(x in t for x in ["reveal", "identity", "actually", "twin", "heir"]):
        return "identity_reveal"

    if any(x in t for x in ["confess", "sacrifice", "leaves", "realizes", "accept"]):
        return "emotional_turn"

    return "danger_escalation"   # default allowed fallback


def climax_type(climax, payoff):
    t = (climax + " " + payoff).lower()

    if any(x in t for x in ["kills", "shoots", "eliminates", "defeats"]):
        return "revenge_finish"

    if any(x in t for x in ["society", "people", "system", "corruption"]):
        return "social_resolution"

    return "family_resolution"  # safe fallback


def motivation(flashback, conflict):
    t = (flashback + " " + conflict).lower()

    if any(x in t for x in ["father", "mother", "brother", "family", "legacy"]):
        return "family"

    if any(x in t for x in ["love", "marry", "relationship"]):
        return "love"

    return "justice"  # default allowed fallback


def convert_movies(data):
    output = []

    for m in data:
        movie = {
            "title": m["film"],
            "year": MOVIE_YEARS.get(m["film"], None),

            "interval_pattern": interval_pattern(m["interval_bang"]),
            "climax_type": climax_type(m["climax"], m["payoff"]),
            "hero_motivation": motivation(m["flashback"], m["first_conflict"]),

            # BOOLEAN FIELDS (IMPORTANT)
            "flashback": bool(m.get("flashback")),
            "lowest_point": bool(m.get("lowest_point"))
        }

        output.append(movie)

    return output


# load raw
with open("data/tfi/commercial_films.json", "r", encoding="utf-8") as f:
    data = json.load(f)

converted = convert_movies(data)

with open("data/tfi/structured_movies.json", "w", encoding="utf-8") as f:
    json.dump(converted, f, indent=2, ensure_ascii=False)

print("✅ Now validator should pass")
