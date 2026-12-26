"""Original built-in content and strict, private custom-pack validation.

Pack payloads are room-private. The public catalog and summary expose metadata
only; game state projects the current question or current artist word separately.
Standard-library only, also works in the browser-hosted Python engine.
"""
import json
import unicodedata
from copy import deepcopy

PACK_IDS=("general","tech","desi","anime","custom")
MODE_IDS=("trivia","relay","draw","mystery")
PACK_LABELS={"general":"General","tech":"Tech","desi":"Desi / Hinglish","anime":"Anime-inspired","custom":"Custom JSON"}
MAX_BYTES=65536

# Original general pack, shared by the original draw and rotating relay.
GENERAL_QUESTIONS=[('Which planet is largest?',
  ['Earth', 'Neptune', 'Jupiter', 'Mars'],
  2,
  'Jupiter is the largest planet in our solar system.'),
 ('How many sides does a hexagon have?', ['5', '6', '7', '8'], 1, 'A hexagon has six sides.'),
 ('Which animal is a mammal?',
  ['Shark', 'Octopus', 'Dolphin', 'Salmon'],
  2,
  'Dolphins breathe air and nurse their young.'),
 ('What is the largest ocean?',
  ['Atlantic', 'Indian', 'Arctic', 'Pacific'],
  3,
  'The Pacific is larger than any other ocean.'),
 ('What colour do blue and yellow paint usually make?',
  ['Green', 'Purple', 'Orange', 'Red'],
  0,
  'Blue and yellow pigments commonly mix to make green.'),
 ('Which is a prime number?', ['9', '15', '21', '17'], 3, '17 is divisible only by itself and 1.'),
 ('Which instrument has black and white keys?',
  ['Violin', 'Piano', 'Trumpet', 'Flute'],
  1,
  'A piano keyboard contains white and black keys.'),
 ('How many minutes are in two and a half hours?', ['120', '135', '150', '180'], 2, '150 = 2 × 60 + 30.'),
 ('Which fruit traditionally grows on a vine?',
  ['Grape', 'Apple', 'Peach', 'Pear'],
  0,
  'Grapes grow on climbing vines.'),
 ('What is H₂O commonly called?',
  ['Salt', 'Water', 'Sugar', 'Oxygen'],
  1,
  'Two hydrogen atoms and one oxygen atom make water.'),
 ('Which continent is the Sahara mostly on?',
  ['Asia', 'Europe', 'Africa', 'Australia'],
  2,
  'The Sahara spans northern Africa.'),
 ('Which shape has no corners?',
  ['Triangle', 'Rectangle', 'Pentagon', 'Circle'],
  3,
  'A circle has a smooth, continuous edge.'),
 ('Which season follows spring?',
  ['Summer', 'Winter', 'Autumn', 'Spring'],
  0,
  'In the temperate seasonal cycle, summer follows spring.'),
 ('How many bits make a byte?', ['4', '16', '8', '32'], 2, 'A standard byte contains eight bits.'),
 ('How many players on the court per basketball team?',
  ['4', '5', '6', '7'],
  1,
  'Standard basketball has five players per team on court.'),
 ('Which gas do plants take in during photosynthesis?',
  ['Carbon dioxide', 'Helium', 'Hydrogen', 'Neon'],
  0,
  'Photosynthesis uses carbon dioxide and water.'),
 ('What is 12 × 9?', ['98', '108', '118', '128'], 1, '12 × 9 = 108.'),
 ('Which city is the capital of Japan?', ['Osaka', 'Kyoto', 'Tokyo', 'Nagoya'], 2, 'Tokyo is Japan’s capital.'),
 ('What does CPU stand for?',
  ['Central Processing Unit', 'Core Power Utility', 'Computer Pixel Unit', 'Central Print Utility'],
  0,
  'The CPU executes computer instructions.'),
 ('Which animal has eight legs?', ['Ant', 'Crab', 'Butterfly', 'Spider'], 3, 'Spiders have eight legs.'),
 ('How many strings are on a standard violin?', ['3', '4', '5', '6'], 1, 'A violin normally has four strings.'),
 ('Which planet is closest to the Sun?',
  ['Venus', 'Earth', 'Mercury', 'Mars'],
  2,
  'Mercury orbits closest to the Sun.'),
 ('What is the square root of 81?', ['7', '8', '9', '10'], 2, '9 × 9 = 81.'),
 ('Which food is usually made by fermenting milk?',
  ['Yogurt', 'Pasta', 'Jam', 'Popcorn'],
  0,
  'Yogurt cultures ferment milk.'),
 ('Which of these is not a planet?',
  ['Saturn', 'Uranus', 'Neptune', 'Moon'],
  3,
  'The Moon is Earth’s natural satellite.'),
 ('Which unit measures electrical resistance?',
  ['Watt', 'Ohm', 'Litre', 'Pascal'],
  1,
  'Electrical resistance is measured in ohms.')]
