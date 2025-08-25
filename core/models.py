# core/models.py
# 每個模型：固定角色 tone_name + emoji 密度區間 + 尾巴嘴炮句數區間 + 主體片段上限
LANGUAGE_MODELS = {
    # 你要保留 gpt-5，也綁一位角色（可改成你喜歡的）
    "gpt-5": {
        "tone_name": "桐人風",
        "emoji_rate": (0.16, 0.30),
        "reply_tail": (2, 4),
        "body_max_chunks": (7, 11),
        "mix_kaomoji": True, "alternate": False, "every_n": 6,
    },
    # 其它示例：依你前一次需求的角色
    "gpt-4o-mini": {
        "tone_name": "陳平偉風",
        "emoji_rate": (0.10, 0.18),
        "reply_tail": (1, 3),
        "body_max_chunks": (5, 8),
        "mix_kaomoji": True, "alternate": False, "every_n": 7,
    },
    "o3": {
        "tone_name": "李志成風",
        "emoji_rate": (0.06, 0.12),
        "reply_tail": (0, 2),
        "body_max_chunks": (4, 7),
        "mix_kaomoji": False, "alternate": True, "every_n": 6,
    },
    "o1": {
        "tone_name": "國動風",
        "emoji_rate": (0.12, 0.22),
        "reply_tail": (1, 3),
        "body_max_chunks": (5, 8),
        "mix_kaomoji": True, "alternate": True, "every_n": 5,
    },
        "gpt-4o": {
        "tone_name": "統神風",
        "emoji_rate": (0.12, 0.22),
        "reply_tail": (1, 6),
        "body_max_chunks": (5, 10),
        "mix_kaomoji": True, "alternate": True, "every_n": 8,
    },
}
