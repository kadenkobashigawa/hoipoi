# Writing the requirements

## Each requirement

1. One duty, one shall-sentence.[^one]
2. The product is the subject.[^shall] A duty on a person stays only where it constrains the
   product's data or a design choice, and its rationale says which.[^ops]
3. One EARS pattern:[^ears]
   - Ubiquitous: "The {product} shall {response}."
   - Event: "When {trigger}, the {product} shall {response}."
   - State: "While {state}, the {product} shall {response}."
   - Unwanted behaviour: "If {trigger}, then the {product} shall {response}."
   - Optional feature: "Where {feature is included}, the {product} shall {response}."
   - Complex: the keywords combined in that order, as in "While {state}, when {trigger}, the
     {product} shall {response}."
4. Every value has a unit and a limit,[^tolerance] and no NASA unverifiable term appears.[^vague]
5. Positive, and what the product does, never how.[^positive]

## The whole document

6. The glossary's term for each concept, the same term every time. A new term is defined by what
   it is.[^terms]
7. Each requirement stated once, cited elsewhere by ID, and in conflict with none.[^once]
8. Present tense, with no record of changes.[^timeless]
9. Roles, never names.[^roles]
10. Plain description, no marketing.[^marketing]

Done when every finding and settled choice is a requirement in the
[requirements document format](requirements-document.md), and every rule above holds for it.

[^one]: NASA SP-2016-6105 Rev 2, 4.2.1.2.3: "a single “shall” per statement." Appendix C.4: "only
    one thought per requirement statement".
    <https://www.nasa.gov/reference/appendix-c-how-to-write-a-good-requirement/>
[^shall]: NASA Appendix C.1: "Shall = requirement". C.2: "A requirement should state “The product
    shall”".
[^ops]: NASA Appendix C.2: "Sentences like “The operator shall…” are almost always operational
    statements not requirements."
[^ears]: Mavin et al., "Easy Approach to Requirements Syntax (EARS)", IEEE RE 2009, DOI
    10.1109/RE.2009.9. <https://alistairmavin.com/ears/>
[^tolerance]: NASA Appendix C.2: "Complete with tolerances for qualitative/performance values".
[^vague]: NASA Appendix C.4: free of "indefinite pronouns (this, these)", of "“as appropriate,”
    “etc.,” “and/or,” “but not limited to”", and of "unverifiable terms (e.g., flexible, easy,
    sufficient, safe, ad hoc, adequate, accommodate, user-friendly, usable, when required, if
    required, appropriate, fast, portable, light-weight, small, large, maximize, minimize,
    sufficient, robust, quickly, easily, clearly, other “ly” words, other “ize” words)".
[^positive]: NASA Appendix C.3: "stated positively (as opposed to negatively, i.e., “shall not”)".
    C.2: "Requirements should state WHAT is needed, NOT HOW to provide it".
[^terms]: NASA Appendix C.4: "Is the terminology consistent with the user and sponsor's
    terminology? With the project glossary?" ISO/IEC Directives, Part 2 (2021), 16.5.6: a
    definition "shall be written in such a form that it can replace the term in its context".
[^once]: IEEE Std 830-1998, 4.3.7: "the same requirement should not appear in more than one place
    in the SRS". <https://people.eecs.ku.edu/~hossein/Teaching/Stds/0830.pdf> FDA, *General
    Principles of Software Validation* (2002), 5.2.2: "There are no internal inconsistencies among
    requirements". <https://www.fda.gov/media/73141/download>
[^timeless]: Google developer documentation style guide: "Words like now, new, and currently can
    render such documentation inaccurate, outdated, or unmeaningful."
    <https://developers.google.com/style/timeless-documentation>
[^roles]: NASA Appendix C.4: "Are requirements free of personnel or task assignments?"
[^marketing]: Microsoft Writing Style Guide: "Avoid business, marketing, and journalistic jargon".
    <https://learn.microsoft.com/en-us/style-guide/word-choice/avoid-jargon>