GENERAL_WORDS=['rainbow',
 'sandcastle',
 'penguin',
 'rocket',
 'bicycle',
 'telescope',
 'ice cream',
 'umbrella',
 'kangaroo',
 'lighthouse',
 'guitar',
 'cactus',
 'backpack',
 'popcorn',
 'snowman',
 'pancakes',
 'hot air balloon',
 'firefly',
 'jellyfish',
 'wheelbarrow',
 'sailboat',
 'skateboard',
 'cupcake',
 'octopus',
 'waterfall',
 'butterfly',
 'mountain',
 'treasure chest',
 'drum',
 'submarine',
 'kite',
 'tractor',
 'trophy',
 'mushroom',
 'robot',
 'sunglasses',
 'pizza',
 'tent',
 'palm tree',
 'teapot']

TECH_QUESTIONS = [
 ("What does RAM mainly store?", ["Permanent backups","Temporary working data","Screen colours","Network cable signals"], 1, "RAM stores data and instructions currently being used."),
 ("Which Python structure uses key-value pairs?", ["Dictionary","String","Tuple","Integer"], 0, "A dictionary maps keys to values."),
 ("Which language defines the structure of a web page?", ["SQL","HTML","CSS","Python only"], 1, "HTML describes the structure of a web page."),
 ("Which language is commonly used to query relational databases?", ["CSS","SVG","SQL","PNG"], 2, "SQL stands for Structured Query Language."),
 ("What is the binary representation of decimal 5?", ["100","110","101","111"], 2, "Binary 101 represents 4 + 1 = 5."),
 ("Which component executes most general-purpose computer instructions?", ["CPU","Keyboard","Router","Monitor"], 0, "The central processing unit executes machine instructions."),
 ("Which file extension normally stores comma-separated tabular data?", [".jpg",".csv",".wav",".zip"], 1, "CSV means comma-separated values."),
 ("Which is a lossless image format?", ["MP3","JPEG","AAC","PNG"], 3, "PNG preserves all image data when compressed."),
 ("What is a loop used for in programming?", ["Repeat instructions","Change monitor size","Disconnect Wi-Fi","Turn sound into text"], 0, "Loops repeat a block of instructions."),
 ("What does an operating system do?", ["Only edits photos","Manufactures a processor","Manages hardware and software resources","Only stores spreadsheets"], 2, "The OS manages resources and provides services to applications."),
 ("Which data structure follows last-in, first-out?", ["Queue","Stack","Set","Graph"], 1, "A stack removes the newest item first."),
 ("What is a primary key in a relational database?", ["A row identifier","A file extension","A network address","A keyboard shortcut"], 0, "A primary key uniquely identifies each row."),
 ("What is the median of 2, 3, 9, 10, 50?", ["3","9","10","50"], 1, "The middle value in sorted order is 9."),
 ("Which command is commonly used to copy selected text in Windows?", ["Ctrl + Z","Ctrl + V","Ctrl + C","Ctrl + X"], 2, "Ctrl + C copies the selection to the clipboard."),
 ("What does HTTPS add to HTTP communication?", ["A larger font","Encryption in transit","A faster monitor","Extra pixels"], 1, "HTTPS uses TLS to protect data in transit."),
 ("Which of these is a programming Boolean value?", ["True","3.14","Hello","Laptop"], 0, "True and False are Boolean values."),
 ("What is a function usually used for?", ["Group reusable instructions","Charge a battery","Draw a physical cable","Increase storage capacity"], 0, "Functions group reusable blocks of code."),
 ("What is a version-control commit?", ["A saved change in project history","A laptop reboot","A random screenshot","A Wi-Fi password"], 0, "A commit records a change in a repository."),
 ("Which device usually connects devices within a home network?", ["Projector","Router","Headset","Printer cartridge"], 1, "A router connects devices and routes network traffic."),
 ("What does a pixel represent?", ["One picture element","A sound sample","One database table","A keyboard key"], 0, "A pixel is an individual element of a digital image."),
]
TECH_WORDS = ["keyboard","laptop","computer mouse","monitor","robot","hard drive","USB cable","camera","router","smartwatch","printer","joystick","headphones","calculator","charging cable","barcode","microchip","server rack","game controller","battery","webcam","tablet","satellite dish","VR headset","touchscreen","file folder","magnifying glass","power bank","pixel art","data chart","cloud storage","smart speaker","light bulb","robot arm","computer fan","wireless mouse","flash drive","alarm clock"]

