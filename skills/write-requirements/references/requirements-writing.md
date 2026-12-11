# Writing rules

## The requirement sentence

1. The product is the subject, followed by "shall" and an action.[^shall] A duty on a person stays
   only where it constrains the product's data or a design choice, and its rationale says
   which.[^ops]
2. One EARS pattern:[^ears]
   - Ubiquitous: "The {product} shall {response}."
   - Event: "When {trigger}, the {product} shall {response}."
   - State: "While {state}, the {product} shall {response}."
   - Unwanted behaviour: "If {trigger}, then the {product} shall {response}."
   - Optional feature: "Where {feature is included}, the {product} shall {response}."
   - Complex: those keywords combined in that order, as in "While {state}, when {trigger}, the
     {product} shall {response}."
3. Each word on NASA's vague-word list is replaced by a precise one.[^vague]

## All text

4. Each concept uses the project glossary's term. A new term gets a definition that can replace it
   in a sentence.[^terms]
5. Timeless wording, with changes kept in the version history.[^timeless]
6. People named by their role.

[^shall]: NASA SP-2016-6105 Rev 2, Appendix C.1: "Shall = requirement". C.3: "stated positively
    (as opposed to negatively, i.e., “shall not”)".
    <https://www.nasa.gov/reference/appendix-c-how-to-write-a-good-requirement/>
[^ops]: NASA Appendix C.2: "Sentences like “The operator shall…” are almost always operational
    statements not requirements."
[^ears]: Mavin et al., "Easy Approach to Requirements Syntax (EARS)", IEEE RE 2009, DOI
    10.1109/RE.2009.9. <https://alistairmavin.com/ears/>
[^vague]: NASA Appendix C.4: free of "indefinite pronouns (this, these)", of "“as appropriate,”
    “etc.,” “and/or,” “but not limited to”", and of "unverifiable terms (e.g., flexible, easy,
    sufficient, safe, ad hoc, adequate, accommodate, user-friendly, usable, when required, if
    required, appropriate, fast, portable, light-weight, small, large, maximize, minimize,
    sufficient, robust, quickly, easily, clearly, other “ly” words, other “ize” words)".
[^terms]: NASA Appendix C.4: "Is the terminology consistent with the user and sponsor's
    terminology? With the project glossary?" ISO/IEC Directives, Part 2 (2021), 16.5.6: a
    definition "shall be written in such a form that it can replace the term in its context".
[^timeless]: Google developer documentation style guide: "Words like now, new, and currently can
    render such documentation inaccurate, outdated, or unmeaningful."
    <https://developers.google.com/style/timeless-documentation>
