# Question Bank Exam Coach

A Codex skill that turns question-bank-based exam materials into coverage plans, wrong-answer priorities, weak-chapter reviews, and exam-readiness study plans.

This is not a generic study coach. It is designed for exams where practice can be counted: question banks, mock exams, past papers, answer histories, and wrong-answer records.

## Good Fit

- Standardized exams with question banks, mock papers, past papers, or chapter drills.
- Exams with a clear pass line or target score.
- Materials that can be tagged by subject, chapter, topic, source, or type.
- Learners who can track attempts, wrong answers, and mock results.

## Not a Good Fit

- Essay-only exams, interviews, oral exams, portfolio reviews, or creative work.
- Learning goals without a question bank or measurable practice records.
- Situations where the user only wants broad study motivation.

## Example Prompts

```text
Use $question-bank-exam-coach to analyze my question bank and progress JSON, then create a 14-day study plan.
```

```text
Use $question-bank-exam-coach to rank my wrong questions and tell me which chapters I should repair first.
```

```text
Use $question-bank-exam-coach to decide whether I am ready for the exam based on my mock results and recent practice groups.
```

## Minimal Inputs

Question bank:

```json
{
  "questions": [
    {
      "id": "Q-001",
      "subject": "Regulation",
      "chapter": "1.1",
      "topic": "Licensing",
      "answer": "C"
    }
  ]
}
```

Progress:

```json
{
  "questionStats": {
    "Q-001": {
      "attempts": 3,
      "correct": 1,
      "wrong": 2,
      "lastAnswer": "A"
    }
  }
}
```

## Deterministic Analysis Script

```bash
python3 scripts/analyze_exam_progress.py \
  --questions examples/generic-certification/question-bank.json \
  --progress examples/generic-certification/progress.json \
  --wrong-events examples/generic-certification/wrong-events.json \
  --format markdown
```

Example output:

```markdown
# Exam Progress Analysis

## Summary

- Total questions: 8
- Attempted questions: 6
- Coverage: 75.0%
- Accuracy: 40.0%
- Total attempts: 10
- Wrong attempts: 6

## Chapter Risk

| Chapter | Coverage | Accuracy | Wrong | Repeated wrong | Last still wrong | Risk |
| --- | ---: | ---: | ---: | ---: | ---: | --- |
| 3.2 | 0.0% | 0.0% | 0 | 0 | 0 | high |
| 2.2 | 100.0% | 0.0% | 2 | 1 | 1 | high |
| 3.1 | 100.0% | 0.0% | 1 | 0 | 1 | high |
| 1.1 | 100.0% | 40.0% | 3 | 1 | 1 | high |

## Wrong Question Priority

| Priority | Question | Chapter | Wrong | Attempts | Last still wrong |
| --- | --- | --- | ---: | ---: | --- |
| P0 | GC-002 | 1.1 | 2 | 3 | yes |
| P0 | GC-005 | 2.2 | 2 | 2 | yes |
| P0 | GC-006 | 3.1 | 1 | 1 | yes |
| P1 | GC-001 | 1.1 | 1 | 2 | no |
```

## Installation

Copy this folder into your Codex skills directory:

```bash
cp -R question-bank-exam-coach ~/.codex/skills/
```

Then invoke it with `$question-bank-exam-coach`.

## Usage and Feedback

If this skill helps with your exam prep workflow, please star the repository so others can find it.

Open an issue if you want to share:

- The type of question-bank exam you tried it with.
- Which input format worked or did not work for your materials.
- Whether the chapter-risk and wrong-question priority output matched your review process.
- Bugs, unclear instructions, or missing examples.

Please do not upload proprietary question banks, paid course materials, real exam answer keys, personal data, or secrets in issues or pull requests.

## Repository Contents

- `SKILL.md`: Triggering and workflow instructions.
- `references/`: Methodology, input formats, review rules, and publishing guidance.
- `scripts/analyze_exam_progress.py`: Deterministic progress analyzer.
- `examples/`: Sanitized sample inputs.

## Copyright and Disclaimer

This repository does not include any proprietary question bank, commercial PDF, paid training material, or real exam answer key. Use self-made, licensed, or sanitized materials.

This skill is independent, unofficial, and does not guarantee passing any exam.
