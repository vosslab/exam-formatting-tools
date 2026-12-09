# Plan: Recover horizontal space in answer choices

## Goal and context

Give instructors a predictable automatic layout for future exams and quizzes. A short
answer can share a line with its neighbors even when another answer needs a whole line.

## Design philosophy

Move complete answers at their existing print size. A choice occupies the space its
letter, formatted text, picture and caption actually need in the document.

## Scope

Use the same width and row rules for ordinary choices and lettered matching banks.
Preserve order, answer keys, explicit layouts, named Word styles, and comparison scale.
Use US Letter for exam drafts and visual review. Instructors make editorial decisions about distractors.

## File scope

| Area | Responsibility |
| --- | --- |
| Shared layout and measurement | Measure printed answer components and select rows against the configured page and tabs. |
| DOCX choice renderer | Place each answer once, using the selected grid and the dimensions used for measurement. |
| Choice formatting guide and tests | Explain the rule and protect mixed-length answers and captioned images. |

## Milestones

| M | Title | Summary | Goal |
| --- | --- | --- | --- |
| 1 | Capture | Keep a fixed YAML, its images and a rendered example of the waste. Compare the printed extents with the next tab and the margin. | Identify whether measurement or row selection accounts for the gap. |
| 2 | Place | Fit consecutive groups of one to five. Minimize rows, prefer the previous fitting grid on ties, then prefer fuller earlier rows. | Use the space without changing artwork size or deleting answers. |
| 3 | Verify | Compare the same items before and after on US Letter. Inspect the exported PDF for label order, clearance and caption alignment. | Keep a focused regression for each distinct failure mechanism. |

*Plan created with `vosslab-skills:medium-plan-drafter`.*
