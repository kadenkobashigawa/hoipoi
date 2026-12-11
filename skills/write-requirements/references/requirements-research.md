# Research: the requirements a feature must meet

1. **List the areas.** Take every area from FDA's list of what requirements typically
   specify[^gpsv] and NASA's list of areas a set can overlook.[^nasa] Write each area that applies
   as a question the feature must answer, and each that does not with its reason. Done when every
   area on both lists is one or the other.
2. **Find the hazards.** For each area, ask what a failure could do to a person, to a product the
   software supports, or to a record.[^hazards] Rate the feature's risk from them, by the rule the
   project follows; FDA's is a high risk where a failure "foreseeably compromises
   safety".[^risk] Write each hazard as a question: what requirement controls it? Done when every
   area has its hazards or "none", and the risk has a rating and a reason.
3. **Answer each question from sources.** Send one `/research` agent per area, in parallel. Each
   answers its questions in this order of authority, quotes the sentence each finding rests on, and
   marks UNCONFIRMED what it could not open:[^sources]
   1. **Law and regulation** that apply to the feature, clause by clause. A binding clause becomes
      a requirement as written.
   2. **Standards and guidance** that set a value. Adopt one where the project's rules call for
      it, and name the reason in the rationale.
   3. **Prior art:** what competing products commit to in their published terms, such as service
      agreements and security pages.
   4. **Analysis or measurement** of the product itself, where a value depends on it.[^analysis]

   Done when every question has candidate requirements with sources, or "none apply" with what was
   searched, and every hazard has a candidate control.
4. **Sort each finding.** A finding is **settled** when a binding clause requires it or the sources
   agree on it. It is a **choice** when the sources disagree, leave the value open, or offer
   options. Done when each choice is written for the product owner with its options, what each
   source says, and a recommendation.

[^gpsv]: FDA, *General Principles of Software Validation* (2002), 5.2.2: "Typical software
    requirements specify the following": inputs, outputs, functions, performance, interfaces, "How
    users will interact with the system", "What constitutes an error and how errors should be
    handled", "Required response times", the operating environment, "All ranges, limits, defaults,
    and specific values", and "All safety related requirements". <https://www.fda.gov/media/73141/download>
[^nasa]: NASA SP-2016-6105 Rev 2, Appendix C.4: "Are any requirements missing? For example, have any
    of the following requirements areas been overlooked: functional, performance, interface,
    environment …, training, personnel, operability, safety, security, appearance and physical
    characteristics, and design." Also: "Have all assumptions been explicitly stated?"
    <https://www.nasa.gov/reference/appendix-c-how-to-write-a-good-requirement/>
[^hazards]: FDA, *General Principles of Software Validation*, 5.2.2: "Software requirement
    specifications should identify clearly the potential hazards that can result from a software
    failure in the system as well as any safety requirements to be implemented in software."
[^risk]: FDA, *Computer Software Assurance for Production and Quality Management System Software*
    (2026), V.A(2): a feature poses a high process risk "when its failure to perform as intended may
    result in a quality problem that foreseeably compromises safety".
    <https://www.fda.gov/media/188844/download>
[^sources]: IEEE, *SWEBOK Guide* v4.0a (2024), 2.2: "Requirements can also be elicited from sources
    other than stakeholders. Such sources and techniques include the following", among them
    "competitive benchmarking", "literature search" and "applicable standards and regulations".
    <https://ieeecs-media.computer.org/media/education/swebok/swebok-v4.pdf>
[^analysis]: NASA SP-2016-6105 Rev 2, 4.2.1.2.3: "If there is a clear parent requirement or trade
    study that explains the reason, then it should be referenced."
    <https://www.nasa.gov/wp-content/uploads/2018/09/nasa_systems_engineering_handbook_0.pdf>
