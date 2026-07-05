#!/usr/bin/env python3
"""Deterministic progress analysis for question-bank-based exams."""

from __future__ import annotations

import argparse
import csv
import json
import sys
from collections import defaultdict
from pathlib import Path
from typing import Any


def load_json(path: Path) -> Any:
    try:
        return json.loads(path.read_text(encoding="utf-8"))
    except json.JSONDecodeError as error:
        raise SystemExit(f"Invalid JSON in {path}: {error}") from error


def load_questions(path: Path) -> list[dict[str, Any]]:
    if path.suffix.lower() == ".csv":
        with path.open("r", encoding="utf-8-sig", newline="") as handle:
            return list(csv.DictReader(handle))

    data = load_json(path)
    if isinstance(data, list):
        questions = data
    elif isinstance(data, dict):
        questions = data.get("questions") or data.get("items") or []
    else:
        questions = []

    if not isinstance(questions, list):
        raise SystemExit("Question bank must be a JSON array or an object with a questions array.")

    normalized = []
    for index, question in enumerate(questions, start=1):
        if not isinstance(question, dict):
            raise SystemExit(f"Question #{index} is not an object.")
        qid = str(question.get("id") or question.get("questionId") or "").strip()
        if not qid:
            raise SystemExit(f"Question #{index} is missing id.")
        normalized.append({**question, "id": qid})
    return normalized


def load_progress(path: Path) -> dict[str, dict[str, Any]]:
    data = load_json(path)
    raw_stats: Any

    if isinstance(data, dict) and isinstance(data.get("questionStats"), dict):
        raw_stats = [
            {"questionId": question_id, **stats}
            for question_id, stats in data["questionStats"].items()
            if isinstance(stats, dict)
        ]
    elif isinstance(data, dict) and isinstance(data.get("stats"), list):
        raw_stats = data["stats"]
    elif isinstance(data, list):
        raw_stats = data
    else:
        raw_stats = []

    stats: dict[str, dict[str, Any]] = {}
    for index, row in enumerate(raw_stats, start=1):
        if not isinstance(row, dict):
            raise SystemExit(f"Progress row #{index} is not an object.")
        question_id = str(row.get("questionId") or row.get("question_id") or row.get("id") or "").strip()
        if not question_id:
            continue
        attempts = int(row.get("attempts") or 0)
        correct = int(row.get("correct") or 0)
        wrong = int(row.get("wrong") or max(0, attempts - correct))
        stats[question_id] = {
            "attempts": attempts,
            "correct": correct,
            "wrong": wrong,
            "lastAnswer": row.get("lastAnswer") or row.get("last_answer") or "",
            "lastAt": row.get("lastAt") or row.get("last_at") or "",
        }
    return stats


def load_wrong_events(path: Path | None) -> dict[str, int]:
    if not path:
        return {}
    data = load_json(path)
    events = data.get("wrongEvents") if isinstance(data, dict) else data
    if not isinstance(events, list):
        return {}
    counts: dict[str, int] = defaultdict(int)
    for event in events:
        if not isinstance(event, dict):
            continue
        question_id = str(event.get("questionId") or event.get("question_id") or event.get("id") or "").strip()
        if question_id:
            counts[question_id] += 1
    return dict(counts)


def pct(numerator: float, denominator: float) -> float:
    if denominator <= 0:
        return 0.0
    return round(numerator / denominator * 100, 2)


def risk_label(coverage: float, accuracy: float, pass_line: float, safe_line: float) -> str:
    if coverage < 50 or accuracy < pass_line:
        return "high"
    if coverage < 80 or accuracy < safe_line:
        return "medium"
    return "low"


def analyze(
    questions: list[dict[str, Any]],
    progress: dict[str, dict[str, Any]],
    wrong_events: dict[str, int],
    pass_line: float,
    safe_line: float,
) -> dict[str, Any]:
    total = len(questions)
    known_ids = {question["id"] for question in questions}
    attempted_ids = {qid for qid, stat in progress.items() if qid in known_ids and int(stat["attempts"]) > 0}

    total_attempts = sum(int(progress.get(qid, {}).get("attempts", 0)) for qid in known_ids)
    total_correct = sum(int(progress.get(qid, {}).get("correct", 0)) for qid in known_ids)
    total_wrong = sum(int(progress.get(qid, {}).get("wrong", 0)) for qid in known_ids)

    chapters: dict[str, dict[str, Any]] = defaultdict(
        lambda: {
            "questionCount": 0,
            "attempted": 0,
            "attempts": 0,
            "correct": 0,
            "wrong": 0,
            "repeatedWrong": 0,
            "lastStillWrong": 0,
        }
    )

    wrong_priority = []
    for question in questions:
        qid = question["id"]
        chapter = str(question.get("chapter") or question.get("topic") or question.get("subject") or "Uncategorized")
        stat = progress.get(qid, {"attempts": 0, "correct": 0, "wrong": 0, "lastAnswer": ""})
        attempts = int(stat.get("attempts", 0))
        correct = int(stat.get("correct", 0))
        wrong = max(int(stat.get("wrong", 0)), wrong_events.get(qid, 0))
        answer = str(question.get("answer") or "")
        last_answer = str(stat.get("lastAnswer") or "")
        last_still_wrong = bool(last_answer and answer and last_answer != answer)

        chapter_stat = chapters[chapter]
        chapter_stat["questionCount"] += 1
        if attempts:
            chapter_stat["attempted"] += 1
        chapter_stat["attempts"] += attempts
        chapter_stat["correct"] += correct
        chapter_stat["wrong"] += wrong
        if wrong >= 2:
            chapter_stat["repeatedWrong"] += 1
        if last_still_wrong:
            chapter_stat["lastStillWrong"] += 1

        if wrong > 0 or last_still_wrong:
            priority = "P0" if wrong >= 2 or last_still_wrong else "P1"
            wrong_priority.append(
                {
                    "questionId": qid,
                    "priority": priority,
                    "chapter": chapter,
                    "wrong": wrong,
                    "attempts": attempts,
                    "lastStillWrong": last_still_wrong,
                }
            )

    chapter_rows = []
    for chapter, row in chapters.items():
        coverage = pct(row["attempted"], row["questionCount"])
        accuracy = pct(row["correct"], row["attempts"])
        chapter_rows.append(
            {
                "chapter": chapter,
                **row,
                "coverageRate": coverage,
                "accuracyRate": accuracy,
                "risk": risk_label(coverage, accuracy, pass_line, safe_line),
            }
        )

    chapter_rows.sort(key=lambda row: ({"high": 0, "medium": 1, "low": 2}[row["risk"]], row["coverageRate"], row["accuracyRate"], row["chapter"]))
    wrong_priority.sort(key=lambda row: (row["priority"], -row["wrong"], row["lastStillWrong"] is False, row["chapter"], row["questionId"]))

    return {
        "summary": {
            "totalQuestions": total,
            "attemptedQuestions": len(attempted_ids),
            "unattemptedQuestions": max(0, total - len(attempted_ids)),
            "coverageRate": pct(len(attempted_ids), total),
            "totalAttempts": total_attempts,
            "correctAttempts": total_correct,
            "wrongAttempts": total_wrong,
            "accuracyRate": pct(total_correct, total_attempts),
            "passLine": pass_line,
            "safeLine": safe_line,
        },
        "chapters": chapter_rows,
        "wrongPriority": wrong_priority,
    }


