# code_quality_tool/duplicate_detector.py

import re
import math
from collections import Counter
from typing import List, Dict


# ==========================================================
# HELPER — Tokenizer
# ==========================================================

def tokenize(code: str) -> List[str]:
    """
    Basit ama etkili bir Python token ayırıcı.
    Hem operatörleri hem kelime tabanlı token’ları çıkarır.
    """
    code = re.sub(r"\".*?\"|'.*?'", "STR", code)  # stringleri normalize et
    tokens = re.findall(r"[A-Za-z_]+|\d+|==|!=|<=|>=|[-+*/%=<>]|[\(\)\[\]\{\},.:]", code)
    return tokens


# ==========================================================
# COSINE SIMILARITY (Token Frequency)
# ==========================================================

def cosine_similarity(tokens1: List[str], tokens2: List[str]) -> float:
    """
    Token frekanslarına göre cosine similarity hesaplar.
    """
    v1 = Counter(tokens1)
    v2 = Counter(tokens2)

    # dot product
    dot = sum(v1[t] * v2[t] for t in v1 if t in v2)

    # magnitudes
    mag1 = math.sqrt(sum(v * v for v in v1.values()))
    mag2 = math.sqrt(sum(v * v for v in v2.values()))

    if mag1 == 0 or mag2 == 0:
        return 0.0

    return dot / (mag1 * mag2)


# ==========================================================
# N-GRAM JACCARD SIMILARITY
# ==========================================================

def ngrams(tokens: List[str], n=4) -> List[str]:
    return [" ".join(tokens[i:i+n]) for i in range(len(tokens)-n+1)]


def jaccard_similarity(tokens1: List[str], tokens2: List[str]) -> float:
    n1 = set(ngrams(tokens1))
    n2 = set(ngrams(tokens2))

    if not n1 or not n2:
        return 0.0

    return len(n1 & n2) / len(n1 | n2)


# ==========================================================
# HYBRID SIMILARITY SCORE
# ==========================================================

def hybrid_similarity(code1: str, code2: str) -> float:
    """
    Token + Cosine + N-gram hibrit similarity üretir.
    """
    t1 = tokenize(code1)
    t2 = tokenize(code2)

    cosine = cosine_similarity(t1, t2)
    ngram = jaccard_similarity(t1, t2)

    final_score = (cosine * 0.6) + (ngram * 0.4)

    return final_score


# ==========================================================
# FUNCTION-LEVEL DUPLICATE DETECTION
# ==========================================================

def detect_function_duplicates(source: str, functions: List) -> List[Dict]:
    """
    Aynı dosya içinde duplicate fonksiyon tespiti.
    """
    results = []

    for i in range(len(functions)):
        for j in range(i + 1, len(functions)):

            f1 = functions[i]
            f2 = functions[j]

            snippet1 = "\n".join(source.split("\n")[f1.lineno - 1:f1.end_lineno])
            snippet2 = "\n".join(source.split("\n")[f2.lineno - 1:f2.end_lineno])

            sim = hybrid_similarity(snippet1, snippet2)

            if sim >= 0.35:  # eşik daha akıllı
                results.append({
                    "function_1": f1.name,
                    "function_2": f2.name,
                    "similarity": round(sim, 3)
                })

    return results


# ==========================================================
# MODULE-LEVEL DUPLICATE DETECTION
# ==========================================================

def detect_module_duplicate(source_a: str, source_b: str):
    """
    İki farklı dosya arasında duplicate tespiti.
    """
    sim = hybrid_similarity(source_a, source_b)

    if sim >= 0.25:
        return {
            "similarity": round(sim, 3)
        }

    return None
