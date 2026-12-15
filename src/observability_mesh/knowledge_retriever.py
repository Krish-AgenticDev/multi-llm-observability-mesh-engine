"""Deterministic keyword-density passage retriever over the enterprise AI production manual."""

from pathlib import Path
import re

DEFAULT_MANUAL_PATH = (
    Path(__file__).resolve().parent.parent.parent
    / "knowledge_base"
    / "enterprise_ai_architecture_manual.txt"
)


class CorpusSectionRetriever:
    """Scores local knowledge-manual paragraphs by token overlap without external vector DB overhead."""

    def __init__(self, manual_path: Path = DEFAULT_MANUAL_PATH) -> None:
        self._manual_path = manual_path

    def read_full_manual(self) -> str:
        """Read UTF-8 manual text from disk cleanly."""
        return self._manual_path.read_text(encoding="utf-8")

    def retrieve_matching_sections(self, refined_query: str, max_sections: int = 3) -> list[str]:
        """Rank candidate paragraphs by unique keyword hits and return up to `max_sections` blocks."""
        corpus_text = self.read_full_manual()
        candidate_blocks = [
            block.strip()
            for block in corpus_text.split("\n\n")
            if len(block.strip()) > 80
        ]
        query_terms = set(re.findall(r"\b\w{4,}\b", refined_query.lower()))

        def _overlap_score(paragraph: str) -> int:
            normalized = paragraph.lower()
            return sum(1 for term in query_terms if term in normalized)

        ordered = sorted(candidate_blocks, key=_overlap_score, reverse=True)
        return ordered[:max_sections]