DESI_QUESTIONS = [
 ("Taj Mahal kis shehar mein hai?", ["Jaipur","Agra","Lucknow","Mumbai"], 1, "Taj Mahal Agra mein hai."),
 ("Bharat ka rashtriya pakshi kaun hai?", ["Kabootar","Tota","Mor","Kauwa"], 2, "Mor, ya Indian peafowl, Bharat ka national bird hai."),
 ("Diwali ke time chhote mitti ke lamps ko kya kehte hain?", ["Diya","Matka","Lota","Jhoola"], 0, "Diya ek chhota paramparik lamp hai."),
 ("Delhi ka famous Red Fort Hindi mein kya kehlata hai?", ["Purana Qila","Lal Qila","Hawa Mahal","Jantar Mantar"], 1, "Lal Qila ka naam uske red sandstone se juda hai."),
 ("Gilli-danda mein danda ka main kaam kya hota hai?", ["Paani bharna","Gilli ko uchhalna","Score likhna","Ball pakadna"], 1, "Danda se gilli ko uchhala aur maara jata hai."),
 ("Chai mein aam taur par kaunsa masala dala jata hai?", ["Elaichi","Cocoa powder","Vinegar","Vanilla ice cream"], 0, "Elaichi masala chai mein ek common flavour hai."),
 ("'Savera' ka matlab kya hota hai?", ["Raat","Subah","Dopahar","Shaam"], 1, "Savera ka matlab subah hota hai."),
 ("Hawa Mahal kis city mein hai?", ["Delhi","Agra","Jaipur","Pune"], 2, "Hawa Mahal Jaipur ka ek famous landmark hai."),
 ("Cricket mein boundary par ball seedha bahar jaaye to kitne runs?", ["2","3","4","6"], 3, "Bina bounce ke boundary cross kare to six milta hai."),
 ("'Jugaad' ka aam matlab kya hai?", ["Creative workaround","School uniform","Raat ka khana","Basant ka mausam"], 0, "Jugaad se aksar ek creative practical solution samjha jata hai."),
 ("Aam panna kis fruit se banta hai?", ["Apple","Mango","Banana","Orange"], 1, "Aam panna aam, khaaskar kachche aam, se banta hai."),
 ("Khatta-meetha pani puri ka outer shell kaisa hota hai?", ["Soft bread","Crispy puri","Flat roti","Rice bowl"], 1, "Pani puri mein crispy hollow puri hoti hai."),
 ("Kahani mein 'dost' ka English meaning kya hai?", ["Neighbourhood","Friend","Teacher","Village"], 1, "Dost ka English meaning friend hai."),
 ("Tabla kya hai?", ["String instrument","Percussion instrument","A drawing tool","A type of fruit"], 1, "Tabla ek percussion instrument hai."),
 ("Samosa ka aam shape kaisa hota hai?", ["Circular","Star","Triangular","Square only"], 2, "Samosa aam taur par triangular hota hai."),
 ("Bharat ki rajdhani kya hai?", ["New Delhi","Chennai","Kolkata","Hyderabad"], 0, "New Delhi Bharat ki capital hai."),
 ("Ghar mein kapde sukhane ke liye aksar kya use hota hai?", ["Patang","Chulha","Clothesline","Pressure cooker"], 2, "Clothesline par kapde latkaye jate hain."),
 ("Lassi kis dairy ingredient se banti hai?", ["Cheese slices","Butter only","Ice only","Yogurt / dahi"], 3, "Lassi dahi se banne wala drink hai."),
 ("Rangoli ka design aksar kahan banaya jata hai?", ["Ceiling par","Floor par","Car tyre ke andar","Laptop screen par only"], 1, "Rangoli floor par banne wala decorative pattern hai."),
 ("'Kitab' ka English meaning kya hai?", ["Chair","Pen","Book","Table"], 2, "Kitab ka matlab book hota hai."),
]
DESI_WORDS = ["chai cup","samosa","golgappa","jalebi","ladoo","diya","rangoli","patang","rickshaw","metro train","cricket bat","tabla","dhol","pressure cooker","kulfi","lassi","paratha","chappal","school bag","tiffin box","matka","charpai","bicycle","chhatri","monsoon cloud","mango","coconut","lotus","peacock","tuk tuk","bindi","jhumka","mehndi pattern","paper boat","kite spool","lunch thali","temple bell","mela stall"]

