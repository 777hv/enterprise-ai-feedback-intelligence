import csv
import re
from collections.abc import Iterable
from dataclasses import dataclass

from pydantic import ValidationError

from feedback_intelligence.feedback import FeedbackRow

CSV_COLUMNS = ("external_id", "submitted_on", "channel", "rating", "comment")


@dataclass
class CsvImportResult:
    accepted: list[tuple[int, FeedbackRow]]
    rejected: list[tuple[int, str]]


def parse_feedback_csv(lines: Iterable[str]) -> CsvImportResult:
    reader = csv.reader(lines, strict=True)
    if tuple(next(reader, [])) != CSV_COLUMNS:
        raise ValueError("Invalid CSV header.")

    result = CsvImportResult(accepted=[], rejected=[])
    line_number = reader.line_num + 1

    for values in reader:
        current_line = line_number
        line_number = reader.line_num + 1

        if len(values) != len(CSV_COLUMNS):
            result.rejected.append((current_line, "Incorrect number of columns."))
            continue

        data = dict(zip(CSV_COLUMNS, values, strict=True))
        if not re.fullmatch(r"[0-9]{4}-[0-9]{2}-[0-9]{2}", data["submitted_on"]):
            result.rejected.append((current_line, "submitted_on must use YYYY-MM-DD."))
            continue

        if data["rating"] not in {"", "1", "2", "3", "4", "5"}:
            result.rejected.append((current_line, "rating must be an integer from 1 to 5."))
            continue

        data["external_id"] = data["external_id"].strip()
        data["comment"] = data["comment"].strip()
        if data["rating"] == "":
            del data["rating"]

        try:
            feedback = FeedbackRow.model_validate(data)
        except ValidationError as error:
            issue = error.errors()[0]
            result.rejected.append((current_line, f"{issue['loc'][0]}: {issue['msg']}"))
        else:
            result.accepted.append((current_line, feedback))

    return result
