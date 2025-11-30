# code_quality_tool/directory_analyzer.py

from pathlib import Path
from typing import Dict, List

from .analyzer import analyze_file
from .duplicate_detector import detect_module_duplicate
from .smells import detect_smells
from .refactor_suggestions import generate_refactor_suggestions


def analyze_directory(directory: str):
    """
    Bir klasördeki tüm .py dosyalarını analiz eder.
    analyzer üç değer döndürür:
        functions, classes, hotspots
    BU FONKSİYON SADECE 2 DEĞER DÖNDÜRÜR:
        1) project_results
        2) module_duplicates
    """

    directory = Path(directory)

    py_files = [f for f in directory.rglob("*.py")]

    project_results = []

    for file in py_files:
        source = file.read_text(encoding="utf-8")

        # analyzer üç değer döndürüyor → burada karşılıyoruz
        functions, classes, hotspots = analyze_file(file)

        smells = detect_smells(functions, classes, source)
        suggestions = generate_refactor_suggestions(smells)

        project_results.append({
            "filename": str(file.name),
            "path": str(file),
            "source": source,
            "functions": functions,
            "classes": classes,
            "hotspots": hotspots,
            "smells": smells,
            "suggestions": suggestions
        })

    # MODÜL DUPLICATE
    module_duplicates = []

    for i in range(len(project_results)):
        for j in range(i + 1, len(project_results)):
            a = project_results[i]
            b = project_results[j]

            dup = detect_module_duplicate(a["source"], b["source"])
            if dup:
                module_duplicates.append({
                    "file_1": a["path"],
                    "file_2": b["path"],
                    "similarity": dup["similarity"]
                })

    return project_results, module_duplicates