ANIME_QUESTIONS = [
 ("What is manga commonly associated with?", ["Japanese comics","Type of computer memory","A tennis rule","A camera setting"], 0, "Manga refers to Japanese comics or graphic storytelling."),
 ("What is a storyboard used for?", ["Store soundtrack files","Plan shots and scenes","Choose computer RAM","Print a finished poster"], 1, "Storyboards plan visual sequences before production."),
 ("What makes animation look like movement?", ["A single unmoving image","Only background colour","A sequence of changing images","A louder speaker"], 2, "Rapidly displayed successive images create apparent motion."),
 ("What is a character arc?", ["A circular camera lens","A drawing app","A file format","How a character changes over a story"], 3, "A character arc describes development or change over a story."),
 ("What is a protagonist?", ["A central character","A type of pencil","A video export setting","A music beat"], 0, "A protagonist is usually the central character of a story."),
 ("Which scene most directly introduces the setting?", ["Closing credits","Establishing shot","A blank frame","A title only"], 1, "An establishing shot shows the audience where a scene takes place."),
 ("What is voice acting?", ["Drawing frames","Editing subtitles","Performing character dialogue","Operating a projector"], 2, "Voice actors perform spoken lines for characters."),
 ("What does a reaction shot show?", ["The credits","A background map","A file name","A character's response"], 3, "A reaction shot emphasizes how someone responds to an event."),
 ("Which visual detail can help show surprise?", ["Wide eyes and raised brows","A tiny export file","A blank background","A loading icon"], 0, "Body language and facial expressions help communicate emotion."),
 ("What is a montage?", ["A single pencil stroke","A sequence of short shots","A memory card","A script font"], 1, "A montage uses shots in sequence to condense time or ideas."),
 ("What does a silhouette show?", ["Full facial detail","A written script","An outline or shape","A microphone setting"], 2, "A silhouette outlines a subject against a contrasting background."),
 ("What does a cliffhanger usually do?", ["Changes every character's name","Ends a story arc completely","Displays a colour chart","Ends on an unresolved moment"], 3, "Cliffhangers leave a question or situation unresolved."),
 ("What is a frame rate measured in?", ["Frames per second","Metres per minute","Words per page","Pixels per kilogram"], 0, "Frame rate measures images displayed per second."),
 ("What is a background plate?", ["A sound effect","A visual scene behind subjects","A script note","A type of battery"], 1, "A background plate represents the visual setting behind foreground subjects."),
 ("What best describes a fantasy world?", ["A news report only","A hardware manual","An imagined world with fantastical elements","A spreadsheet"], 2, "Fantasy worlds feature imagined settings, unusual rules, or fantastical elements."),
 ("In a comic panel, what does a speech bubble usually show?", ["Weather data","A frame rate","Background texture","Dialogue"], 3, "Speech bubbles show what a character says."),
 ("What is a keyframe in animation?", ["An important pose or state","A final invoice","A keyboard shortcut only","An unused sound file"], 0, "Keyframes define important states in an animation."),
 ("What helps a creator design a consistent character?", ["A random filename","A model sheet","Only a music playlist","A blank timeline"], 1, "Model sheets show a character's consistent appearance and poses."),
 ("What is a close-up shot especially good at showing?", ["An entire city map","Every background detail","Facial expression","The closing credits"], 2, "Close-ups emphasize details such as expressions."),
 ("What does pacing describe in a story?", ["The size of a font","The number of speakers","A colour format","The speed at which events unfold"], 3, "Pacing concerns how quickly or slowly story events progress."),
]
ANIME_WORDS = ["floating lantern","magic crystal","moonlit bridge","star portal","sky island","cloud ship","school backpack","robot companion","friendly dragon","enchanted book","glowing flower","paper fan","hidden garden","rainy window","mecha helmet","magic hat","festival lantern","peaceful forest","dream castle","animated cloud","comic panel","speech bubble","storybook","camera reel","sakura branch","shooting star","tiny spirit","astronaut","training bell","fantasy map","winged cat","space station","tea ceremony","mountain village","steam train","mushroom house","wandering musician","clock tower"]

