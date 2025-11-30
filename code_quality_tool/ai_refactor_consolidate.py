# code_quality_tool/ai_refactor_consolidate.py
import ast
import re
from typing import List


class AIRefactorConsolidator:
    """
    AI'nın ürettiği çoklu refaktör önerilerini analiz ederek
    en iyi tek öneriyi seçer.
    """

    def __init__(self):
        pass

    # ------------------------------------------------------------
    # Yardımcı: Kod gerçekten fonksiyon mu?
    # ------------------------------------------------------------
    def _is_valid_python_function(self, code: str) -> bool:
        code = code.strip()

        # def ile başlamalı
        if not code.startswith("def "):
            return False

        # AST parse test
        try:
            ast.parse(code)
            return True
        except SyntaxError:
            return False

    # ------------------------------------------------------------
    # Yardımcı: Fonksiyonun CC (Cyclomatic Complexity) değerini ölç
    # ------------------------------------------------------------
    def _estimate_complexity(self, code: str) -> int:
        complexity_keywords = [
            "if ", "for ", "while ", "elif ", "try:", "except:",
            "and", "or", "not", "in ", "==", "!=", "<", ">", "<=", ">="
        ]
        return sum(code.count(k) for k in complexity_keywords)

    # ------------------------------------------------------------
    # Yardımcı: Fonksiyon LOC
    # ------------------------------------------------------------
    def _loc(self, code: str) -> int:
        return len([line for line in code.split("\n") if line.strip()])

    # ------------------------------------------------------------
    # Yardımcı: Orijinal kod ile birebir aynı mı?
    # ------------------------------------------------------------
    def _is_same_as_original(self, original: str, suggestion: str) -> bool:
        clean1 = re.sub(r"\s+", "", original)
        clean2 = re.sub(r"\s+", "", suggestion)
        return clean1 == clean2

    # ------------------------------------------------------------
    # Ana Fonksiyon: Önerileri Birleştir
    # ------------------------------------------------------------
    def consolidate(self, original_code: str, suggestions: List[str]) -> str:
        """
        Çoklu AI önerisini alır → en iyi tek öneriyi döndürür.
        """

        # 1) Geçersiz önerileri filtrele
        valid = []
        for sug in suggestions:
            if not isinstance(sug, str):
                continue
            sug = sug.strip()

            # Kod değilse geç
            if not sug.startswith("def "):
                continue

            # Sentaktik test
            if not self._is_valid_python_function(sug):
                continue

            # Aynı fonksiyon ise at
            if self._is_same_as_original(original_code, sug):
                continue

            valid.append(sug)

        if not valid:
            return "# AI kullanılabilir bir refaktör önerisi üretemedi."

        # 2) Skor hesapla → complexity + LOC
        scored = []
        for sug in valid:
            score = self._estimate_complexity(sug) + self._loc(sug)
            scored.append((score, sug))

        # 3) En düşük skorlu öneri = EN TEMİZ kod
        scored.sort(key=lambda x: x[0])
        best = scored[0][1]

        return best
