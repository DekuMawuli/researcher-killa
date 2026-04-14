from app.services.adapters.base import RawCandidate


class SeedAdapter:
    name = "seed_static"
    trust_score = 0.95

    def fetch(self) -> list[RawCandidate]:
        # Starter seed set with official URLs for immediate usefulness.
        return [
            RawCandidate(
                source_name="AAMAS",
                source_url="https://aamas2026.github.io/calls/",
                title="AAMAS 2026 Call for Papers",
                official_url_hint="https://aamas2026.github.io/calls/",
                trust_score=0.98,
                content=(
                    "International Conference on Autonomous Agents and Multiagent Systems. "
                    "Topics include multi-agent systems, human-agent interaction, tool use, planning. "
                    "Submission deadline: 2025-10-15. Event dates: 2026-05-25 to 2026-05-29."
                ),
            ),
            RawCandidate(
                source_name="NeurIPS Workshops",
                source_url="https://neurips.cc/Conferences/2026/CallForWorkshops",
                title="NeurIPS 2026 Workshop Call",
                official_url_hint="https://neurips.cc/Conferences/2026/CallForWorkshops",
                trust_score=0.97,
                content=(
                    "Workshop proposals for NeurIPS 2026 including agentic AI, LLM agents, "
                    "autonomous systems and human-AI collaboration tracks. "
                    "Deadline: 2026-04-30."
                ),
            ),
            RawCandidate(
                source_name="HRI",
                source_url="https://humanrobotinteraction.org/2026/",
                title="ACM/IEEE HRI 2026",
                official_url_hint="https://humanrobotinteraction.org/2026/",
                trust_score=0.96,
                content=(
                    "ACM/IEEE International Conference on Human-Robot Interaction with tracks on "
                    "human-agent teaming, interaction design and collaborative autonomy. "
                    "CFP deadline: 2025-09-20. Event date: 2026-03-10 to 2026-03-13."
                ),
            ),
        ]
