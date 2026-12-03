import random
import re
import secrets

from twenty.settings import clean_text

MAX_QUESTIONS = 20
HINT_AFTER = 10
MAX_LINE = 200
WIN_POINTS = 100
BONUS_PER_LEFT = 5


SECRETS = [
    {
        "id": "elephant",
        "name": "elephant",
        "aliases": ["elephants"],
        "category": "animal",
        "facts": [
            "It is an animal",
            "It is very big",
            "It has a trunk",
            "It has four legs",
            "It is grey",
            "It lives on land",
            "It eats plants",
            "It lives in Africa or Asia",
            "It has big ears"
        ]
    },
    {
        "id": "penguin",
        "name": "penguin",
        "aliases": ["penguins"],
        "category": "animal",
        "facts": [
            "It is a bird",
            "It cannot fly",
            "It has two wings",
            "It can swim very well",
            "It usually has black and white feathers",
            "It lives in cold regions, mainly in the Southern Hemisphere",
            "It eats fish and other sea animals",
            "It walks with a funny waddle",
            "It lays eggs"
        ]
    },
    {
        "id": "pizza",
        "name": "pizza",
        "aliases": ["pizzas"],
        "category": "food",
        "facts": [
            "It is a popular food",
            "It is usually round",
            "It is often cut into slices",
            "It has a flat bread base",
            "It is usually covered with tomato sauce",
            "It often has melted cheese",
            "It can have toppings like mushrooms and pepperoni",
            "It is usually baked in an oven",
            "It is popular in many countries"
        ]
    },
    {
        "id": "banana",
        "name": "banana",
        "aliases": ["bananas"],
        "category": "food",
        "facts": [
            "It is a fruit",
            "It is usually yellow when ripe",
            "It has a long curved shape",
            "It has a soft and sweet inside",
            "It has a peel",
            "It grows in bunches",
            "It grows on large herbaceous plants",
            "It contains potassium",
            "Monkeys are often associated with eating it"
        ]
    },
    {
        "id": "bicycle",
        "name": "bicycle",
        "aliases": ["bike", "bikes", "bicycles"],
        "category": "object",
        "facts": [
            "It is a means of transport",
            "It usually has two wheels",
            "It has handlebars",
            "It has a seat",
            "It has pedals",
            "It is powered by human effort",
            "It can be used for exercise",
            "It usually has brakes",
            "It does not need fuel to move"
        ]
    },
    {
        "id": "guitar",
        "name": "guitar",
        "aliases": ["guitars"],
        "category": "object",
        "facts": [
            "It is a musical instrument",
            "It has strings",
            "It usually has six strings",
            "It has a body and a neck",
            "It can be played by strumming",
            "It can also be played by plucking",
            "It can produce different musical notes",
            "It is used in many types of music",
            "It can be acoustic or electric"
        ]
    },
    {
        "id": "umbrella",
        "name": "umbrella",
        "aliases": ["umbrellas"],
        "category": "object",
        "facts": [
            "It is used to protect people from rain",
            "It can also provide shade from the sun",
            "It has a handle",
            "It has a canopy",
            "It can be opened and closed",
            "It usually has a metal frame",
            "It is often carried by hand",
            "It comes in many colours",
            "It is useful on rainy days"
        ]
    },
    {
        "id": "pyramid",
        "name": "pyramid",
        "aliases": ["pyramids"],
        "category": "structure",
        "facts": [
            "It is a type of structure",
            "It has a wide base",
            "It has triangular sides",
            "Its sides meet at a point at the top",
            "It is often associated with ancient Egypt",
            "It was used as a tomb for ancient Egyptian rulers",
            "It can be made from large stone blocks",
            "It has a strong geometric shape",
            "The Great Pyramid of Giza is a famous example"
        ]
    },
    {
        "id": "moon",
        "name": "moon",
        "aliases": ["earth's moon", "natural satellite"],
        "category": "space",
        "facts": [
            "It is a natural satellite",
            "It orbits the Earth",
            "It can be seen in the night sky",
            "It does not produce its own light",
            "It reflects light from the Sun",
            "It has craters on its surface",
            "It has a rocky surface",
            "It affects the tides on Earth",
            "It has different phases"
        ]
    },
    {
        "id": "telescope",
        "name": "telescope",
        "aliases": ["telescopes"],
        "category": "object",
        "facts": [
            "It is an optical instrument",
            "It helps people see distant objects",
            "It is often used to observe space",
            "It can help people see stars and planets",
            "It can have lenses or mirrors",
            "It makes distant objects appear closer",
            "Astronomers often use it",
            "It can be placed on a tripod",
            "Some powerful versions are used in space"
        ]
    }
]

BY_ID = {item["id"]: item for item in SECRETS}

SMALL = {
    "is", "it", "a", "an", "the", "does", "do", "have", "has", "can", "are", "was", "of", "to", "in",
    "on", "and", "or", "you", "with", "this", "that", "its", "be", "for", "any", "very", "there",
}


class BadMove(Exception):
    def __init__(self, message: str, code: str = "BAD_MOVE"):
        super().__init__(message)
        self.code = code


def pick_secret():
    return secrets.choice(SECRETS)["id"]


def clean_line(text: str):
    text = clean_text(text)
    if not 2 <= len(text) <= MAX_LINE:
        raise BadMove(f"Type between 2 and {MAX_LINE} characters.", "BAD_INPUT")
    return text


def normal(text: str):
    text = " ".join(re.findall(r"[a-z]+", text.lower()))
    return re.sub(r"^(a|an|the) ", "", text)


def is_correct(secret_id: str, guess: str):
    secret = BY_ID[secret_id]
    return normal(guess) in {normal(name) for name in [secret["name"], *secret["aliases"]]}


def mentions_secret(secret_id: str, text: str):
    secret = BY_ID[secret_id]
    lowered = text.lower()
    return any(
        re.search(rf"\b{re.escape(name.lower())}\b", lowered)
        for name in [secret["name"], *secret["aliases"]]
    )


def fallback_hint(secret_id: str):
    facts = BY_ID[secret_id]["facts"][1:]
    safe = [fact for fact in facts if not mentions_secret(secret_id, fact)]
    return random.choice(safe) + "."


def words(text: str):
    return {w for w in re.findall(r"[a-z]+", text.lower()) if len(w) > 2 and w not in SMALL}


def practice_answer(secret_id: str, question: str):
    known = set()
    for fact in BY_ID[secret_id]["facts"]:
        known |= words(fact)
    return "yes" if words(question) & known else "no"


def score(status: str, used: int):
    if status != "won":
        return 0
    return WIN_POINTS + BONUS_PER_LEFT * (MAX_QUESTIONS - used)
