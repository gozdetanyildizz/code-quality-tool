# code_quality_tool/hotspot_analyzer.py

import ast
import tokenize
from io import StringIO

def compute_lexical_density(line: str) -> int:
    """
    Token sayısı: lexical karmaşıklık
    """
    try:
        tokens = list(tokenize.generate_tokens(StringIO(line).readline))
        return len(tokens)
    except:
        return 1

def compute_halstead_line_score(operators: int, operands: int) -> float:
    if operators == 0 or operands == 0:
        return 1.0
    return (operators * operands) ** 0.5

def compute_hotspot_score(
    nesting: int,
    cognitive: int,
    cyclomatic: int,
    halstead_score: float,
    lexical_density: int,
    line_length: int
):
    """
    0–100 arası bir risk skoru üretir.
    """

    score = (
        nesting * 8 +
        cognitive * 4 +
        cyclomatic * 6 +
        halstead_score * 3 +
        lexical_density * 2 +
        (line_length / 4)
    )

    # normalize
    return min(100, round(score, 2))


def analyze_hotspots(source: str):
    """
    Dosyayı satır satır analiz eder.
    """
    lines = source.split("\n")
    results = []

    # AST parse
    try:
        tree = ast.parse(source)
    except:
        tree = None

    # Nesting (indentation-based approx)
    for idx, line in enumerate(lines, start=1):
        stripped = line.lstrip()
        indent = len(line) - len(stripped)
        nesting = indent // 4

        lexical_density = compute_lexical_density(line)

        # Halstead approx per line
        operators = sum(1 for c in line if c in "+-*/%=&|<>!^")
        operands = max(1, len(stripped.split()) - operators)
        halstead_score = compute_halstead_line_score(operators, operands)

        # Cognitive & CC per line (approx)
        cognitive = stripped.count("if") + stripped.count("for") + stripped.count("while") + stripped.count("try")
        cyclo = stripped.count("if") + stripped.count("and") + stripped.count("or") + stripped.count("for") + stripped.count("while")

        hotspot_value = compute_hotspot_score(
            nesting=nesting,
            cognitive=cognitive,
            cyclomatic=cyclo,
            halstead_score=halstead_score,
            lexical_density=lexical_density,
            line_length=len(line)
        )

        results.append({
            "lineno": idx,
            "content": line,
            "nesting": nesting,
            "cognitive": cognitive,
            "cyclomatic": cyclo,
            "lexical_density": lexical_density,
            "halstead": round(halstead_score, 2),
            "hotspot": hotspot_value
        })

    return results
