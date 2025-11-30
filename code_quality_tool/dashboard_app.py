# code_quality_tool/dashboard_app.py

from pathlib import Path
from typing import List, Dict, Any
from flask import Flask, render_template, request

from .directory_analyzer import analyze_directory
from .analyzer import analyze_file
from .smells import detect_smells
from .duplicate_detector import detect_function_duplicates

# --------------------------------------------------------
# 1) Flask Uygulaması – EN ÜSTE GELMEK ZORUNDA
# --------------------------------------------------------
BASE_DIR = Path(__file__).resolve().parent
TEMPLATES_DIR = BASE_DIR / "templates"
STATIC_DIR = BASE_DIR / "static"

app = Flask(
    __name__,
    template_folder=str(TEMPLATES_DIR),
    static_folder=str(STATIC_DIR)
)

# --------------------------------------------------------
# 2) Heatmap renk fonksiyonu
# --------------------------------------------------------
def risk_to_color(score: float) -> str:
    score = max(0, min(score, 100))
    hue = 120 - int(score * 1.2)
    return f"hsl({hue}, 75%, 50%)"

# --------------------------------------------------------
# 3) ANA SAYFA
# --------------------------------------------------------
@app.route("/", methods=["GET", "POST"])
def index():
    # Klasör yolu al
    if request.method == "POST":
        root = request.form.get("root_path", "").strip()
    else:
        root = request.args.get("root", "").strip()

    if not root:
        root = str(Path.cwd())

    root_path = Path(root)
    error_msg = None
    project_results = []
    module_duplicates = []

    # Analiz
    if root_path.exists() and root_path.is_dir():
        try:
            project_results, module_duplicates = analyze_directory(str(root_path))
        except Exception as e:
            error_msg = f"Analiz sırasında hata oluştu: {e}"
    else:
        error_msg = "Geçersiz klasör yolu."

    # Metrikler
    total_files = len(project_results)
    total_functions = sum(len(item["functions"]) for item in project_results)

    all_mi = [f.maintainability_index for item in project_results for f in item["functions"]]
    all_cc = [f.cyclomatic_complexity for item in project_results for f in item["functions"]]

    avg_mi = sum(all_mi)/len(all_mi) if all_mi else 0.0
    avg_cc = sum(all_cc)/len(all_cc) if all_cc else 0.0

    # Dosya özetleri
    file_summaries = []
    for item in project_results:
        if not item["functions"]:
            continue

        worst_mi = min(f.maintainability_index for f in item["functions"])
        max_cc = max(f.cyclomatic_complexity for f in item["functions"])
        smell_count = len(item["smells"])

        file_summaries.append({
            "filename": item["filename"],
            "path": item["path"],
            "worst_mi": worst_mi,
            "max_cc": max_cc,
            "smell_count": smell_count
        })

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

# --------------------------------------------------------
# 4) DOSYA DETAY SAYFASI
# --------------------------------------------------------
@app.route("/file/<path:filepath>")
def file_detail(filepath):
    file_path = Path(filepath)

    if not file_path.exists():
        return f"Dosya bulunamadı: {filepath}", 404

    source = file_path.read_text(encoding="utf-8")

    functions, classes, hotspots = analyze_file(file_path)

    func_summary = [{
        "name": f.name,
        "loc": f.loc,
        "cc": f.cyclomatic_complexity,
        "cognitive": f.cognitive_complexity,
        "mi": f.maintainability_index,
    } for f in functions]

    smells = detect_smells(functions, classes, source)

    duplicates = detect_function_duplicates(source, functions)

    heatmap_rows = []
    for h in hotspots:
        risk = float(h.get("hotspot", 0))
        heatmap_rows.append({
            "lineno": h.get("lineno"),
            "risk": int(risk),
            "color": risk_to_color(risk),
            "content": h.get("content", "").rstrip(),
        })

    return render_template(
        "file_detail.html",
        file_path=str(file_path),
        func_summary=func_summary,
        smells=smells,
        duplicates=duplicates,
        heatmap_rows=heatmap_rows,
    )

# --------------------------------------------------------
# 5) UYGULAMA BAŞLAT
# --------------------------------------------------------
if __name__ == "__main__":
    app.run(debug=True)