MYSTERY_FLAVOURS = {
 "general":{"title":"Mystery Manor","brief":"A group of guests searches the manor for strange missing objects. Follow the evidence and identify the secret saboteur.","clues":["old key","blue ribbon","guest ledger","garden note","dusty postcard","lost glove","silver button","cracked teacup","library stamp","torn map","clock token","portrait sketch"]},
 "tech":{"title":"Mystery Lab","brief":"A creative tech lab has misplaced its exhibition files. Search the workstations, compare harmless clues, and identify the saboteur in the game.","clues":["keyboard sticker","USB label","debug note","monitor sketch","cable tag","robot badge","design draft","lab notebook","circuit doodle","archive stamp","pixel card","project folder"]},
 "desi":{"title":"Mystery Haveli","brief":"Haveli ki gathering mein ek display item gayab hai. clues ikattha karo aur game ke secret saboteur ko pehchano.","clues":["chai token","rangoli card","patang reel","old postcard","mela ticket","diya label","guest register","dhol sticker","thali sketch","flower ribbon","courtyard map","mithai box"]},
 "anime":{"title":"Mystery Sky Academy","brief":"In an original fantasy academy, a festival emblem has vanished. Search the imagined campus for clues and vote for the secret saboteur.","clues":["lantern ribbon","paper charm","festival badge","sky map","crystal token","training notebook","cloud card","tea ticket","garden sketch","star bookmark","library seal","clock note"]},
}
_QUESTIONS={"general":GENERAL_QUESTIONS,"tech":TECH_QUESTIONS,"desi":DESI_QUESTIONS,"anime":ANIME_QUESTIONS}
_WORDS={"general":GENERAL_WORDS,"tech":TECH_WORDS,"desi":DESI_WORDS,"anime":ANIME_WORDS}


