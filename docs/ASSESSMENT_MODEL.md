# Assessment model

The engine produces a deterministic evidence-strength score for triage. It is not a truth probability, fact-checking verdict, or substitute for editorial judgment.

## Inputs
- Tier 1–5: reviewer-assigned source class; tier 1 has the strongest base score.
- Confidence 0–100: reviewer-entered confidence that this evidence item is relevant to the claim.
- Primary source: a primary source receives a small positive adjustment.
- Anonymous source: anonymous attribution receives a negative adjustment.
- Independence group: URLs from one publisher, wire service, press release, or repost chain should share a group identifier.
- Stance: supports, contradicts, or mentions.

## Calculation
For each independent group and stance, only the evidence item with the highest confidence is retained. A source's adjusted strength is its tier base score multiplied by confidence, plus the primary-source adjustment and minus the anonymity adjustment. Supporting groups are averaged; independent corroboration adds up to 15 points. Contradicting groups reduce the score and force human review.

## Important limits
- The engine does not infer stance from article text.
- It does not automatically verify whether an excerpt is authentic.
- It does not equate source reputation with correctness.
- It does not treat silence or missing coverage as disproof.
- Independence groups are currently supplied by the user or integrator.
- Scores are for prioritization and auditability, not calibrated probabilities.

All assessments should be reviewed by a human before publication or consequential use.