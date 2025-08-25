import re
import random
import time
from core.templates import DEFAULT_HASHTAGS

EMOJIS = ["😂","🤣","😮‍💨","😵‍💫","🤡","🥴","😤","😎","🤔","😏","😮","😴","😵","🤯","😭","🙃","😬","😶‍🌫️","👀","✨","🔥","💥","💤","💢","💦","💀","🤙","👌","🙏","🤝","🤷‍♂️","🤷‍♀️","⭐️","🌚","🌝","🌧️","⚡"]
KAOMOJI = ["( ͡° ͜ʖ ͡°)","(´･_･`)","(╯°□°）╯︵ ┻━┻","(☞ﾟ∀ﾟ)☞","(つ﹏⊂)","٩(˃̶͈̀௰˂̶͈́)و","(๑•̀ㅂ•́)و✧","( •_•)>⌐■-■","(ノﾟ∀ﾟ)ノ","(￣▽￣)","(˵•́ •̀˵)","( •̀ ω •́ )✧"]
FILLERS = ["說真的", "老實講", "不是我在說", "欸你們知道嗎", "先別滑", "各位", "笑死", "我宣布", "突然想到", "欸", "先等等", "重點是", "結果是這樣"]
PUNCTS = ["！","！","！","？","！？","⋯","~~~","（認真）","（大概吧）","（誤）"]

BANNED = []  # 需要時可填入敏感詞做遮罩

def now_seed():
    return int(time.time() % 100000)

def rand_emojis(n=2):
    return " ".join(random.choices(EMOJIS, k=max(0, n)))

def rand_kaomoji(n=1):
    return " ".join(random.choices(KAOMOJI, k=max(0, n)))

def rand_filler():
    return random.choice(FILLERS)

def rand_punct():
    return random.choice(PUNCTS)

def hashtagify(words, n=3):
    pool = list(set(DEFAULT_HASHTAGS + words))
    n = min(max(0, n), len(pool)) or 0
    tags = random.sample(pool, k=n) if n else []
    return " ".join(f"#{t}" for t in tags)

def clean_banned(text: str):
    for w in BANNED:
        text = re.sub(re.escape(w), "*" * len(w), text, flags=re.IGNORECASE)
    return text
