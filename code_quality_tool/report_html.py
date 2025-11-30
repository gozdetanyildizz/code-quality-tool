# code_quality_tool/report_html.py

from pathlib import Path
from typing import List, Dict
import html


def _escape(text: str) -> str:
    return html.escape(text)


# ============================================================
#                TEK DOSYA HTML RAPORU
# ============================================================
def save_html_report(
    functions,
    classes,
    smells,
    suggestions,
    duplicates,
    output_path: str,
    ai_suggestions=None,
    hotspots=None,   # ⭐ Yeni parametre
):
    """Tek dosya için HTML raporu üretir."""

    html_content = """
    <html>
    <head>
        <meta charset="utf-8"/>
        <style>
            body { font-family: Arial; padding:20px; background:#fdfdfd; color:#222; }
            h1 { color:#333; }
            h2 { color:#444; margin-top:30px; border-bottom:1px solid #ccc; }
            h3 { margin-top:20px; }
            pre { background:#1e1e1e; color:#eee; padding:10px; border-radius:5px; overflow-x:auto; }
            .smell { background:#ffe6e6; padding:10px; border-left:4px solid red; border-radius:5px; margin-bottom:10px; }
            .dup { background:#e6f3ff; padding:10px; border-left:4px solid #00f; border-radius:5px; margin-bottom:10px; }
            .ai { background:#eaffea; padding:10px; border-left:4px solid #0a0; border-radius:5px; margin-bottom:10px; }
            table { width:100%; border-collapse: collapse; margin-top:15px; }
            th { background:#333; color:#fff; padding:8px; }
            td { padding:8px; }
        </style>
    </head>
    <body>
        <h1>Kod Kalite Raporu</h1>
    """

    # -----------------------------------------------------------
    # Fonksiyonlar
    # -----------------------------------------------------------
    html_content += "<h2>Fonksiyonlar</h2>"
    if not functions:
        html_content += "<p>Fonksiyon bulunamadı.</p>"
    else:
        for f in functions:
            html_content += f"""
            <h3>{_escape(f.name)}</h3>
            <ul>
                <li>LOC: {f.loc}</li>
                <li>Parametre Sayısı: {f.parameter_count}</li>
                <li>Cyclomatic Complexity: {f.cyclomatic_complexity}</li>
                <li>Cognitive Complexity: {f.cognitive_complexity}</li>
                <li>Maintainability Index: {f.maintainability_index:.1f}</li>
                <li>Satır Aralığı: {f.lineno} - {f.end_lineno}</li>
            </ul>
            """

    # -----------------------------------------------------------
    # Sınıflar
    # -----------------------------------------------------------
    html_content += "<h2>Sınıflar</h2>"
    if not classes:
        html_content += "<p>Sınıf bulunamadı.</p>"
    else:
        for c in classes:
            html_content += f"""
            <h3>{_escape(c.name)}</h3>
            <ul>
                <li>LOC: {c.loc}</li>
                <li>Method Sayısı: {c.method_count}</li>
                <li>Toplam CC: {c.total_complexity}</li>
            </ul>
            """

    # -----------------------------------------------------------
    # Kod Kokuları
    # -----------------------------------------------------------
    html_content += "<h2>Kod Kokuları</h2>"
    if not smells:
        html_content += "<p>Kod kokusu yok ✔</p>"
    else:
        for s in smells:
            html_content += f"""
            <div class="smell">
                <strong>[{_escape(s['severity'])}] {_escape(s['smell_type'])}</strong>
                → {_escape(s['target'])}<br>
                {_escape(s['message'])}
            </div>
            """

    # -----------------------------------------------------------
    # Duplicate Fonksiyonlar
    # -----------------------------------------------------------
    html_content += "<h2>Duplicate Fonksiyonlar</h2>"
    if not duplicates:
        html_content += "<p>Duplicate bulunmadı ✔</p>"
    else:
        for d in duplicates:
            html_content += f"""
            <div class="dup">
                {_escape(d['function_1'])} ↔ {_escape(d['function_2'])}
                (Benzerlik: {d['similarity']:.2f})
            </div>
            """

    # -----------------------------------------------------------
    # REFAKTÖR ÖNERİLERİ
    # -----------------------------------------------------------
    html_content += "<h2>Refaktör Önerileri</h2>"
    for func, recs in suggestions.items():
        html_content += f"<h3>{_escape(func)}</h3><ul>"
        for r in recs:
            html_content += f"<li>{_escape(r)}</li>"
        html_content += "</ul>"

    # -----------------------------------------------------------
    # HOTSPOT HEATMAP ⭐
    # -----------------------------------------------------------
    if hotspots:
        html_content += "<h2>Hotspot Satır Analizi (Risk Heatmap)</h2>"

        html_content += """
        <table>
            <tr>
                <th>Satır</th>
                <th>Risk</th>
                <th>Kod</th>
            </tr>
        """

        for h in hotspots:
            risk = h["hotspot"]

            # renk paleti
            if risk >= 70:
                color = "#ff4d4d"  # kırmızı
            elif risk >= 40:
                color = "#ffcc00"  # sarı
            else:
                color = "#66cc66"  # yeşil

            html_content += f"""
            <tr style="background:{color}33;">
                <td>{h['lineno']}</td>
                <td><b>{risk}</b></td>
                <td><pre>{_escape(h["content"])}</pre></td>
            </tr>
            """

        html_content += "</table>"

    # -----------------------------------------------------------
    # AI ÖNERİLERİ
    # -----------------------------------------------------------
    if ai_suggestions:
        html_content += "<h2>AI Destekli Refaktör Önerileri</h2>"
        for func, suggestion in ai_suggestions.items():
            html_content += f"""
            <div class="ai">
                <h3>{_escape(func)}</h3>
                <pre>{_escape(suggestion)}</pre>
            </div>
            """

    html_content += "</body></html>"

    with open(output_path, "w", encoding="utf-8") as f:
        f.write(html_content)

    return output_path



