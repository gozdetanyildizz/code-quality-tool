# code_quality_tool/project_report_json.py

import json
from pathlib import Path


def save_project_report(project_results, module_duplicates, output="project_report.json"):
    data = {
        "files": [],
        "module_duplicates": module_duplicates
    }

    for file_result in project_results:
        fns = []
        for f in file_result["functions"]:
            fns.append({
                "name": f.name,
                "loc": f.loc,
                "cyclomatic_complexity": f.cyclomatic_complexity,
                "param_count": f.parameter_count,
                "nesting": f.nesting_depth,
                "parent_class": f.parent_class,
                "lineno": f.lineno,
                "end_lineno": f.end_lineno
            })

        cls = []
        for c in file_result["classes"]:
            cls.append({
                "name": c.name,
                "loc": c.loc,
                "method_count": c.method_count,
                "total_complexity": c.total_complexity
            })

        data["files"].append({
            "filename": file_result["filename"],
            "functions": fns,
            "classes": cls,
            "smells": file_result["smells"],
            "suggestions": file_result["suggestions"]
        })

    with open(output, "w", encoding="utf-8") as f:
        json.dump(data, f, indent=4, ensure_ascii=False)

    return output
