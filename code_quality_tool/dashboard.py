# code_quality_tool/dashboard_app.py

from pathlib import Path
from typing import List, Dict, Any

from flask import Flask, render_template, request

from .directory_analyzer import analyze_directory
from .analyzer import analyze_file
from .smells import detect_smells
from .duplicate_detector import detect_function_duplicates


BASE_DIR = Path(__file__).resolve().parent
TEMPLATES_DIR = BASE_DIR / "templates"
STATIC_DIR = BASE_DIR / "static"

app = Flask(
    __name__,
    template_folder=str(TEMPLATES_DIR),
    static_folder=str(STATIC_DIR),
)


# -------------------------------------------------
# Yardımcı: Risk değerini renge çevir (0-100 arası)
# -------------------------------------------------
def risk_to_color(score: float) -> str:
    """
    0 → yeşil, 50 → turuncu, 100 → kırmızı
    HSL renk skalası ile.
    """
    if score < 0:
        score = 0
    if score > 100:
        score = 100

    # 120 (yeşil) -> 0 (kırmızı)
    hue = 120 - int(score * 1.2)
    return f"hsl({hue}, 75%, 50%)"


# -------------------------------------------------
# Ana Sayfa: Proje Özeti + Dosya Listesi
# -------------------------------------------------
@app.route("/", methods=["GET", "POST"])
def index():
    # Formdan kök dizin geldiyse onu kullan, yoksa current working dir
    if request.method == "POST":
        root = request.form.get("root_path", "").strip()
        if not root:
            root = str(Path.cwd())
    else:
        root = request.args.get("root", "").strip() or str(Path.cwd())

    root_path = Path(root)

    project_results: List[Dict[str, Any]] = []
    module_duplicates: List[Dict[str, Any]] = []
    error_msg = None

    if root_path.exists() and root_path.is_dir():
        try:
            project_results, module_duplicates = analyze_directory(str(root_path))
        except Exception as e:
            error_msg = f"Analiz sırasında hata oluştu: {e}"
    else:
        error_msg = "Geçersiz klasör yolu."

    # Özet metrikler
    total_files = len(project_results)
    total_functions = sum(len(item["functions"]) for item in project_results)

    all_mi = []
    all_cc = []
    for item in project_results:
        for f in item["functions"]:
            all_mi.append(f.maintainability_index)
            all_cc.append(f.cyclomatic_complexity)

    avg_mi = sum(all_mi) / len(all_mi) if all_mi else 0.0
    avg_cc = sum(all_cc) / len(all_cc) if all_cc else 0.0

    # En kötü dosyalar (MI düşük)
    file_summaries = []
    for item in project_results:
        if not item["functions"]:
            continue
        worst_mi = min(f.maintainability_index for f in item["functions"])
        max_cc = max(f.cyclomatic_complexity for f in item["functions"])
        smell_count = len(item["smells"])
        file_summaries.append(
            {
                "filename": item["filename"],
                "path": item["path"],
                "worst_mi": worst_mi,
                "max_cc": max_cc,
                "smell_count": smell_count,
            }
        )

    # MI küçükten büyüğe sırala (en problemli üstte)
    file_summaries.sort(key=lambda x: x["worst_mi"])

    return render_template(
        "index.html",
        root=str(root_path),
        total_files=total_files,
        total_functions=total_functions,
        avg_mi=avg_mi,
        avg_cc=avg_cc,
        file_summaries=file_summaries,
        module_duplicates=module_duplicates,
        error_msg=error_msg,
    )


# -------------------------------------------------
# Dosya Detay Sayfası
# -------------------------------------------------
@app.route("/file")
def file_detail():
    file_path_str = request.args.get("file_path", "")
    if not file_path_str:
        return "file_path parametresi eksik.", 400

    file_path = Path(file_path_str)

    if not file_path.exists():
        return f"Dosya bulunamadı: {file_path}", 404

    source = file_path.read_text(encoding="utf-8")

    # analyzer artık 3 değer döndürüyor: functions, classes, hotspots
    functions, classes, hotspots = analyze_file(file_path)

    smells = detect_smells(functions, classes, source)
    duplicates = detect_function_duplicates(source, functions)

    # Hotspot heatmap için görselleştirme datası
    heatmap_rows = []
    for h in hotspots:
        risk = float(h.get("hotspot", 0))
        color = risk_to_color(risk)
        heatmap_rows.append(
            {
                "lineno": h.get("lineno"),
                "risk": int(risk),
                "color": color,
                "content": h.get("content", ""),
            }
        )

    # Fonksiyon bazlı küçük özet (grafik kartlarında kullanmak için)
    func_summary = []
    for f in functions:
        func_summary.append(
            {
                "name": f.name,
                "loc": f.loc,
                "cc": f.cyclomatic_complexity,
                "cognitive": f.cognitive_complexity,
                "mi": f.maintainability_index,
            }
        )

    return render_template(
        "file_detail.html",
        file_path=str(file_path),
        functions=functions,
        classes=classes,
        smells=smells,
        duplicates=duplicates,
        heatmap_rows=heatmap_rows,
        func_summary=func_summary,
        source=source.splitlines(),
    )


if __name__ == "__main__":
    # Geliştirme aşamasında debug=True işini kolaylaştırır
    app.run(debug=True)