def normalize_word(value):
    """Case-insensitive, punctuation/spacing-insensitive Unicode word key."""
    value=unicodedata.normalize("NFKC",value).casefold()
    return "".join(ch for ch in value if unicodedata.category(ch)[0] in "LMN")


def _text(value, label, maximum):
    if not isinstance(value,str):raise ValueError(label+" must be text")
    if any(unicodedata.category(ch) in ("Cc","Cf","Cs") for ch in value):
        raise ValueError(label+" contains a control character")
    value=" ".join(value.strip().split())
    if not value or len(value)>maximum:raise ValueError(f"{label} must contain 1–{maximum} characters")
    if "<" in value or ">" in value:raise ValueError(label+" must be plain text, not HTML")
    return value


def _load(raw):
    if isinstance(raw,(str,bytes,bytearray)):
        length=len(raw.encode("utf-8") if isinstance(raw,str) else raw)
        if length>MAX_BYTES:raise ValueError("Custom pack is larger than 64 KiB")
        try:raw=json.loads(raw)
        except (ValueError,TypeError,UnicodeError,RecursionError) as e:raise ValueError("Custom pack is not valid JSON") from e
    if not isinstance(raw,dict):raise ValueError("Custom pack must be a JSON object")
    try:
        if len(json.dumps(raw,ensure_ascii=False).encode("utf-8"))>MAX_BYTES:
            raise ValueError("Custom pack is larger than 64 KiB")
    except (TypeError,UnicodeError,RecursionError) as e:raise ValueError("Custom pack must be JSON-compatible text") from e
    return raw


def _unique_text(items,label,minimum,maximum,characters):
    if not isinstance(items,list) or not minimum<=len(items)<=maximum:raise ValueError(f"{label} must have {minimum}–{maximum} entries")
    out=[_text(v,f"{label} entry {i+1}",characters) for i,v in enumerate(items)]
    keys=[normalize_word(v) for v in out]
    if any(not k for k in keys):raise ValueError(label+" entries must contain letters or numbers")
    if len(set(keys))!=len(keys):raise ValueError(label+" entries must be distinct")
    return out


def _question(q,index):
    label=f"Question {index+1}"
    if isinstance(q,(list,tuple)) and len(q)==4:q=dict(question=q[0],options=q[1],correct=q[2],explanation=q[3])
    if not isinstance(q,dict):raise ValueError(label+" must be an object")
    text=_text(q.get("question",q.get("prompt")),label,140)
    options=_unique_text(q.get("options"),label+" options",4,4,64)
    correct=q.get("correct",q.get("answer"))
    if isinstance(correct,str):
        matched=[i for i,v in enumerate(options) if normalize_word(v)==normalize_word(correct)]
        if len(matched)!=1:raise ValueError(label+" correct answer must match one option")
        correct=matched[0]
    if type(correct) is not int or not 0<=correct<4:raise ValueError(label+" correct must be a zero-based index 0–3")
    explanation=q.get("explanation")
    explanation=_text(explanation,label+" explanation",180) if explanation is not None else "Correct answer: "+options[correct]
    return [text,options,correct,explanation]


