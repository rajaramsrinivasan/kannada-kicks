#!/usr/bin/env python3
"""Builds tools/image_list.json: one picture prompt per word, lesson, hero and the Coach.
Input: tools/app_data.json (exported from the app). Same prompt = same picture, so shared words are drawn once."""
import json, os, hashlib

ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
D = json.load(open(os.path.join(ROOT, "tools", "app_data.json"), encoding="utf-8"))

STYLE = ("Bright, friendly children's picture-book illustration in a clean flat cartoon style with bold outlines and soft shading, "
         "cheerful colours, simple plain pale background, one clear subject in the centre, suitable for a 10-year-old in India. "
         "Absolutely no text, letters, numbers, words, captions or logos anywhere in the image.")

NUM = {"One": 1, "Two": 2, "Three": 3, "Four": 4, "Five": 5, "Six": 6, "Seven": 7, "Eight": 8, "Nine": 9, "Ten": 10}
SKIP_CATS = {"days"}  # days of the week can't be drawn without text

# everyday words that need a clearer picture
WORD_FIX = {
 "Hero": "a cheerful Indian kid football superhero in a cape standing proudly",
 "Power": "a kid football superhero glowing with energy, lifting a football high",
 "Courage": "a brave child standing tall in front of a big wave, smiling bravely",
 "Fly": "a kid superhero flying through the sky with arms forward",
 "Protect": "a kid superhero holding a shield to protect a small puppy",
 "Lightning": "a bright lightning bolt in a stormy sky",
 "Fire": "a campfire with orange flames",
 "Friend": "two Indian children with arms around each other's shoulders, smiling",
 "Lesson": "a teacher explaining at a blackboard to happy children (blackboard has only simple shapes)",
 "Hair": "a child's head with neatly combed black hair",
 "Leg": "a child's leg kicking a football",
 "Hand": "an open child's hand waving",
 "Water": "a glass of clear water with a splash",
 "Ball": "a football", "Game": "Indian children playing a football game", "Ground": "an empty green football ground with goalposts",
 "Run": "a boy running fast", "Kick": "a boy kicking a football", "Victory": "a happy kid football team celebrating victory with a trophy",
 "Team": "a kid football team posing together", "Player": "a kid football player in kit holding a ball", "Goal": "a football flying into the net of a goal",
 "Head": "a smiling child's head and face", "Eye": "a big friendly cartoon eye", "Ear": "a child's ear", "Nose": "a child's face pointing at the nose",
 "Mouth": "a smiling child's mouth", "Tooth": "a happy cartoon white tooth",
 "Mother": "a smiling Indian mother", "Father": "a smiling Indian father", "Elder brother": "a smiling Indian teenage boy, the elder brother",
 "Elder sister": "a smiling Indian teenage girl, the elder sister", "Younger brother": "a small Indian boy, the little brother",
 "Younger sister": "a small Indian girl, the little sister", "Grandfather": "a smiling Indian grandfather with glasses", "Grandmother": "a smiling Indian grandmother",
 "Swim": "a child swimming in a pool", "Salt": "a small bowl of white salt", "Rain": "rain falling from a grey cloud", "Sky": "a blue sky with white clouds",
 "Grapes": "a bunch of green grapes", "Chilli": "a green chilli", "Brinjal": "a purple brinjal (eggplant)", "Table": "a wooden school table",
 "Teacher": "a kind Indian teacher", "School": "a colourful Indian school building", "Bag": "a school bag",
}
LETTER_FIX = {
 "Sage": "an old Indian rishi (sage) with a white beard meditating under a tree",
 "Sadness": "a sad little boy sitting with his chin on his hands, a small tear",
 "Race": "children running a race on a school field",
 "Meal": "a South Indian meal served on a banana leaf",
 "Year": "the four seasons shown together in one round picture: spring flowers, summer sun, rain, winter",
 "Police station": "a small friendly Indian police station building with a police jeep",
 "Stream": "a small stream flowing through green hills",
 "Earth": "the planet Earth seen from space",
 "Machine": "a big friendly machine with gears and buttons",
 "Medicine": "a medicine bottle and some tablets",
 "Shop": "a small colourful Indian corner shop",
 "Vegetables": "a basket full of fresh Indian vegetables",
 "Chariot": "an old decorated wooden temple chariot",
 "Fruit": "a basket of mixed fruits",
}
# textbook words: a scene that shows the meaning
BOOK_FIX = {
 "protection": "a mother bird spreading her wings to protect her chicks", "soldier": "an Indian army soldier saluting",
 "worthwhile, meaningful": "a child happily planting a tree that has grown tall", "variety": "many different colourful flowers together",
 "equality": "children of different backgrounds standing equally in a line holding hands", "love, affection": "a mother hugging her child",
 "let's sow (seeds)": "a child sowing seeds in a field", "give up, leave": "a child dropping a bag of anger stones and walking away happily",
 "strong": "a strong child lifting a big log", "interest": "a curious child looking closely at a butterfly",
 "liking, taste": "a child happily painting, their favourite hobby", "happiness": "a child jumping with joy",
 "every day": "a sun rising over a village every morning", "careful": "a child carefully crossing a road at a zebra crossing",
 "panic, fear": "a frightened child jumping back from a snake", "hurry": "a child running in a hurry with a school bag",
 "bush": "a thick green bush", "poison": "a skull warning sign on a dark bottle", "shout at": "an angry grandfather shouting with hands raised",
 "scold": "a mother scolding a child with a raised finger", "right": "a snake peacefully going back to the forest, everyone respecting its right to live",
 "awareness, understanding": "a child with a light bulb glowing above their head", "hug": "two friends hugging",
 "medical treatment": "a doctor treating a grandmother in a hospital bed", "life, breath": "a little sprout of life growing from the soil",
 "close to, touching": "two houses standing close together, touching", "throw away": "a child throwing a crumpled paper into a dustbin",
 "too much": "an overflowing glass of water", "snatch": "one boy snatching a mango from another boy's hand",
 "quarrel, fight": "two boys arguing over a mango", "roll around": "a child rolling around on green grass",
 "get squashed": "a squashed mango on the ground", "row of houses": "a row of small Indian houses in a lane",
 "backyard": "the backyard of an Indian house with a mango tree", "doctor": "a friendly Indian doctor with a stethoscope",
 "small, tiny": "a tiny ant next to a big leaf", "snack, food": "a plate of Indian snacks", "tooth decay": "a sad cartoon tooth with a dark cavity",
 "roasted gram": "a bowl of roasted chickpeas", "peanut": "a pile of peanuts in shells", "check-up": "a dentist checking a child's teeth at school",
 "pocket": "a shirt pocket stuffed with chocolates", "fair-time sweets": "colourful sweets at a village fair stall",
 "gums": "a cartoon smile showing healthy pink gums and white teeth", "fumble, search": "a man searching for something under a table",
 "calm, peace of mind": "a calm child meditating peacefully", "royal court": "a Mughal emperor's royal court with ministers",
 "doubt": "a child scratching their head, puzzled", "feel dizzy, confused": "a cartoon man with swirling dizzy eyes",
 "generosity": "a kind king giving gifts to people", "exact": "a dart hitting the exact centre of a target", "noise, commotion": "a noisy crowd in a market",
 "another place": "a traveller with a bag walking to a faraway town", "relatives": "a big Indian family gathered together",
 "respect": "a child touching an elder's feet respectfully", "emperor, king": "a Mughal emperor on a throne", "counting": "a man counting crows on a rooftop",
 "gift": "a wrapped gift box with a ribbon", "well done!": "a king clapping and smiling at a clever minister",
 "baby, child": "a cute baby smiling", "love, cuteness": "a mother kissing her baby's cheek", "gold": "shiny gold jewellery",
 "lotus": "a pink lotus flower in a pond", "parrot": "a green parrot", "group, relatives": "a group of people standing together happily",
 "walk": "a toddler taking first steps", "grandmother": "a smiling Indian grandmother", "baby's anklet bells": "a baby's foot with silver anklet bells",
 "cradle": "a wooden baby cradle", "to the baby": "a mother singing to a baby", "sight, evil eye": "a mother putting a small black dot on a baby's cheek",
 "to the boy": "a mother giving a sweet to a little boy", "feather": "a colourful peacock feather",
 "rich person": "a rich man in fine clothes in a big house", "good quality": "a child helping an old man cross the road",
 "honest": "a child returning a lost wallet to its owner", "clean, neat": "a clean neat tidy room", "suddenly, by accident": "a flower vase falling off a table by accident",
 "care": "a child carefully carrying a glass vase with both hands", "attention": "a child paying close attention in class",
 "big mistake": "a broken flower vase on the floor and a worried servant", "forgiveness": "a kind lady forgiving a sorry servant",
 "patience": "a patient fisherman waiting by a river", "world": "the world with children of many countries around it", "mind": "a cartoon brain thinking happily",
 "bow, greet": "a banana bunch bending down as if bowing", "piece": "a slice cut from a watermelon", "wedding pipe music": "a musician playing the nadaswaram pipe",
 "angry face": "a cartoon face red with anger", "sacred fire ritual": "a small sacred fire at a wedding ceremony", "joy": "children celebrating with confetti",
 "bend, sway": "a coconut tree swaying in the wind", "betel leaf and nut": "betel leaves and areca nuts on a plate", "wedding hall": "a decorated Indian wedding hall",
 "class": "an Indian classroom with children at desks", "enter": "a teacher entering a classroom door", "present": "a child raising a hand to say present",
 "team": "two teams of school children", "divide": "a class divided into two groups", "discussion": "children discussing in a circle",
 "repetition": "a child practising the same football kick again and again", "winner": "a child holding a trophy", "chit-chat": "two friends chatting and laughing",
 "cancel": "a red cross over a picture of a football match in the rain", "pick out": "a child picking a red apple from a basket", "make, create": "a child building a model house",
 "curiosity": "a curious boy looking at a bird through binoculars", "bird expert": "an old bird scientist with binoculars watching birds",
 "decide": "a child choosing between two paths", "famous": "a person on a stage with a cheering crowd", "earning a living": "a farmer working in his field",
 "lose courage": "a sad child sitting down after falling", "type, species": "many different kinds of birds on a branch", "award": "a shining medal and trophy",
 "duty": "a child watering plants as their daily duty", "get stuck": "a kite stuck in a tree", "dull, sad-faced": "a sad boy holding a broken kite string",
 "melt, soften": "an ice cream melting in the sun", "pride, showing off": "a boy proudly showing off his kite with his nose in the air",
 "sky": "a blue sky with white clouds and colourful kites", "letter": "a hand-written letter in an envelope", "method, way": "steps of a staircase",
 "relative": "an uncle visiting with gifts", "over time": "a small plant growing into a big tree", "computer": "a desktop computer",
 "mobile phone": "a mobile phone", "full of machines": "a factory full of machines", "absence": "an empty school desk",
 "sign, quality": "a footprint in the sand", "suitable, right": "a key fitting perfectly in a lock", "signature": "a pen signing a paper with a squiggle",
 "respect, grant": "a teacher kindly nodding yes", "request": "a child politely asking a teacher with folded hands", "sample, model": "a model of a house",
 "pair": "a pair of shoes", "is it there?": "a child peeking behind a tree looking for something", "deer": "a spotted deer", "sweet ball (laddu)": "yellow laddus on a plate",
 "every direction": "arrows pointing in every direction from a centre point", "place": "a beautiful place with a temple by a river",
 "dense": "a dense green forest", "thick, crowded": "a crowded street fair", "2nd day after new moon": "a very thin crescent moon in the night sky",
 "4th day after new moon": "a slightly bigger crescent moon in the night sky", "8th day after new moon": "a half moon in the night sky",
 "full moon day": "a big round full moon in the night sky", "notice": "a child noticing a butterfly", "main gate": "the huge main gate of an old fort",
 "protect": "a fort wall protecting a town", "safe": "a family safe inside a house during rain", "collect": "a child collecting shells in a basket",
 "management, upkeep": "a gardener looking after a palace garden", "baby": "a happy baby", "writing": "a child writing in a notebook",
 "rainbow": "a bright rainbow over green hills", "library": "a school library with shelves of books", "print, mould": "a rubber stamp and an ink pad",
 "joining, arranging": "a child joining jigsaw puzzle pieces", "teacher": "a kind Indian teacher", "bag": "a school bag",
 "garden, park": "a beautiful garden park with trees and flowers", "attraction": "a magnet pulling metal pins", "swell with pride": "a puffed-up proud rooster",
 "dry coconut": "dried coconut halves", "pride": "a proud peacock showing its feathers", "branches": "a tree with many branches",
 "produce": "a mango tree full of fruits", "boast": "a mango tree and a jackfruit tree boasting to each other in a garden",
 "best, great": "a shining gold star", "ability": "a strong ant carrying a big leaf", "use": "a coconut tree whose fruit, leaves and trunk are all used",
 "agreement": "two hands shaking", "grateful": "a child saying thank you to a tree", "wax, gum": "sticky sap on tree bark",
 "wish-giving tree (coconut tree)": "a tall coconut tree full of coconuts",
}
COVERS = {
 1: "a grand ancient Indian temple hall with a thousand carved stone pillars, children standing proudly like pillars",
 2: "two Indian boy friends watching a harmless snake slide back into the bushes, a grandmother nearby",
 3: "two Indian boys sharing a mango in a backyard under a mango tree, an elder smiling",
 4: "a friendly dentist checking school children's teeth, pockets full of sweets",
 5: "a clever minister in Mughal clothes pointing at many crows on rooftops while an emperor watches",
 6: "an Indian village mother rocking a baby in a wooden cradle, a parrot nearby",
 7: "a kind lady forgiving a sorry servant beside a broken flower vase",
 8: "a funny wedding between a cartoon bitter gourd and a cartoon mango, with vegetable guests and a banana bunch bowing",
 9: "an Indian classroom split into two cheerful teams playing a word game with a teacher",
 10: "an Indian bird scientist with binoculars watching colourful birds in a forest",
 11: "a boy's colourful kite stuck in a tree, friends helping to free it",
 12: "a schoolgirl writing a letter at a desk",
 13: "a thin crescent moon rising over a quiet Indian village at dusk",
 14: "an old stone fort and temple by a river in Srirangapatna, children on a school trip",
 15: "happy children in a sunny Indian school with a rainbow and a library",
 16: "a garden where a mango tree, jackfruit tree, coconut tree, banyan tree, banana plant and red hibiscus are talking together",
}
HEROES = {
 "Lightning Striker": "a fast kid football striker superhero with a yellow lightning-bolt kit and cape, kicking a ball",
 "Shield Keeper": "a kid goalkeeper superhero in a blue kit with a glowing shield-shaped glove, diving to save",
 "Rocket Winger": "a kid football winger superhero zooming with rocket boots and a red kit",
 "Comet Captain": "a kid football captain superhero with a captain's armband and a starry purple cape",
 "Storm Defender": "a kid football defender superhero in a grey-and-teal kit with swirling wind around him",
 "Blaze Midfielder": "a kid football midfielder superhero in an orange kit with fiery boots",
}
COACH = "a friendly Indian football coach mascot with a whistle, cap and clipboard, smiling and giving a thumbs up"

