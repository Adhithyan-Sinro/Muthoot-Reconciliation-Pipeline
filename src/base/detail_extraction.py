import pandas as pd
import json
import re
from src.config.legal_map import LEGAL_MAP

def load_names(path):
    with open(path, "r", encoding="utf-8") as f:
        name = [n.upper().strip() for n in json.load(f)]
        return name
    
def normalize(text):
    if not text:
        return ""
    text = text.upper()
    text = re.sub(r'[,:;/]', ' ', text)
    text = re.sub(r'[^A-Z0-9 ]', ' ', text)
    text = re.sub(r'\s+', ' ', text)
    return text.strip()


def normalize_entity_name(text):
    if not text:
        return ""

    text = normalize(text)   
    tokens = []

    for t in text.split():
        tokens.append(LEGAL_MAP.get(t, t))

    return " ".join(tokens)



def extract_anchor_window(text, anchors, window=10):
    words = text.split()
    anchors = set(anchors)

    for i, w in enumerate(words):
        if w in anchors:
            start = i + 1
            end = min(len(words), start + window)
            return " ".join(words[start:end])

    return "".join(words[-window:])



def similarity(a, b):
    a_set = set(a.split())
    b_set = set(b.split())
    if not a_set or not b_set:
        return 0.0
    # return len(a_set & b_set) / max(len(a_set), len(b_set))
    
    return len(a_set & b_set) / len(b_set)


def match_name(text_window, name_list, threshold):
    if not text_window:
        return None, 0.0

    best_match, best_score = None, 0.0

    name_list = [normalize_entity_name(n) for n in name_list]

    for name in name_list:
        if text_window == name:
            return name, 1.0

        score = similarity(text_window, name)
        if score > best_score:
            best_match, best_score = name, score

    if best_score >= threshold:
        return best_match, round(best_score, 2)

    return None, 0.0





def process_row(raw_text, cfg, name_list):
    text = normalize(raw_text)

    # Name extraction
    name_window = extract_anchor_window(
        text, cfg["anchors"]["name"]
    )
    name_window = normalize_entity_name(name_window)
    name, name_conf = match_name(
        name_window, name_list, cfg["thresholds"]["name_similarity"]
    )

    # Cheque extraction
    # cheque, cheque_conf = extract_cheque(
    #     text, cfg["anchors"]["cheque"]
    # )

    reason = None

    if not name:
        status = "REVIEW"
        reason = "NAME_NOT_FOUND"

    elif name_conf < cfg["thresholds"]["min_confidence"]:
        status = "REVIEW"
        reason = "LOW_CONFIDENCE"

    else:
        status = "OK"

    return {
        "cust_name": name,
        "name_confidence": name_conf,
        # "cheque_no": cheque,
        # "cheque_confidence": cheque_conf,
        "row_status": status,
        "review_reason": reason
    }


def run_pipeline(df, text_col, cfg, name_list):
    results = df[text_col].apply(
        lambda x: process_row(x, cfg, name_list)
    )

    return pd.concat(
        [df, results.apply(pd.Series)],
        axis=1
    )