def validate_custom_pack(mode, raw):
    """Validate and normalize one mode's private custom pack.

    trivia: {name,questions:[{question,options:[4 strings],correct:0..3,
         explanation?:str}, ...]} (8..64 distinct questions)
    relay/draw: {name,words:[8..64 distinct strings]}
    mystery: {name,title,brief,clues:[12..24 distinct labels]}.
    Returns a fresh JSON-safe canonical dict suitable for room-private storage.
    """
    if mode not in MODE_IDS:raise ValueError("Unsupported content-pack game")
    raw=_load(raw)
    name=_text(raw.get("name","Custom Pack"),"Pack name",36)
    out={"id":"custom","name":name,"mode":mode}
    if mode=="trivia":
        questions=raw.get("questions")
        if not isinstance(questions,list) or not 8<=len(questions)<=64:raise ValueError("Trivia pack must have 8–64 questions")
        items=[_question(q,i) for i,q in enumerate(questions)]
        keys=[normalize_word(q[0]) for q in items]
        if any(not k for k in keys) or len(set(keys))!=len(keys):raise ValueError("Questions must be distinct and contain letters or numbers")
        out["questions"]=items
    elif mode in ("relay","draw"):
        out["words"]=_unique_text(raw.get("words"),"Drawing words",8,64,40)
    else:
        payload=raw.get("mystery",raw)
        if not isinstance(payload,dict):raise ValueError("Mystery flavor must be an object")
        out.update(title=_text(payload.get("title",name),"Mystery title",48),brief=_text(payload.get("brief"),"Mystery brief",180),clues=_unique_text(payload.get("clues"),"Mystery clues",12,24,42))
    return out


def _selected(r,mode):
    """Look up one selected, validated pack; fail safely to General."""
    conf=r.get("game_config",{})
    conf=conf.get(mode,{}) if isinstance(conf,dict) else {}
    pack=conf.get("pack","general") if isinstance(conf,dict) else "general"
    # Strict ids for the server and browser engine, with old friendly aliases.
    if isinstance(pack,str):
        pack={"default":"general","hinglish":"desi","desi/hinglish":"desi","anime-inspired":"anime"}.get(pack.strip().lower(),pack.strip().lower())
    if pack not in PACK_IDS:pack="general"
    if pack=="custom":
        customs=r.get("content_packs",{})
        raw=customs.get(mode) if isinstance(customs,dict) else None
        if raw is not None:
            try:return validate_custom_pack(mode,raw)
            except ValueError:pass
        pack="general"
    d={"id":pack,"name":PACK_LABELS[pack],"mode":mode}
    if mode=="trivia":d["questions"]=_QUESTIONS[pack]
    elif mode in ("relay","draw"):d["words"]=_WORDS[pack]
    elif mode=="mystery":d.update(MYSTERY_FLAVOURS[pack])
    return d


def pack_summary(r,mode):
    """Public metadata only, no question/answer or word lists."""
    if mode not in MODE_IDS:raise ValueError("Unsupported content-pack game")
    selected=r.get("game_config",{}).get(mode,{}).get("pack","general")
    if selected=="custom":
        d=r.get("content_packs",{}).get(mode)
        if isinstance(d,dict) and d.get("id")=="custom" and isinstance(d.get("name"),str):
            values=d.get("questions",d.get("words",d.get("clues",[])))
            if isinstance(values,list):return {"id":"custom","name":d["name"],"count":len(values)}
    d=_selected(r,mode)
    return {"id":d["id"],"name":d["name"],"count":len(d.get("questions",d.get("words",d.get("clues",[]))))}


def pack_catalog():
    """Public mode -> list of pack choices. No playable secret values."""
    return {mode:[{"id":id,"name":PACK_LABELS[id],"count":0 if id=="custom" else pack_summary({"game_config":{mode:{"pack":id}}},mode)["count"]} for id in PACK_IDS] for mode in MODE_IDS}


def get_questions(r):
    return deepcopy(_selected(r,"trivia")["questions"])


def get_words(r,mode="relay"):
    if mode not in ("relay","draw"):raise ValueError("Unsupported drawing game")
    return list(_selected(r,mode)["words"])


def mystery_pack(r):
    """Public scenario label/brief and clue labels, not secret player roles."""
    d=_selected(r,"mystery")
    return {"id":d["id"],"name":d["name"],"title":d["title"],"brief":d["brief"],"clues":list(d["clues"])}
