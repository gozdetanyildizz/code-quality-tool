from typing import Dict, List


SUGGESTIONS = {
    "Long Method": [
        "Metodu daha küçük parçalara bölün (Extract Method).",
        "Erken return (guard clauses) kullanın.",
    ],
    "Long Parameter List": [
        "Parametreleri sınıf veya obje içinde gruplayın (Parameter Object).",
        "Default değerler ekleyin.",
    ],
    "High Cyclomatic Complexity": [
        "Koşulları sadeleştirin.",
        "Fonksiyonu küçük fonksiyonlara bölün.",
        "Strategy Pattern kullanmayı düşünün.",
    ],
    "Deep Nesting": [
        "Guard clause kullanarak iç içe yapıyı azaltın.",
        "Koşulları yardımcı fonksiyonlara taşıyın.",
    ],
    "God Class": [
        "Sınıfı birden fazla sınıfa bölün (SRP).",
        "Sınıfın sorumluluklarını ayırın.",
        "Fazla metotları yardımcı sınıflara taşıyın.",
    ],
    "Data Class": [
        "Bu sınıfa işlevsel metotlar ekleyin.",
        "Veriyi işleyen mantığı ilgili sınıfa taşıyın.",
    ],
    "Long Module": [
        "Dosyayı birden çok modüle ayırmayı düşünün.",
        "Gereksiz kodları kaldırın.",
    ],
}


def generate_refactor_suggestions(smells: List[Dict]):
    result = {}
    for smell in smells:
        name = smell["target"]
        stype = smell["smell_type"]

        if stype in SUGGESTIONS:
            result.setdefault(name, [])
            for sug in SUGGESTIONS[stype]:
                if sug not in result[name]:
                    result[name].append(sug)

    return result
