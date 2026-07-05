# Input Format

The skill can work from imperfect materials, but structured data improves the plan.

## Minimum Exam Profile

Markdown is fine:

```markdown
# Exam Profile

- Exam name: Example Certification
- Exam date: 2026-09-15
- Subjects: Regulation, Product, Ethics
- Pass line: 70%
- Safe line: 80%
- Mastery line: 90%
- Daily study time: 60 minutes weekdays, 120 minutes weekends
- Mock format: 75 questions, 120 minutes
```

## Question Bank JSON

Preferred schema:

```json
{
  "questions": [
    {
      "id": "Q-001",
      "subject": "Regulation",
      "chapter": "1.1",
      "topic": "Licensing",
      "answer": "C",
      "difficulty": "medium",
      "source": "self-made sample"
    }
  ]
}
```

The script also accepts a top-level array of question objects.

Required field:

- `id`

Useful fields:

- `subject`
- `chapter`
- `topic`
- `answer`
- `difficulty`
- `source`

## Progress JSON

Preferred schema:

```json
{
  "questionStats": {
    "Q-001": {
      "attempts": 3,
      "correct": 1,
      "wrong": 2,
      "lastAnswer": "A",
      "lastAt": "2026-07-01T10:00:00Z"
    }
  }
}
```

The script also accepts an array:

```json
[
  {
    "questionId": "Q-001",
    "attempts": 3,
    "correct": 1,
    "wrong": 2,
    "lastAnswer": "A"
  }
]
```

## Wrong Answer JSON

Optional. Useful when the progress file lacks event detail.

```json
{
  "wrongEvents": [
    {
      "questionId": "Q-001",
      "selected": "A",
      "answer": "C",
      "time": "2026-07-01T10:00:00Z"
    }
  ]
}
```

## Markdown Inputs

Use Markdown for human-authored materials such as:

- Exam profile.
- Syllabus.
- Wrong-question notes.
- Mock exam summaries.
- Study logs.

When Markdown contains real question text, do not include it in public repositories unless the user owns the rights.

## Missing Data Rules

- No question bank: produce a syllabus plan, not readiness analysis.
- Question bank but no progress: produce a first-pass coverage plan.
- Progress but no chapter tags: analyze overall readiness and ask the user to add tags for chapter risk.
- Wrong answers but no timestamps: rank by wrong count, not recency.
