# code_quality_tool/cli.py

import argparse
from pathlib import Path

from .analyzer import analyze_file
from .smells import detect_smells
from .refactor_suggestions import generate_refactor_suggestions
from .duplicate_detector import detect_function_duplicates
from .report_json import save_json_report
from .directory_analyzer import analyze_directory
from .project_report_json import save_project_report
from .report_html import save_html_report, save_project_html_report
from .ai_refactor import AIRefactorEngine


def main():
    parser = argparse.ArgumentParser(description="Python Kod Kalite Analiz Aracı")

    parser.add_argument("path", type=str, help="Dosya veya klasör yolu")
    parser.add_argument("--json", type=str, default=None, help="Tek dosya için JSON çıktı üretir")
    parser.add_argument("--html", type=str, default=None, help="Tek dosya için HTML çıktı üretir")
    parser.add_argument("--project-json", type=str, default=None, help="Klasör için JSON proje raporu üretir")
    parser.add_argument("--project-html", type=str, default=None, help="Klasör için HTML proje raporu üretir")
    parser.add_argument("--ai-refactor", action="store_true", help="AI destekli refaktör önerileri üretir")

    args = parser.parse_args()
    path = Path(args.path)

    # --------------------------------------------------------------------
    # KLASÖR ANALİZİ MODU
    # --------------------------------------------------------------------
    if path.is_dir():
        print("\n=== Proje (Klasör) Analizi Başlatıldı ===")
        project_results, module_duplicates = analyze_directory(str(path))
        print(f"\nAnaliz edilen .py dosyası sayısı: {len(project_results)}")

        print("\n=== Dosyalar Arası Duplicate Tespiti ===")
        if not module_duplicates:
            print("Modül duplicate bulunmadı ✔")
        else:
            for d in module_duplicates:
                print(f"{d['file_1']} ↔ {d['file_2']} (sim={d['similarity']:.2f})")

        # ---------- AI Refactor (Proje Modu) ----------
        ai_project_suggestions = None

        if args.ai_refactor:
            print("\n=== AI Destekli Refaktör Önerileri (Proje Modu) ===")

            try:
                engine = AIRefactorEngine()
            except Exception as e:
                print("AI modeli yüklenemedi:", e)
                engine = None

            if engine:
                ai_project_suggestions = {}
                for file_data in project_results:
                    print(f"\n--- {file_data['filename']} ---")
                    src_lines = file_data["source"].split("\n")

                    for smell in file_data["smells"]:
                        name = smell["target"]
                        fn = next((f for f in file_data["functions"] if f.name == name), None)
                        if not fn:
                            continue

                        snippet = "\n".join(src_lines[fn.lineno - 1: fn.end_lineno])

                        print(f"\n[{fn.name}] için AI önerisi üretiliyor...")
                        try:
                            suggestion = engine.suggest_refactor(snippet, smell)
                            print("\nAI Öneri:")
                            print(suggestion)
                            print("-" * 50)

                            ai_project_suggestions.setdefault(
                                file_data["filename"], {}
                            )[fn.name] = suggestion

                        except Exception as e:
                            print("Hata:", e)

        if args.project_json:
            out = save_project_report(project_results, module_duplicates, args.project_json)
            print(f"\nProje JSON raporu oluşturuldu: {out}")

        if args.project_html:
            out = save_project_html_report(
                project_results,
                module_duplicates,
                args.project_html,
                ai_suggestions=ai_project_suggestions
            )
            print(f"\nProje HTML raporu oluşturuldu: {out}")

        return

    # --------------------------------------------------------------------
    # DOSYA ANALİZİ MODU
    # --------------------------------------------------------------------
    if not path.exists():
        print("Hata: dosya bulunamadı.")
        return

    source = path.read_text(encoding="utf-8")

    # ⭐ analyzer artık 3 değer döndürüyor
    functions, classes, hotspots = analyze_file(path)

    print("\n=== Fonksiyon Raporu ===")
    for f in functions:
        print(f"\nFonksiyon: {f.name}")
        print(f"  LOC: {f.loc}")
        print(f"  Parametre: {f.parameter_count}")
        print(f"  CC: {f.cyclomatic_complexity}")
        print(f"  Cognitive: {f.cognitive_complexity}")
        print(f"  MI: {f.maintainability_index:.1f}")

    print("\n=== Sınıf Raporu ===")
    if not classes:
        print("Bu dosyada sınıf bulunmadı.")
    else:
        for c in classes:
            print(f"\nSınıf: {c.name}")
            print(f"  LOC: {c.loc}")
            print(f"  Method: {c.method_count}")
            print(f"  Toplam CC: {c.total_complexity}")

    # --- smells ---
    smells = detect_smells(functions, classes, source)

    print("\n=== Kod Kokuları ===")
    if not smells:
        print("Kod kokusu yok ✔")
    else:
        for s in smells:
            print(f"[{s['severity']}] {s['smell_type']} → {s['target']}")
            print(f"  Açıklama: {s['message']}")

    # --- suggestions ---
    suggestions = generate_refactor_suggestions(smells)

    print("\n=== Refaktör Önerileri ===")
    for name, recs in suggestions.items():
        print(f"\n{name}:")
        for r in recs:
            print(f"  - {r}")

    # --- duplicate ---
    print("\n=== Duplicate Code (Fonksiyon Bazlı) ===")
    duplicates = detect_function_duplicates(source, functions)
    if not duplicates:
        print("Duplicate bulunmadı ✔")
    else:
        for d in duplicates:
            print(f"{d['function_1']} ↔ {d['function_2']} (sim={d['similarity']:.2f})")

    # --------------------------------------------------------------------
    # ⭐ HOTSPOT SATIR ANALİZİ — %100 HATA VERMEZ
    # --------------------------------------------------------------------
    print("\n=== Hotspot Satır Analizi ===")

    if not hotspots:
        print("Hotspot analizi yapılamadı.")
    else:
        for h in hotspots:

            # ⭐ Her formatı destekler:
            risk = (
                h.get("risk")
                or h.get("hotspot")
                or h.get("score")
                or h.get("severity")
                or 0
            )

            lineno = h.get("lineno") or h.get("line") or h.get("lineno_start") or "?"
            code = h.get("content") or h.get("code") or h.get("text") or ""

            marker = "🔥" if risk >= 70 else ("⚠️" if risk >= 40 else "✔")

            print(f"{marker} [Satır {str(lineno).rjust(4)}] Risk={str(risk).rjust(4)} | {code.strip()}")

    # --------------------------------------------------------------------
    # AI REFACTOR
    # --------------------------------------------------------------------
    ai_file_suggestions = None

    if args.ai_refactor:
        print("\n=== AI Destekli Refaktör Önerileri (Dosya Modu) ===")

        try:
            engine = AIRefactorEngine()
        except Exception as e:
            print("AI modeli yüklenemedi:", e)
            engine = None

        if engine:
            ai_file_suggestions = {}
            src_lines = source.split("\n")

            for smell in smells:
                target = smell["target"]
                fn = next((f for f in functions if f.name == target), None)
                if not fn:
                    continue

                snippet = "\n".join(src_lines[fn.lineno - 1: fn.end_lineno])

                print(f"\n[{fn.name}] için AI önerisi üretiliyor...")
                try:
                    suggestion = engine.suggest_refactor(snippet, smell)
                    print("\nAI Öneri:")
                    print(suggestion)
                    print("-" * 50)

                    ai_file_suggestions[fn.name] = suggestion

                except Exception as e:
                    print("Hata:", e)

    # JSON
    if args.json:
        out_json = save_json_report(
            functions, classes, smells, suggestions, duplicates, args.json
        )
        print(f"\nJSON rapor oluşturuldu: {out_json}")

    # HTML
    if args.html:
        out_html = save_html_report(
            functions, classes, smells, suggestions, duplicates,
            output_path=args.html,
            ai_suggestions=ai_file_suggestions,
            hotspots=hotspots
        )
        print(f"\nHTML rapor oluşturuldu: {out_html}")


if __name__ == "__main__":
    main()
