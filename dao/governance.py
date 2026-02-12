"""DAO governance simulation — voting and intervention."""

from dataclasses import dataclass, field
from datetime import datetime


@dataclass
class Proposal:
    id: int
    title: str
    description: str
    proposer: str
    votes_for: int = 0
    votes_against: int = 0
    status: str = "active"  # active, passed, rejected
    created_at: str = ""
    action: str = ""  # "change_strategy", "replace_agent", "adjust_risk", "emergency_stop"

    def __post_init__(self):
        if not self.created_at:
            self.created_at = datetime.now().strftime("%H:%M:%S")

    @property
    def total_votes(self):
        return self.votes_for + self.votes_against

    @property
    def approval_pct(self):
        return (self.votes_for / self.total_votes * 100) if self.total_votes > 0 else 0


@dataclass
class DAOGovernance:
    total_tokens: int = 1000
    quorum_pct: float = 30.0  # 30% of tokens must vote
    approval_threshold: float = 60.0  # 60% approval to pass
    proposals: list = field(default_factory=list)
    intervention_active: bool = False
    intervention_reason: str = ""
    performance_threshold: float = -10.0  # trigger intervention at -10% PnL

    def create_proposal(self, title: str, description: str,
                        proposer: str = "DAO Member", action: str = "") -> Proposal:
        proposal = Proposal(
            id=len(self.proposals) + 1,
            title=title,
            description=description,
            proposer=proposer,
            action=action,
        )
        self.proposals.append(proposal)
        return proposal

    def vote(self, proposal_id: int, vote_for: bool, token_weight: int = 1):
        for p in self.proposals:
            if p.id == proposal_id and p.status == "active":
                if vote_for:
                    p.votes_for += token_weight
                else:
                    p.votes_against += token_weight
                self._check_resolution(p)
                return True
        return False

    def _check_resolution(self, proposal: Proposal):
        quorum_met = (proposal.total_votes / self.total_tokens * 100) >= self.quorum_pct
        if quorum_met:
            if proposal.approval_pct >= self.approval_threshold:
                proposal.status = "passed"
            elif (100 - proposal.approval_pct) >= self.approval_threshold:
                proposal.status = "rejected"

    def check_intervention(self, portfolio_pnl_pct: float) -> bool:
        """Check if DAO should auto-intervene based on performance."""
        if portfolio_pnl_pct < self.performance_threshold and not self.intervention_active:
            self.intervention_active = True
            self.intervention_reason = (
                f"Portfolio PnL ({portfolio_pnl_pct:.1f}%) breached "
                f"threshold ({self.performance_threshold:.1f}%)"
            )
            self.create_proposal(
                title="Emergency: Review Fund Strategy",
                description=f"Automatic proposal triggered — {self.intervention_reason}",
                proposer="AutoHedge System",
                action="emergency_review",
            )
            return True
        return False

    def get_active_proposals(self) -> list[Proposal]:
        return [p for p in self.proposals if p.status == "active"]

    def get_all_proposals(self) -> list[dict]:
        return [
            {
                "id": p.id,
                "title": p.title,
                "description": p.description,
                "proposer": p.proposer,
                "votes_for": p.votes_for,
                "votes_against": p.votes_against,
                "total_votes": p.total_votes,
                "approval_pct": round(p.approval_pct, 1),
                "status": p.status,
                "created_at": p.created_at,
                "action": p.action,
            }
            for p in self.proposals
        ]

    def reset(self):
        self.proposals = []
        self.intervention_active = False
        self.intervention_reason = ""
