import random
from core.templates import THEMES, TONES
from core.utils import (
    rand_emojis, rand_kaomoji, rand_filler, rand_punct,
    hashtagify, clean_banned
)
from core.effects import apply_effects

def _render_one(must_include, topics, theme_name, tone_name, length_factor, spice, with_hashtag):
    topic = random.choice(topics) if topics else "今天"
    theme_pool = THEMES.get(theme_name, [])
    tpl = random.choice(theme_pool) if theme_pool else "{filler} 關於{topic}，先記一筆{punct}"

    # Tone 設定
    tone = TONES.get(tone_name, {"prefix": "", "suffix": "", "tics": []})
    prefix = tone.get("prefix", "")
    suffix = tone.get("suffix", "")
    tic = (" " + random.choice(tone.get("tics", []))) if tone.get("tics") else ""

    # 基本句
    text = tpl.format(
        topic=topic,
        emoji=rand_emojis(random.randint(1, 2 + spice)),
        kaomoji=rand_kaomoji(random.randint(0, 1 + spice//2)),
        punct=rand_punct(),
        filler=rand_filler(),
        input=must_include if "{input}" in tpl else ""  # 若模板支援就直接放
    )

    # 必含字串保底（若模板未使用 {input}）
    if must_include and (must_include not in text):
        text += f" {rand_punct()} 順帶一提：{must_include}"

    # Tone 混入
    if prefix:
        text = prefix + text
    if suffix:
        text = text + " " + suffix
    if tic:
        text = text + tic

    # 延伸句
    extra_pool = [
        f"{rand_filler()} {random.choice(['總之','反正','結果','重點是'])}{rand_punct()}",
        f"我以為今天會不一樣，{random.choice(['看來想太多','結果還是一樣'])}{rand_punct()}",
        f"如果{topic}有使用說明書，請私訊我{rand_punct()}",
        f"先標個記錄，回來看會不會後悔{rand_punct()}",
    ]
    for _ in range(random.randint(0, length_factor)):
        text += " " + random.choice(extra_pool)

    # Hashtag
    if with_hashtag:
        words = [w for w in topics]
        text += "\n\n" + hashtagify(words, n=min(5, 2 + spice))

    return clean_banned(text).strip()

def generate_batch(
    must_include: str,
    topics: list,
    theme: str,
    tone: str,
    length_factor: int,
    spice: int,
    with_hashtag: bool,
    batch: int,
    effects: list
):
    outputs = []
    for _ in range(batch):
        txt = _render_one(
            must_include=must_include,
            topics=topics,
            theme_name=theme,
            tone_name=tone,
            length_factor=length_factor,
            spice=spice,
            with_hashtag=with_hashtag
        )
        if effects:
            txt = apply_effects(txt, effects)
        outputs.append(txt)
    return outputs
