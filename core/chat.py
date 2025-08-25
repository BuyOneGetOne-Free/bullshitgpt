# core/chat.py — 爆長但不洗版：抑制重複字與表情、避免尾巴重複
import re, random
from typing import List
from collections import Counter
from core.models import LANGUAGE_MODELS
from core.templates import TONES
from core.effects import fx_interleave_emojis
from core.utils import rand_filler, rand_punct, clean_banned

# ==== 斷詞 & 停用詞 ====
_CN_STOPS = set(list(" "))
_EN_STOPS = {
    "a","an","the","and","or","but","so","to","of","in","on","at","for","with",
    "is","am","are","was","were","be","been","it","that","this","those","these",
    "i","you","he","she","we","they","me","him","her","us","them","my","your",
    "his","our","their","as","by","from","about","into","over","under","than","then","there","here"
}
_TOKEN = r"[\u4e00-\u9fff]|[A-Za-z0-9']+|[^\s]"

def _tokenize(s: str) -> List[str]:
    return re.findall(_TOKEN, s or "")

def _is_stop(tok: str) -> bool:
    if re.fullmatch(r"[\u4e00-\u9fff]", tok): return tok in _CN_STOPS
    return tok.lower() in _EN_STOPS

def _strip_stops(tokens: List[str]) -> List[str]:
    return [t for t in tokens if not _is_stop(t)]

def _chunkify(tokens: List[str]) -> List[str]:
    out, i = [], 0
    while i < len(tokens):
        step = random.choice([1,2,2,3,3,4])    # 偏好 2~3，口語片段感
        out.append("".join(tokens[i:i+step]))
        i += step
    return out

# ==== 抑制重複字/片段 ====
def _limit_domination(chunks: List[str], max_ratio: float = 0.25, max_same: int = 3) -> List[str]:
    """
    如果某個片段（特別是單字，如「安」）佔比過高，就把它的總出現次數壓到 max_same。
    """
    if not chunks: return chunks
    total = len(chunks)
    freq = Counter(chunks)
    used = Counter()
    out = []
    for ch in chunks:
        cap = max_same if (freq[ch] / total) > max_ratio else freq[ch]
        if used[ch] < cap:
            out.append(ch); used[ch] += 1
    return out

def _diversity_score(chunks: List[str]) -> float:
    return (len(set(chunks)) / max(1, len(chunks)))

# ==== 多灑口頭禪（tics） ====
_TIC_PER_PARA   = (1, 2)   # 每個段落隨機插入 1~2 個 tics
_TIC_INLINE_RATE = 0.35    # 有 35% 機率插在段內（逗號後/句中），其餘加在段尾

def _sprinkle_tics(text: str, tone_name: str) -> str:
    """把該角色的 tics 多次灑進各段落，並避免連續重複。"""
    tone = TONES.get(tone_name, {})
    tics = tone.get("tics") or []
    if not tics:
        return text

    paras = text.split("\n")
    out, last = [], None
    for p in paras:
        # 空白行直接略過
        if not p.strip():
            out.append(p)
            continue

        times = random.randint(*_TIC_PER_PARA)
        cur = p
        for _ in range(times):
            tic = random.choice(tics)
            # 避免跟上一個一模一樣
            tries = 0
            while tic == last and tries < 3:
                tic = random.choice(tics); tries += 1
            last = tic

            if random.random() < _TIC_INLINE_RATE:
                # 嘗試插在逗號或頓號之後；找不到就放句首
                cut = max(cur.rfind("，"), cur.rfind(","), cur.rfind("、"))
                if cut != -1:
                    cur = cur[:cut+1] + " " + tic + " " + cur[cut+1:]
                else:
                    cur = tic + " " + cur
            else:
                cur = cur + " " + tic
        out.append(cur)

    return "\n".join(out)


# ==== Tone ====
def _apply_tone(text: str, tone_name: str) -> str:
    tone = TONES.get(tone_name, {"prefix": "", "suffix": "", "tics": []})
    if tone.get("prefix"): text = tone["prefix"] + text
    if tone.get("suffix"): text = text + " " + tone["suffix"]
    if tone.get("tics"):   text = text + " " + random.choice(tone["tics"])
    return text

