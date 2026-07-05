---
name: question-bank-exam-coach
description: Build focused study plans and review workflows for question-bank-based standardized exams. Use when the user provides or wants to organize exam syllabi, question banks, mock exams, answer histories, progress JSON, wrong-answer records, chapter coverage, passing thresholds, target scores, or exam dates. Trigger for tasks such as analyzing readiness, creating a daily study plan, ranking wrong questions, finding weak chapters, planning mock exams, or turning local exam materials into a repeatable review system. Do not use for essays, interviews, oral exams, portfolio reviews, creative exams, or learning goals without a quantifiable question bank or practice records.
---

# Question Bank Exam Coach

## Purpose

Turn materials for a question-bank-based exam into an executable review system. Focus on coverage, accuracy, wrong-question recurrence, chapter risk, mock-exam readiness, and near-exam narrowing.

This skill is not a general study coach. If the task lacks a question bank, objective practice records, or a quantifiable pass target, explain that the method is not a fit and suggest a lighter study-outline approach.

## Workflow

1. Check applicability first.
   - Read `references/applicability.md` when the fit is uncertain or the user asks about scope.
   - Continue only when the exam has practice questions, mock exams, past papers, or other countable exercises.
2. Inventory inputs.
   - Identify exam profile, syllabus, question bank, answer key, progress records, wrong-answer records, and mock results.
   - Read `references/input-format.md` when data needs normalization or the user asks what to provide.
3. Build the exam map.
   - Extract subjects, chapters, topics, question counts, pass line, safe line, mastery line, exam date, and available study time.
4. Run deterministic analysis when structured progress exists.
   - Use `scripts/analyze_exam_progress.py` for JSON question banks and progress files.
   - Treat script output as evidence, then write the plan in natural language.
5. Apply the review method.
   - Read `references/methodology.md` for coverage, grouped practice, thresholds, and exam-stage rules.
   - Read `references/review-rules.md` for wrong-question and weak-chapter prioritization.
   - Read `references/planning-rules.md` for daily plans, stage plans, and mock-exam cadence.
6. Produce action-oriented outputs.
   - Prefer concise files such as `复习总览.md`, `每日复习计划.md`, `错题优先级.md`, `薄弱章节.md`, `模拟考试安排.md`, and `考前冲刺清单.md`.
   - Always include what to do next, not just descriptive statistics.

## Output Standards

- Separate facts from recommendations.
- Show coverage, accuracy, and risk by subject or chapter when data supports it.
- Use three score bands by default unless the exam profile overrides them: pass line 70%, safe line 80%, mastery line 90%.
- Use 30-50 question groups by default for practice-session review.
- Prioritize repeated wrong answers and last-still-wrong questions over broad new practice late in preparation.
- Near the exam, stop expanding new materials unless coverage is critically incomplete.
- Do not include copyrighted question text in public examples or reusable templates unless the user confirms they have rights.

## Script

For structured inputs:

```bash
python3 scripts/analyze_exam_progress.py \
  --questions examples/generic-certification/question-bank.json \
  --progress examples/generic-certification/progress.json \
  --format markdown
```

Use the script for statistics only. The skill user should still decide the final learning plan from the analyzed facts and the user constraints.

## GitHub Release Guidance

Read `references/github-publishing.md` before preparing a public repository, README, license text, or examples. Public releases must not include proprietary PDFs, commercial training materials, or unlicensed real exam questions.
