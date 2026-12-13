# Behavioral coverage

Run `python3 evals/matrix.py` from the checkout. The JSON maps case IDs and selected substeps to four independent axes and lists uncovered value pairs for each pair of axes. A case describes its principal task. A separate row names a step when its context changes. Pilot arms share a scenario. Counts describe the design of the suite, independent of whether the tasks ran or passed.

| Axis | Interpretation |
| --- | --- |
| Experience | Requested depth in this discipline. Use guided for explicit teaching, specialist for a technical contract, intermediate for a bounded explanation building on stated knowledge and unknown when unspecified. |
| Stage | The situation being simulated, from an idea through a maintained release. A small fixture can represent a maintenance problem. |
| Discipline | The primary responsibility under evaluation. Other disciplines may contribute. |
| Intent | The action authorized by the prompt. An unresolved choice can require a question even when implementation was requested. |

Select a missing pair with high consequences, then hold the other dimensions constant where practical. For example, compare planning and implementation with the same game and goal. Check file preservation in the planning arm and behavior in the implementation arm. Include counterexamples such as technical work on a blank project and guided help in production. Add the executable case and its row together. Run the matrix inventory test and the live case. Keep unsupported combinations visible. An empty gap list would still leave higher-order interactions and real user experience unproven.
