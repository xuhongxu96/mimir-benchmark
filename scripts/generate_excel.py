#!/usr/bin/env python3

import argparse
import csv
import statistics
import sys
from pathlib import Path

try:
    import xlsxwriter
except ModuleNotFoundError:
    xlsxwriter = None


REQUIRED_HEADERS = ("Subject", "Query", "Time", "Token_remaining")
NUMERIC_HEADERS = ("Query", "Time", "Token_remaining")
SUMMARY_HEADERS = (
    "Sheet",
    "Row Count",
    "Average Query",
    "Average Time",
    "Average Token Remaining",
)


def parse_args() -> argparse.Namespace:
    parser = argparse.ArgumentParser(
        description=(
            "Generate an Excel workbook with one sheet per top-level CSV and a "
            "summary sheet containing averages and charts."
        )
    )
    parser.add_argument(
        "--input-dir",
        default=".",
        help="Directory containing the top-level CSV files. Defaults to the current directory.",
    )
    parser.add_argument(
        "--output",
        default="summary.xlsx",
        help="Output workbook path. Defaults to summary.xlsx.",
    )
    return parser.parse_args()


def ensure_xlsxwriter_available() -> None:
    if xlsxwriter is not None:
        return
    print(
        "Missing dependency: xlsxwriter.\n"
        "Install it with: python3 -m pip install xlsxwriter",
        file=sys.stderr,
    )
    sys.exit(1)


def find_csv_files(input_dir: Path) -> list[Path]:
    return sorted(
        path
        for path in input_dir.iterdir()
        if path.is_file() and path.suffix.lower() == ".csv"
    )


def unique_sheet_name(name: str, used_names: set[str]) -> str:
    cleaned = "".join("_" if ch in "[]:*?/\\"
                      else ch for ch in name).strip("'")
    if not cleaned:
        cleaned = "Sheet"
    cleaned = cleaned[:31]
    if cleaned not in used_names:
        used_names.add(cleaned)
        return cleaned

    base = cleaned[:28]
    index = 1
    while True:
        candidate = f"{base}_{index}"[:31]
        if candidate not in used_names:
            used_names.add(candidate)
            return candidate
        index += 1


def shorten_sheet_label(name: str) -> str:
    return (
        name.replace("fine_dag_as_list", "fine")
        .replace("finer_dag_as_list", "finer")
        .replace("dag_as_list", "dag")
        .replace("no_reg_reduce", "no_reg")
    )


def is_without_reg_sheet(name: str) -> bool:
    return "no_reg" in name or name.startswith("hdd_")


def read_csv_rows(csv_path: Path) -> tuple[list[str], list[list[object]], dict[str, list[float]]]:
    with csv_path.open(newline="", encoding="utf-8") as handle:
        reader = csv.DictReader(handle)
        headers = reader.fieldnames
        if headers is None:
            raise ValueError(f"{csv_path.name}: CSV file is empty.")

        missing_headers = [header for header in REQUIRED_HEADERS if header not in headers]
        if missing_headers:
            missing = ", ".join(missing_headers)
            raise ValueError(f"{csv_path.name}: missing required headers: {missing}")

        rows: list[list[object]] = []
        numeric_values: dict[str, list[float]] = {header: [] for header in NUMERIC_HEADERS}

        for line_number, row in enumerate(reader, start=2):
            if row is None or all((value or "").strip() == "" for value in row.values()):
                continue

            output_row: list[object] = []
            for header in headers:
                raw_value = (row.get(header) or "").strip()
                if header in NUMERIC_HEADERS:
                    try:
                        numeric_value = float(raw_value)
                    except ValueError as exc:
                        raise ValueError(
                            f"{csv_path.name}: invalid numeric value {raw_value!r} "
                            f"for column {header!r} on line {line_number}"
                        ) from exc
                    numeric_values[header].append(numeric_value)
                    output_row.append(numeric_value)
                else:
                    output_row.append(raw_value)
            rows.append(output_row)

    return headers, rows, numeric_values


def write_csv_sheet(workbook, sheet_name: str, headers: list[str], rows: list[list[object]]) -> None:
    worksheet = workbook.add_worksheet(sheet_name)
    header_format = workbook.add_format({"bold": True, "bg_color": "#D9E2F3", "border": 1})
    text_format = workbook.add_format({"border": 1})
    number_format = workbook.add_format({"border": 1, "num_format": "0.00"})

    worksheet.freeze_panes(1, 0)
    worksheet.autofilter(0, 0, max(len(rows), 1), len(headers) - 1)

    for col_idx, header in enumerate(headers):
        worksheet.write(0, col_idx, header, header_format)

    for row_idx, row in enumerate(rows, start=1):
        for col_idx, value in enumerate(row):
            fmt = number_format if headers[col_idx] in NUMERIC_HEADERS else text_format
            worksheet.write(row_idx, col_idx, value, fmt)

    for col_idx, header in enumerate(headers):
        values = [header] + [row[col_idx] for row in rows]
        width = max(len(str(value)) for value in values)
        worksheet.set_column(col_idx, col_idx, min(max(width + 2, 12), 32))


