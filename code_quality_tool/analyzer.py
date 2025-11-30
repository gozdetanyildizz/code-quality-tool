# code_quality_tool/analyzer.py

import ast
import math
from pathlib import Path
from typing import List, Dict


# ==========================================================
# ------------------ HALSTEAD METRİKLERİ -------------------
# ==========================================================

def halstead_metrics(source: str):
    operators = set()
    operands = set()
    total_operators = 0
    total_operands = 0

    tokens = source.replace("\n", " ").replace("\t", " ").split(" ")

    for t in tokens:
        if t.strip() == "":
            continue

        if t in ["+", "-", "*", "/", "%", "==", "!=", "<", ">", "<=", ">=", "=", "and", "or", "not", "in"]:
            operators.add(t)
            total_operators += 1
        else:
            operands.add(t)
            total_operands += 1

    n1 = len(operators)
    n2 = len(operands)
    N1 = total_operators
    N2 = total_operands

    vocabulary = n1 + n2
    length = N1 + N2

    if vocabulary == 0:
        volume = 0
    else:
        volume = length * math.log2(vocabulary)

    return {
        "n1": n1,
        "n2": n2,
        "N1": N1,
        "N2": N2,
        "vocabulary": vocabulary,
        "length": length,
        "volume": volume,
    }


# ==========================================================
# ----------------- MAINTAINABILITY INDEX ------------------
# ==========================================================

def maintainability_index(cc: int, loc: int, halstead_vol: float):
    mi = max(
        0,
        (171
         - 5.2 * math.log(max(halstead_vol, 1))
         - 0.23 * cc
         - 16.2 * math.log(max(loc, 1)))
        * 100 / 171
    )
    return mi


# ==========================================================
# ----------------- COGNITIVE COMPLEXITY -------------------
# ==========================================================

class CognitiveComplexityVisitor(ast.NodeVisitor):
    def __init__(self):
        self.score = 0
        self.nesting = 0

    def add(self, amount=1):
        self.score += amount + self.nesting

    def visit_If(self, node):
        self.add()
        self.nesting += 1
        self.generic_visit(node)
        self.nesting -= 1

    def visit_For(self, node):
        self.add()
        self.nesting += 1
        self.generic_visit(node)
        self.nesting -= 1

    def visit_While(self, node):
        self.add()
        self.nesting += 1
        self.generic_visit(node)
        self.nesting -= 1

    def visit_Try(self, node):
        self.add()
        self.nesting += 1
        self.generic_visit(node)
        self.nesting -= 1


# ==========================================================
# ----------------- FONKSİYON & SINIF MODEL ----------------
# ==========================================================

class FunctionInfo:
    def __init__(self, name, lineno, end_lineno, loc, parameter_count,
                 cyclomatic_complexity, cognitive_complexity, maintainability_index):
        self.name = name
        self.lineno = lineno
        self.end_lineno = end_lineno
        self.loc = loc
        self.parameter_count = parameter_count
        self.cyclomatic_complexity = cyclomatic_complexity
        self.cognitive_complexity = cognitive_complexity
        self.maintainability_index = maintainability_index


class ClassInfo:
    def __init__(self, name, lineno, end_lineno, loc, method_count, total_complexity):
        self.name = name
        self.lineno = lineno
        self.end_lineno = end_lineno
        self.loc = loc
        self.method_count = method_count
        self.total_complexity = total_complexity


# ==========================================================
# ----------------- CC HESAPLAMA ---------------------------
# ==========================================================

class CCVisitor(ast.NodeVisitor):
    def __init__(self):
        self.score = 1

    def generic_visit(self, node):
        if isinstance(node, (ast.If, ast.For, ast.While, ast.And, ast.Or, ast.Try)):
            self.score += 1
        super().generic_visit(node)


# ==========================================================
# ----------------- HOTSPOT LINE ANALYZER ------------------
# ==========================================================

def hotspot_line_analysis(source: str, functions: List[FunctionInfo]):
    hotspots = []

    lines = source.split("\n")

    for f in functions:
        for lineno in range(f.lineno, f.end_lineno + 1):
            if lineno - 1 >= len(lines):
                continue
            line_content = lines[lineno - 1]

            risk = (
                f.cyclomatic_complexity * 3
                + f.cognitive_complexity * 2
                + (100 - f.maintainability_index) * 0.5
            )

            risk = max(0, min(100, int(risk)))

            hotspots.append({
                "function": f.name,
                "lineno": lineno,
                "content": line_content,
                "hotspot": risk
            })

    return hotspots


# ==========================================================
# ---------------------- ANA ANALİZ -------------------------
# ==========================================================

def analyze_file(path: Path):
    source = path.read_text(encoding="utf-8")
    tree = ast.parse(source)

    functions: List[FunctionInfo] = []
    classes: List[ClassInfo] = []

    # ---------------- Fonksiyonlar ------------------
    for node in ast.walk(tree):
        if isinstance(node, ast.FunctionDef):
            cc = CCVisitor()
            cc.visit(node)

            cog = CognitiveComplexityVisitor()
            cog.visit(node)

            hal = halstead_metrics(source)

            mi = maintainability_index(
                cc.score,
                len(source.split("\n")),
                hal["volume"]
            )

            f = FunctionInfo(
                name=node.name,
                lineno=node.lineno,
                end_lineno=node.end_lineno,
                loc=node.end_lineno - node.lineno + 1,
                parameter_count=len(node.args.args),
                cyclomatic_complexity=cc.score,
                cognitive_complexity=cog.score,
                maintainability_index=mi
            )
            functions.append(f)

    # ---------------- Sınıflar ------------------------
    for node in ast.walk(tree):
        if isinstance(node, ast.ClassDef):
            method_count = 0
            total_complexity = 0

            for b in node.body:
                if isinstance(b, ast.FunctionDef):
                    method_count += 1
                    cc = CCVisitor()
                    cc.visit(b)
                    total_complexity += cc.score

            c = ClassInfo(
                name=node.name,
                lineno=node.lineno,
                end_lineno=node.end_lineno,
                loc=node.end_lineno - node.lineno + 1,
                method_count=method_count,
                total_complexity=total_complexity
            )
            classes.append(c)

    # ---------------- Hotspots ------------------------
    hotspots = hotspot_line_analysis(source, functions)

    # ⭐★★★ HATA BURADAYDI! Fonksiyonun DIŞINA çıkmıştı.
    return functions, classes, hotspots
