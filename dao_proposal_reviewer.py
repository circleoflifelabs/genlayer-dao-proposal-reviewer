# { "Depends": "py-genlayer:test" }
"""DaoProposalReviewer - original GenLayer Intelligent Contract by Veldo (@veldoprtm).
A reusable governance primitive: a DAO submits a proposal (title, summary, requested budget, evidence URLs) and validators reach consensus on an AI review - recommendation, impact/risk/budget scores, and conditions - using the Equivalence Principle. Advisory only; it never moves funds.
"""
import genlayer as gl
import json

class DaoProposalReviewer(gl.Contract):
    proposals: TreeMap[u256, str]
    reviews: TreeMap[u256, str]
    next_id: u256
    def __init__(self):
        self.next_id = u256(1)
    @gl.public.write
    def submit_proposal(self, title: str, summary: str, budget_usd: u256, evidence_urls: str) -> u256:
        if not title.strip() or not summary.strip():
            raise Exception("title and summary are required")
        if int(budget_usd) <= 0:
            raise Exception("budget_usd must be positive")
        proposal_id = self.next_id
        self.proposals[proposal_id] = json.dumps({"title": title, "summary": summary, "budget_usd": int(budget_usd), "evidence": [u.strip() for u in evidence_urls.split(",") if u.strip()][:5], "author": str(gl.message.sender_address)})
        self.next_id = u256(int(proposal_id) + 1)
        return proposal_id
    @gl.public.write
    def review(self, proposal_id: u256) -> str:
        if proposal_id not in self.proposals:
            raise Exception("unknown proposal_id")
        proposal = json.loads(self.proposals[proposal_id])
        def judge() -> str:
            evidence = ""
            for url in proposal["evidence"][:3]:
                try:
                    evidence += gl.nondet.web.get(url).body.decode("utf-8")[:4000]
                except Exception:
                    evidence += "[could not fetch " + url + "]"
            task = "You are an impartial DAO governance reviewer. Evaluate clarity, feasibility, budget proportionality, and risk. Title: " + proposal["title"] + " Summary: " + proposal["summary"] + " Budget USD: " + str(proposal["budget_usd"]) + " Evidence: " + evidence + ' Reply ONLY JSON: {"recommendation": "APPROVE"|"REVISE"|"REJECT", "impact_score": 0-100, "risk_score": 0-100, "budget_score": 0-100, "rationale": "one sentence", "conditions": "short list or none"}'
            return gl.nondet.exec_prompt(task)
        result = gl.eq_principle.prompt_comparative(judge, principle="Equivalent if recommendation is the same and each score differs by at most 15 points; wording may differ.")
        self.reviews[proposal_id] = result
        return result
    @gl.public.view
    def get_proposal(self, proposal_id: u256) -> str:
        return self.proposals.get(proposal_id, "")
    @gl.public.view
    def get_review(self, proposal_id: u256) -> str:
        return self.reviews.get(proposal_id, "")
    @gl.public.view
    def proposal_count(self) -> u256:
        return u256(int(self.next_id) - 1)