# ============================================================
#                PROJE (KLASÖR) HTML RAPORU
# ============================================================
def save_project_html_report(
    project_results: List[Dict],
    module_duplicates: List[Dict],
    output_path: str,
    ai_suggestions=None,
):
    """Bir klasör içindeki tüm .py dosyaları için proje HTML raporu üretir."""

    html_content = """
    <html>
    <head>
        <meta charset="utf-8"/>
        <style>
            body { font-family: Arial; padding:20px; }
            h2 { color:#333; border-bottom:1px solid #aaa; }
            pre { background:#1e1e1e; color:#eee; padding:10px; border-radius:5px; }
            .dup { background:#d9f0ff; padding:10px; border-left:5px solid blue; }
            .ai { background:#eaffea; padding:10px; border-left:5px solid green; }
            .file-block { background:#fafafa; padding:15px; border-radius:8px; margin-bottom:20px; }
        </style>
    </head>
    <body>
        <h1>Proje Kod Kalite Raporu</h1>
    """

    for item in project_results:
        html_content += f"""
        <div class="file-block">
            <h2>{_escape(item['filename'])}</h2>
        """

        # Fonksiyonlar
        html_content += "<h3>Fonksiyonlar</h3>"
        for f in item["functions"]:
            html_content += f"""
            <strong>{_escape(f.name)}</strong>
            <ul>
                <li>LOC: {f.loc}</li>
                <li>Parametre: {f.parameter_count}</li>
                <li>CC: {f.cyclomatic_complexity}</li>
                <li>Cognitive: {f.cognitive_complexity}</li>
                <li>MI: {f.maintainability_index:.1f}</li>
            </ul>
            """

        # Kokular
        html_content += "<h3>Kod Kokuları</h3>"
        if not item["smells"]:
            html_content += "<p>Kod kokusu yok ✔</p>"
        else:
            for s in item["smells"]:
                html_content += f"""
                <div class="smell">
                    [{_escape(s['severity'])}] {_escape(s['smell_type'])} → {_escape(s['target'])}
                </div>
                """

        # AI
        if ai_suggestions and item["filename"] in ai_suggestions:
            html_content += "<h3>AI Refaktör Önerileri</h3>"
            for func, sugg in ai_suggestions[item["filename"]].items():
                html_content += f"""
                <div class="ai">
                    <h4>{_escape(func)}</h4>
                    <pre>{_escape(sugg)}</pre>
                </div>
                """

        html_content += "</div>"

    # Module duplicates
    html_content += "<h2>Modül Duplicate Tespiti</h2>"
    if not module_duplicates:
        html_content += "<p>Modül duplicate yok ✔</p>"
    else:
        for d in module_duplicates:
            html_content += f"""
            <div class="dup">
                {_escape(d['file_1'])} ↔ {_escape(d['file_2'])}
                (sim={d['similarity']:.2f})
            </div>
            """

    html_content += "</body></html>"

    with open(output_path, "w", encoding="utf-8") as f:
        f.write(html_content)

    return output_path
