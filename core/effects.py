# core/effects.py
import random
import re
from typing import List
from core.utils import EMOJIS, KAOMOJI

# 可在 UI 直接用這個清單做多選
EFFECT_NAMES = ["Zalgo", "aLtErNaTiNg", "拖長音", "全形", "語助詞", "交錯Emoji"]

# ---------- 基礎特效 ----------

def fx_zalgo(s: str, intensity: int = 1) -> str:
    """在部分字後面加上 unicode 組合符號，做出「故障字」感。"""
    ups = "̍̎̄̅̿̑͒͗͐͆͊̉ͣͫ̚"
    out = []
    for ch in s:
        out.append(ch)
        if ch.strip() and random.random() < 0.15 * max(1, intensity):
            out.append(random.choice(ups))
    return "".join(out)

def fx_altcase(s: str) -> str:
    """aLtErNaTiNg 大小寫。"""
    res, upper = [], True
    for ch in s:
        res.append(ch.upper() if upper else ch.lower())
        if ch.isalpha():
            upper = not upper
    return "".join(res)

def fx_stretch(s: str, ratio: float = 0.33) -> str:
    """在隨機字元後面加上拖音符號（～）。"""
    return re.sub(r"([ㄅ-ㄩ一-龥A-Za-z0-9])",
                  lambda m: m.group(1) + ("～" if random.random() < ratio else ""),
                  s)

def fx_fullwidth(s: str) -> str:
    """將 ASCII 轉為全形字元（視覺更浮誇）。"""
    def fw(c: str) -> str:
        o = ord(c)
        if 33 <= o <= 126:
            return chr(o - 33 + 65281)
        return c
    return "".join(fw(c) for c in s)

def fx_particles(s: str) -> str:
    """在句讀符後插入語助詞，口語感更強。"""
    parts = ["啦", "欸", "齁", "啦啦", "喔", "嘛"]
    return re.sub(r"([，。！？…])", lambda m: random.choice(parts) + m.group(1), s)

# ---------- 交錯 Emoji 特效 ----------

_TOKEN_PATTERN = r"[\u4e00-\u9fff]|[A-Za-z0-9]+|[^\s]"

def _tokenize_for_emojis(s: str) -> List[str]:
    """
    盡量保留語感的 token 切法：
    - 單一 CJK 字
    - 英文/數字連續字串
    - 其餘任一非空白字元（含標點）
    """
    return re.findall(_TOKEN_PATTERN, s)

def fx_interleave_emojis(
    s: str,
    *,
    density: float = 0.18,     # 機率型：每個 token 後約有 density 機率插入
    alternate: bool = False,   # True = 規律交錯；False = 機率灑落
    every_n: int = 6,          # 規律交錯：每 N 個 token 插入 1 個
    mix_kaomoji: bool = True   # 偶爾把顏文字也當 emoji 混入
) -> str:
    if (density <= 0 and not alternate) or not s:
        return s

    toks = _tokenize_for_emojis(s)
    if not toks:
        return s

    out = []
    step = 0
    for i, tk in enumerate(toks):
        out.append(tk)

        # 避免緊貼換行
        if tk in ["\n", "\r"]:
            step = 0
            continue

        insert = False
        if alternate:
            step += 1
            if step >= max(1, every_n):
                insert = True
                step = 0
        else:
            # 標點後稍微提高機率，讓節奏自然
            base_p = density
            if re.match(r"[，。！？、…,.!?:;）)]", tk):
                base_p = min(1.0, density + 0.12)
            if random.random() < base_p:
                insert = True

        if insert:
            pool = EMOJIS[:]
            if mix_kaomoji and random.random() < 0.25:
                pool += KAOMOJI
            # 避免與下一個 token（若本身是 emoji/顏文字）黏在一起
            nxt = toks[i + 1] if i + 1 < len(toks) else ""
            if nxt in EMOJIS or nxt in KAOMOJI:
                continue
            out.append(random.choice(pool))

    return "".join(out)

# ---------- 特效應用總入口 ----------

def apply_effects(text: str, effects: list) -> str:
    """
    依照 effects 清單依序套用特效。
    若你想自訂交錯 Emoji 參數，可自行改下面的預設值。
    """
    for fx in effects:
        if fx == "Zalgo":
            text = fx_zalgo(text, 1)
        elif fx == "aLtErNaTiNg":
            text = fx_altcase(text)
        elif fx == "拖長音":
            text = fx_stretch(text, 0.33)
        elif fx == "全形":
            text = fx_fullwidth(text)
        elif fx == "語助詞":
            text = fx_particles(text)
        elif fx == "交錯Emoji":
            # 預設為機率灑落；想走規律交錯把 alternate=True、調 every_n
            text = fx_interleave_emojis(
                text,
                density=0.18,     # 0~1；越大越密
                alternate=False,  # True = 規律；False = 機率
                every_n=6,        # 規律模式的間隔
                mix_kaomoji=True  # 偶爾摻入顏文字
            )
    return text
