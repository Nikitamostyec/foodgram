import json
from pathlib import Path


def main():
    project_root = Path(__file__).resolve().parent.parent
    report_path = project_root / "diploma.postman_test_run.json"
    out_path = project_root / "diploma.postman_failures_utf8_bom.txt"

    if not report_path.exists():
        print(f"Report not found: {report_path}")
        return

    with report_path.open("r", encoding="utf-8-sig") as f:
        data = json.load(f)

    executions = data.get("run", {}).get("executions", [])
    failed = []

    for exec_item in executions:
        item = exec_item.get("item", {})
        name = item.get("name")
        request = exec_item.get("request", {})
        url = request.get("url", {})
        path = "/".join(url.get("path") or [])
        method = request.get("method")

        resp = exec_item.get("response") or {}
        http_code = resp.get("code")
        http_status = resp.get("status")

        for assertion in exec_item.get("assertions", []):
            err = assertion.get("error")
            if not err:
                continue
            failed.append(
                {
                    "name": name,
                    "method": method,
                    "path": path,
                    "http_code": http_code,
                    "http_status": http_status,
                    "assertion": assertion.get("assertion"),
                    "message": err.get("message"),
                }
            )

    lines = []
    if not failed:
        lines.append("No failed assertions found.")
    else:
        lines.append(f"Total failed assertions: {len(failed)}")
        lines.append("")
        for i, item in enumerate(failed, start=1):
            code = item["http_code"]
            st = item["http_status"]
            if code is not None and st:
                code_line = f"   Код ответа : {code} ({st})"
            elif code is not None:
                code_line = f"   Код ответа : {code}"
            else:
                code_line = "   Код ответа : —"
            lines.append(
                f"{i}. {item['name']} [{item['method']} {item['path']}]")
            lines.append(code_line)
            lines.append(f"   Assertion : {item['assertion']}")
            lines.append(f"   Message   : {item['message']}")
            lines.append("")

    text = "\n".join(lines)

    # UTF-8 с BOM — чтобы Блокнот и Excel в Windows показывали кириллицу
    with out_path.open("w", encoding="utf-8-sig", newline="\n") as out:
        out.write(text)

    print(f"Written: {out_path}")
    print(f"Failed count: {len(failed)}")


if __name__ == "__main__":
    main()
