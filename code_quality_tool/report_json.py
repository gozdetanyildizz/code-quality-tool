# code_quality_tool/report_json.py

import json
from typing import List, Dict


def save_json_report(
    functions,
    classes,
    smells: List[Dict],
    suggestions: Dict,
    duplicates: List[Dict],
    output_path: str
):
    """
    Tek dosya analizinin JSON çıktısını üretir.
    Yeni mimariye (FunctionInfo & ClassInfo) tam uyumludur.
    """

    data = {
        "functions": [
            {
                "name": f.name,
                "loc": f.loc,
                "parameters": f.parameter_count,
                "cyclomatic_complexity": f.cyclomatic_complexity,
                "cognitive_complexity": f.cognitive_complexity,
                "maintainability_index": f.maintainability_index,
                "start_line": f.lineno,
                "end_line": f.end_lineno,
            }
            for f in functions
        ],
        "classes": [
            {
                "name": c.name,
                "loc": c.loc,
                "method_count": c.method_count,
                "total_complexity": c.total_complexity,
            }
            for c in classes
        ],
        "smells": smells,
        "refactor_suggestions": suggestions,
        "duplicates": duplicates,
    }

    with open(output_path, "w", encoding="utf-8") as f:
        json.dump(data, f, indent=4, ensure_ascii=False)

    return output_path
