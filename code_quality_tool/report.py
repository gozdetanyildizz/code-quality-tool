# code_quality_tool/report.py

from typing import List
from .analyzer import FunctionMetrics


def format_text_report(functions: List[FunctionMetrics]) -> str:
    lines = []
    lines.append("=== Python Kod Kalite Raporu ===\n")

    if not functions:
        lines.append("Hiç fonksiyon bulunamadı.\n")
        return "\n".join(lines)

    for func in functions:
        header = f"Fonksiyon: {func.name}"
        if func.parent_class:
            header += f" (Sınıf: {func.parent_class})"
        lines.append(header)
        lines.append(f"  Satır aralığı : {func.lineno} - {func.end_lineno} (LOC={func.loc})")
        lines.append(f"  Parametre sayısı      : {func.parameter_count}")
        lines.append(f"  Karmaşıklık (basit CC): {func.cyclomatic_complexity}")
        lines.append(f"  İç içe blok derinliği : {func.nesting_depth}")
        lines.append("-" * 40)

    return "\n".join(lines)
