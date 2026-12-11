---
name: write-requirements
description: "Researches, writes and reviews a feature's requirements document, every requirement sourced and testable. Use when a settled feature needs requirements no approved document holds."
---

# write-requirements

The input is a settled feature: what it is for, who relies on it, and its terms.

1. **Research.** Follow [requirements-research.md](references/requirements-research.md).
2. **Settle the choices.** Run `/grilling` with the choices as its first round, each with its
   options, what each source says, and a recommendation. Record each answer, with its reason and
   date, where the project keeps decisions. Done when no choice is open.
3. **Write.** Follow [requirements-writing.md](references/requirements-writing.md), into the
   [requirements document format](references/requirements-document.md).
4. **Review.** Follow [requirements-review.md](references/requirements-review.md).
5. **Approve.** The owner approves the document; record their role and the date in its Approval
   section. The approved document is the baseline: a later change runs these same steps for the
   requirements it touches, and is approved again.[^baseline] Done when the Approval section is
   filled.

[^baseline]: NASA SP-2016-6105 Rev 2, 4.2.1.2.6: once "agreement has been gained by the customer
    and key stakeholders, they are baselined and placed under configuration control."
    IEEE, *SWEBOK Guide* v4.0a (2024), 6.2: "Change control is central to managing requirements."