def write_summary_sheet(workbook, worksheet, summary_rows: list[dict[str, object]]) -> None:
    header_format = workbook.add_format({"bold": True, "bg_color": "#F4CCCC", "border": 1})
    integer_format = workbook.add_format({"border": 1, "num_format": "0"})
    decimal_format = workbook.add_format({"border": 1, "num_format": "0.00"})
    text_format = workbook.add_format({"border": 1})

    worksheet.activate()
    worksheet.set_first_sheet()
    column_widths = [28, 12, 16, 16, 24]
    for col_idx, width in enumerate(column_widths):
        worksheet.set_column(col_idx, col_idx, width)

    if not summary_rows:
        return

    reg_rows = [row for row in summary_rows if not is_without_reg_sheet(row["sheet"])]
    no_reg_rows = [row for row in summary_rows if is_without_reg_sheet(row["sheet"])]

    def write_summary_section(title: str, rows: list[dict[str, object]], start_row: int) -> int:
        worksheet.write(start_row, 0, title, header_format)
        header_row = start_row + 1
        for col_idx, header in enumerate(SUMMARY_HEADERS):
            worksheet.write(header_row, col_idx, header, header_format)

        for offset, summary in enumerate(rows, start=1):
            row_idx = header_row + offset
            worksheet.write(row_idx, 0, summary["sheet"], text_format)
            worksheet.write_number(row_idx, 1, summary["row_count"], integer_format)
            worksheet.write_number(row_idx, 2, summary["avg_query"], decimal_format)
            worksheet.write_number(row_idx, 3, summary["avg_time"], decimal_format)
            worksheet.write_number(row_idx, 4, summary["avg_token_remaining"], decimal_format)

        last_data_row = header_row + len(rows)
        worksheet.autofilter(header_row, 0, max(last_data_row, header_row), len(SUMMARY_HEADERS) - 1)

        if rows:
            query_chart = workbook.add_chart({"type": "column"})
            query_chart.add_series(
                {
                    "name": ["Summary", header_row, 2],
                    "categories": ["Summary", header_row + 1, 0, last_data_row, 0],
                    "values": ["Summary", header_row + 1, 2, last_data_row, 2],
                    "fill": {"color": "#4F81BD"},
                }
            )
            time_chart = workbook.add_chart({"type": "line"})
            time_chart.add_series(
                {
                    "name": ["Summary", header_row, 3],
                    "categories": ["Summary", header_row + 1, 0, last_data_row, 0],
                    "values": ["Summary", header_row + 1, 3, last_data_row, 3],
                    "y2_axis": True,
                    "line": {"color": "#C0504D", "width": 2.25},
                    "marker": {
                        "type": "circle",
                        "size": 5,
                        "border": {"color": "#C0504D"},
                        "fill": {"color": "#C0504D"},
                    },
                }
            )
            query_chart.combine(time_chart)
            query_chart.set_title({"name": f"{title}: Average Query and Time"})
            query_chart.set_x_axis({"name": "Sheet"})
            query_chart.set_y_axis({"name": "Average Query"})
            query_chart.set_y2_axis({"name": "Average Time"})
            query_chart.set_legend({"position": "bottom"})
            query_chart.set_style(10)

            token_chart = workbook.add_chart({"type": "column"})
            token_chart.add_series(
                {
                    "name": ["Summary", header_row, 4],
                    "categories": ["Summary", header_row + 1, 0, last_data_row, 0],
                    "values": ["Summary", header_row + 1, 4, last_data_row, 4],
                    "fill": {"color": "#6AA84F"},
                }
            )
            token_chart.set_title({"name": f"{title}: Average Remaining Tokens"})
            token_chart.set_x_axis({"name": "Sheet"})
            token_chart.set_y_axis({"name": "Average Token Remaining"})
            token_chart.set_legend({"none": True})
            token_chart.set_style(11)

            chart_row = start_row + 1
            worksheet.insert_chart(chart_row, 7, query_chart, {"x_scale": 1.5, "y_scale": 1.3})
            worksheet.insert_chart(chart_row + 18, 7, token_chart, {"x_scale": 1.5, "y_scale": 1.3})

        return max(last_data_row + 3, start_row + 36)

    worksheet.freeze_panes(2, 0)
    next_row = write_summary_section("With Reg", reg_rows, 0)
    write_summary_section("Without Reg", no_reg_rows, next_row)


def build_workbook(input_dir: Path, output_path: Path) -> None:
    csv_files = find_csv_files(input_dir)
    if not csv_files:
        raise ValueError(f"No CSV files found in {input_dir}")

    workbook = xlsxwriter.Workbook(str(output_path))
    used_sheet_names: set[str] = set()
    summary_rows: list[dict[str, object]] = []

    try:
        summary_sheet = workbook.add_worksheet("Summary")
        for csv_path in csv_files:
            headers, rows, numeric_values = read_csv_rows(csv_path)
            sheet_name = unique_sheet_name(shorten_sheet_label(csv_path.stem), used_sheet_names)
            write_csv_sheet(workbook, sheet_name, headers, rows)
            summary_rows.append(
                {
                    "sheet": sheet_name,
                    "row_count": len(rows),
                    "avg_query": statistics.mean(numeric_values["Query"]),
                    "avg_time": statistics.mean(numeric_values["Time"]),
                    "avg_token_remaining": statistics.mean(numeric_values["Token_remaining"]),
                }
            )

        write_summary_sheet(workbook, summary_sheet, summary_rows)
    finally:
        workbook.close()


def main() -> int:
    args = parse_args()
    ensure_xlsxwriter_available()

    input_dir = Path(args.input_dir).resolve()
    output_path = Path(args.output).resolve()

    if not input_dir.is_dir():
        print(f"Input directory does not exist: {input_dir}", file=sys.stderr)
        return 1

    try:
        build_workbook(input_dir, output_path)
    except ValueError as exc:
        print(str(exc), file=sys.stderr)
        return 1

    print(f"Created workbook: {output_path}")
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