def render_markdown(result: dict[str, Any], max_chapters: int, max_wrong: int) -> str:
    summary = result["summary"]
    lines = [
        "# Exam Progress Analysis",
        "",
        "## Summary",
        "",
        f"- Total questions: {summary['totalQuestions']}",
        f"- Attempted questions: {summary['attemptedQuestions']}",
        f"- Coverage: {summary['coverageRate']}%",
        f"- Accuracy: {summary['accuracyRate']}%",
        f"- Total attempts: {summary['totalAttempts']}",
        f"- Wrong attempts: {summary['wrongAttempts']}",
        "",
        "## Chapter Risk",
        "",
        "| Chapter | Coverage | Accuracy | Wrong | Repeated wrong | Last still wrong | Risk |",
        "| --- | ---: | ---: | ---: | ---: | ---: | --- |",
    ]
    chapter_rows = result["chapters"][:max_chapters]
    for row in chapter_rows:
        lines.append(
            f"| {row['chapter']} | {row['coverageRate']}% | {row['accuracyRate']}% | "
            f"{row['wrong']} | {row['repeatedWrong']} | {row['lastStillWrong']} | {row['risk']} |"
        )
    if len(result["chapters"]) > max_chapters:
        lines.append(
            f"\nShowing {max_chapters} of {len(result['chapters'])} chapters. "
            "Use JSON output for the full table."
        )
    lines.extend(["", "## Wrong Question Priority", ""])
    if not result["wrongPriority"]:
        lines.append("- No wrong questions found in the provided progress.")
    else:
        lines.extend([
            "| Priority | Question | Chapter | Wrong | Attempts | Last still wrong |",
            "| --- | --- | --- | ---: | ---: | --- |",
        ])
        for row in result["wrongPriority"][:max_wrong]:
            lines.append(
                f"| {row['priority']} | {row['questionId']} | {row['chapter']} | "
                f"{row['wrong']} | {row['attempts']} | {'yes' if row['lastStillWrong'] else 'no'} |"
            )
        if len(result["wrongPriority"]) > max_wrong:
            lines.append(
                f"\nShowing {max_wrong} of {len(result['wrongPriority'])} wrong-priority rows. "
                "Use JSON output for the full table."
            )
    return "\n".join(lines) + "\n"


def main() -> int:
    parser = argparse.ArgumentParser(description="Analyze question-bank exam progress.")
    parser.add_argument("--questions", required=True, type=Path, help="Question bank JSON or CSV.")
    parser.add_argument("--progress", required=True, type=Path, help="Progress JSON.")
    parser.add_argument("--wrong-events", type=Path, help="Optional wrong-event JSON.")
    parser.add_argument("--pass-line", type=float, default=70.0, help="Pass line percentage.")
    parser.add_argument("--safe-line", type=float, default=80.0, help="Safe line percentage.")
    parser.add_argument("--format", choices=["json", "markdown"], default="json")
    parser.add_argument("--max-chapters", type=int, default=50, help="Maximum chapter rows in markdown output.")
    parser.add_argument("--max-wrong", type=int, default=50, help="Maximum wrong-priority rows in markdown output.")
    args = parser.parse_args()

    questions = load_questions(args.questions)
    progress = load_progress(args.progress)
    wrong_events = load_wrong_events(args.wrong_events)
    result = analyze(questions, progress, wrong_events, args.pass_line, args.safe_line)

    if args.format == "markdown":
        sys.stdout.write(render_markdown(result, max(1, args.max_chapters), max(1, args.max_wrong)))
    else:
        json.dump(result, sys.stdout, ensure_ascii=False, indent=2)
        sys.stdout.write("\n")
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
