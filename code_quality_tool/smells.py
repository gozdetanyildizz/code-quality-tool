# code_quality_tool/smells.py

"""
Kod kokularını tespit eden modül.
Yeni mimariye (FunctionInfo & ClassInfo) tam uyumlu hale getirildi.
"""

import ast
from typing import List, Dict


# ---------------------------------------------------------------
# Long Function Thresholds
# ---------------------------------------------------------------
LONG_FUNCTION_LOC = 30
LONG_PARAMETER_LIST = 5
HIGH_CYCLOMATIC_COMPLEXITY = 10
HIGH_COGNITIVE_COMPLEXITY = 15


# ---------------------------------------------------------------
# KOD KOKULARINI TOPLAYAN ANA FONKSİYON
# ---------------------------------------------------------------
def detect_smells(functions, classes, source: str) -> List[Dict]:
    smells = []

    for f in functions:
        # Long Function
        if f.loc > LONG_FUNCTION_LOC:
            smells.append({
                "smell_type": "Long Function",
                "severity": "MEDIUM",
                "target": f.name,
                "message": f"{f.name} çok uzun ({f.loc} satır)."
            })

        # Long Parameter List
        if f.parameter_count > LONG_PARAMETER_LIST:
            smells.append({
                "smell_type": "Long Parameter List",
                "severity": "MEDIUM",
                "target": f.name,
                "message": f"{f.name} çok fazla parametre alıyor."
            })

        # High Cyclomatic Complexity
        if f.cyclomatic_complexity > HIGH_CYCLOMATIC_COMPLEXITY:
            smells.append({
                "smell_type": "High Cyclomatic Complexity",
                "severity": "HIGH",
                "target": f.name,
                "message": f"{f.name} karmaşıklığı yüksek."
            })

        # High Cognitive Complexity
        if f.cognitive_complexity > HIGH_COGNITIVE_COMPLEXITY:
            smells.append({
                "smell_type": "High Cognitive Complexity",
                "severity": "HIGH",
                "target": f.name,
                "message": f"{f.name} bilişsel karmaşıklığı yüksek."
            })

    # ---------------------------------------------------------------
    # Sınıf kokuları (şimdilik temel düzey)
    # ---------------------------------------------------------------
    for c in classes:
        if c.method_count > 10:
            smells.append({
                "smell_type": "Large Class",
                "severity": "MEDIUM",
                "target": c.name,
                "message": f"{c.name} çok fazla method içeriyor."
            })

    return smells