# ==== 爆長參數（較保守，避免洗版）====
_LONG_CYCLES   = 3     # 段落輪數
_MIN_PER_CYCLE = 5     # 每段最少片段
_MIN_CHARS     = 320   # 最少字元
_MAX_CHARS     = 1000  # 最長字元
_EMOJI_CAP     = 0.24  # emoji 密度上限（再高很像洗版）

_RAMBLE_BANK = ["嗯", "好啦", "總之", "然後", "先這樣", "我想想", "說真的", "其實也還好", "怎麼說呢", "不過嘛"]

def _babble_paragraph(chunks: List[str], want: int) -> str:
    """去重後抽片段組一段，穿插 filler/標點。"""
    base = list(dict.fromkeys(chunks))  # 去重，避免同段內重複
    pool = base[:] if base else []
    while len(pool) < want:
        pool += _RAMBLE_BANK
    pick = random.sample(pool, want) if len(pool) >= want else pool[:want]
    random.shuffle(pick)
    sent = " ".join(pick)
    if random.random() < 0.55:
        sent = f"{rand_filler()} {sent}{rand_punct()}"
    return sent

def generate_reply(user_text: str, *, lm_name: str) -> str:
    cfg = LANGUAGE_MODELS.get(lm_name) or list(LANGUAGE_MODELS.values())[0]

    # 1) 素材：切片 → 去停用 → 片段化 → 限制爆量字（如「安」）
    toks   = _strip_stops(_tokenize(user_text))
    chunks = _limit_domination(_chunkify(toks), max_ratio=0.25, max_same=3)

    # 2) 長度估算：以模型 body_max_chunks 為基礎，目標總片段 2~3 倍
    lo, hi = cfg["body_max_chunks"]
    target_total = random.randint(2 * max(6, hi), 3 * max(6, hi))
    per_cycle    = max(_MIN_PER_CYCLE, target_total // _LONG_CYCLES)

    # 3) 多段組文（仍可能補字，直到達到 _MIN_CHARS）
    paragraphs, guard = [], 0
    for _ in range(_LONG_CYCLES):
        paragraphs.append(_babble_paragraph(chunks, want=per_cycle))
        if random.random() < 0.33: paragraphs.append("")
    base = "\n".join(paragraphs).strip()
    while len(base) < _MIN_CHARS and len(base) < _MAX_CHARS and guard < 6:
        extra = _babble_paragraph(chunks, want=per_cycle)
        base = (base + ("\n\n" if random.random() < 0.5 else " ") + extra).strip()
        guard += 1

    # 4) 角色口吻
    text = _apply_tone(base or "就…就這樣啦", cfg["tone_name"])
    text = _sprinkle_tics(text, cfg["tone_name"])

    # 5) 表情插入：依內容多樣性自動降密度（輸入單一時 emoji 更少）
    div = _diversity_score(chunks)  # 0~1
    base_lo, base_hi = cfg["emoji_rate"]
    # 多樣性低 → 係數 0.6；多樣性高 → 係數 1.0
    coef = 0.6 + 0.4 * div
    want_rate = min(_EMOJI_CAP, random.uniform(base_lo, base_hi) * coef)

    text = fx_interleave_emojis(
        text,
        density=want_rate,
        alternate=cfg.get("alternate", False),
        every_n=cfg.get("every_n", 6),
        mix_kaomoji=cfg.get("mix_kaomoji", True),
    )

    # 6) 尾巴嘴炮：避免連續重複同一句
    tails = [
        f"{rand_filler()} {random.choice(['總之','結果','重點是'])}{rand_punct()}",
        f"先這樣{rand_punct()}",
        f"等我喝口水{rand_punct()}",
        f"我再想兩秒{rand_punct()}",
        f"喔是喔{rand_punct()}",
        f"你媽死了{rand_punct()}",
        f"之後再跟你說{rand_punct()}",
        f"行阿{rand_punct()}",
        f"你是同性戀{rand_punct()}",
    ]
    tlo, thi = cfg["reply_tail"]
    tail_len = random.randint(max(3, tlo), max(3, thi + 1))
    last = None
    for _ in range(tail_len):
        cand = random.choice(tails)
        while cand == last:
            cand = random.choice(tails)
        text += " " + cand
        last = cand

    # 7) 末端清理：把連續 3+ 相同字壓到 2 個，避免「安安安安」型態
    text = re.sub(r"([\u4e00-\u9fffA-Za-z])\1{2,}", r"\1\1", text)

    return clean_banned(text).strip()