items = []
def thing(en):
    if en in WORD_FIX: return WORD_FIX[en]
    w = en.lower()
    return ("an " if w[0] in "aeiou" else "a ") + w
def add(i, subject):
    prompt = f"{subject}. {STYLE}"
    items.append({"id": i, "prompt": prompt, "file": hashlib.sha1(prompt.encode()).hexdigest()[:14] + ".webp"})

for i, kn, en, lesson in D["book"]:
    add(i, BOOK_FIX.get(en, en))
for i, cat, en, kn in D["words"]:
    if cat in SKIP_CATS: continue
    if cat == "numbers": add(i, f"exactly {NUM[en]} footballs neatly arranged in a row")
    elif cat == "colours": add(i, f"a big splash of {en.lower()} paint with a {en.lower()} football")
    else: add(i, thing(en))
for i, w, en in D["letters"]:
    if not w: continue
    if en == "Five": add(i, "exactly 5 footballs neatly arranged in a row")
    else: add(i, LETTER_FIX.get(en) or thing(en))
for n, s in COVERS.items(): add(f"C:{n}", s)
for k, (em, name) in enumerate(D["av"]): add(f"A:{k}", HEROES[name])
add("M:coach", COACH)

json.dump(items, open(os.path.join(ROOT, "tools", "image_list.json"), "w", encoding="utf-8"), ensure_ascii=False, indent=0)
print(len(items), "items,", len({x["file"] for x in items}), "unique pictures")
