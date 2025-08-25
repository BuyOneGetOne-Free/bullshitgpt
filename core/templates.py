# -*- coding: utf-8 -*-
"""
Minimal templates for the chat app.

只保留「角色口吻」(TONES)。
如果你的其他舊程式仍 import THEMES / DEFAULT_HASHTAGS，
本檔也提供空殼，避免 ImportError。
"""

from typing import Dict, List

# ===== 角色口吻（可自由增刪改）=====
TONES: Dict[str, Dict[str, List[str]]] = {
    "平鋪直敘": {
        "prefix": "",
        "suffix": "",
        "tics": ["嗯", "好", "所以"]
    },
    "社畜微抱怨": {
        "prefix": "各位同仁注意——",
        "suffix": "（加班到天亮的那種）",
        "tics": ["老實講", "笑不出來", "先喝口咖啡"]
    },
    "中二王者": {
        "prefix": "聽我號令，",
        "suffix": "——此乃宿命！",
        "tics": ["命運在呼喚", "我的力量覺醒了", "世界為之顫抖"]
    },
    "佛系清心": {
        "prefix": "慢慢來，",
        "suffix": "。一切隨緣。",
        "tics": ["無常啊", "善哉", "不強求"]
    },
    "健身魔人": {
        "prefix": "先記錄一下，",
        "suffix": "（蛋白質補起來）",
        "tics": ["紀律", "復利", "今天要 PR 嗎"]
    },

    # —— 角色映射給模型使用 —— #
    "桐人風": {
        "prefix": "",
        "suffix": "",
        "tics": ["星爆!", "耶誕快樂，桐人", "starbust stream", "快，還要更快", "switch!"]
    },
    "陳平偉風": {
        "prefix": "",
        "suffix": "",
        "tics": ["你在大聲甚麼啦!", "哩喜勒大聲蝦啦!", "普利豬", "公道價八萬一", "八萬一", "拆坐墊", "公道價"]
    },
    "李志成風": {
        "prefix": "",
        "suffix": "",
        "tics": ["法院見!", "去問助教!", "$#$%#*(@^&)@%%%$%!@!^&())*&%", "水某水噹噹", "來班代點名"]
    },
    "國動風": {
        "prefix": "",
        "suffix": "",
        "tics": ["我眉頭在", "幹他媽再band我牙宿阿肏", "一定打你","一定把你鼻樑打歪","瘋狂送頭","乞丐大劍","墮胎叔叔","瑞斯一打五","巨!槌!瑞!斯!",
                 "還趕下來阿冰鳥","這什麼到底甚麼閃現吼喔喔喔喔吼歐齁"]
    },
    "統神風":{
        "prefix":"",
        "suffix":"",
        "tics":["好的今天風光明媚","早餐吃到飽","7414","好了啦特哥椅子哥","潛水艇的英文是甚麼","你從桃園新竹","欸他打我我都沒有退欸","好啦50萬會給你啦乞丐!",
                "哭他媽的一個小時","不要笑!不要笑!","倒讚幫全面突擊全面進攻!"]
    },
}

def register_tone(
    name: str,
    *,
    prefix: str = "",
    suffix: str = "",
    tics: List[str] | None = None,
) -> None:
    """動態新增一個角色口吻。"""
    TONES[name] = {"prefix": prefix, "suffix": suffix, "tics": tics or []}

# ===== 相容性空殼（可刪除）=====
THEMES: Dict[str, List[str]] = {}
DEFAULT_HASHTAGS: List[str] = []

__all__ = ["TONES", "register_tone", "THEMES", "DEFAULT_HASHTAGS"]
