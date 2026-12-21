# GenLayer DAO Proposal Reviewer

Original GenLayer Intelligent Contract by Veldo (@veldoprtm on X, veldopratama on the GenLayer Portal).

## What it does
`dao_proposal_reviewer.py` is a reusable governance primitive. A DAO submits a proposal (title, summary, requested budget in USD, evidence URLs) with `submit_proposal()`. Anyone can then call `review(proposal_id)`: the contract fetches up to 3 evidence pages, asks an LLM to evaluate clarity, feasibility, budget proportionality, and risk, and validators agree through GenLayer's Equivalence Principle (`prompt_comparative`: same recommendation, each score within 15 points, wording may differ).

Stored review is constrained JSON: `recommendation` (APPROVE / REVISE / REJECT), `impact_score`, `risk_score`, `budget_score` (0-100), one-sentence `rationale`, and `conditions`.

## Why this design
- Advisory only: never holds or moves funds, so a DAO can safely gate a multisig or vote on the review.
- Bounded cost: at most 5 evidence URLs stored, 3 fetched, 4,000 characters each.
- Input validation: empty title/summary and non-positive budgets rejected; unknown proposal IDs revert.
- Composable: `get_proposal()`, `get_review()`, `proposal_count()` for other contracts and UIs.

## Use cases
Grant committees, DAO treasury reviews, hackathon pre-screening, public-goods funding.

## Roadmap
Milestone follow-up reviews, reviewer reputation weighting, simple web UI.

Feedback welcome.
