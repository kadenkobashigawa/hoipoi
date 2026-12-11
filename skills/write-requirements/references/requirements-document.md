# Requirements document format

## Template

```md
## Intended use

{What the feature is for and who relies on it, in 1-3 sentences.}

## Risk

**{High | Not high}.** {The reason, from the hazards.}

- {Hazard}: controlled by {XX-n, XX-m}.

## Terms specific to this document

- **{Term}.** {What it is, in words that could replace the term in a sentence.}

## Requirements

### {Topic}

- **{XX-n}.** {One shall-statement.}
  - Verification: {Test | Analysis | Demonstration | Inspection}.
  - Source: {The decision with its date and record, or the clause, quoted where short.}
  - Rationale: {Why: what the source says, in one line, or the grounds for a chosen value.}

## Not covered

- {Research area}: {does not apply, because … | belongs to {feature}}.

## Approval

Not yet approved.
```

## Sections

- **Intended use** states what the feature is for.[^use]
- **Risk** names each hazard and the requirements that control it.[^risk]
- **Terms specific to this document** holds only terms the project's glossary lacks.[^terms]
- **Requirements** are grouped under topic headings.[^group] Each has a unique ID, never reused,[^id]
  one of NASA's four verification methods,[^methods] its source,[^source] and a
  rationale.[^rationale]
- **Not covered** lists each research area with no requirements here, and why.[^scope]
- **Approval** records who approved the document, in what role, and when.[^approval]

[^use]: FDA, *General Principles of Software Validation* (2002), 5.2.2: "the requirements should
    state clearly the intended use of the software." <https://www.fda.gov/media/73141/download>
[^risk]: FDA, *General Principles of Software Validation*, 5.2.2: "Software requirement
    specifications should identify clearly the potential hazards that can result from a software
    failure in the system as well as any safety requirements to be implemented in software." FDA,
    *Computer Software Assurance for Production and Quality Management System Software* (2026),
    V.A(2), gives the rating rule. <https://www.fda.gov/media/188844/download>
[^terms]: IEEE Std 830-1998, 5.1.3: definitions "may be provided by reference to one or more
    appendixes in the SRS or by reference to other documents."
    <https://people.eecs.ku.edu/~hossein/Teaching/Stds/0830.pdf>
[^group]: FDA, *Content of Premarket Submissions for Device Software Functions* (2023), VI.D:
    "the labeling and/or grouping of requirements (such as by modules or units of a function)."
    <https://www.fda.gov/media/153781/download>
[^id]: IEEE Std 830-1998, 4.3.8: "each requirement in the SRS having a unique name or reference
    number." No source read requires that a retired number stay unused; it follows from uniqueness
    across the document's history.
[^methods]: NASA SP-2016-6105 Rev 2, 5.3.1.2, "Methods of Verification": Analysis, "The use of
    mathematical modeling and analytical techniques"; Demonstration, "Showing that the use of an end
    product achieves the individual specified requirement"; Inspection, "The visual examination of
    a realized end product"; Test, "The use of an end product to obtain detailed data needed to
    verify performance".
    <https://www.nasa.gov/wp-content/uploads/2018/09/nasa_systems_engineering_handbook_0.pdf>
[^source]: IEEE Std 830-1998, 4.3.8: each requirement "explicitly referencing its source".
[^rationale]: NASA SP-2016-6105 Rev 2, 4.2.1.2.3: "Rationale for the requirement should also be
    captured to ensure the reason and context of the requirement is understood." Its Rationale box:
    "If there is a clear parent requirement or trade study that explains the reason, then it should
    be referenced."
[^scope]: IEEE Std 830-1998, 5.1.2: "Explain what the software product(s) will, and, if necessary,
    will not do".
[^approval]: FDA, *General Principles of Software Validation*, 5.2.2: "a formal design review is
    recommended to confirm that requirements are fully specified and appropriate before extensive
    software design efforts begin." PIC/S PI 011-3 (2007), 9.3: "Each requirement document should be
    reviewed, authorised and uniquely catalogued." <https://picscheme.org/docview/3444>
