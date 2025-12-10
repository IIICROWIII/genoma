from typing import List
from app.db.models import Gene


class GeneRepository:
    """Repository for Gene model."""

    def search(self, query: str) -> List[Gene]:
        """
        Search genes by name (case-insensitive, substring).
        Used by tests/test_repositories.py.
        """
        q = (query or "").strip()
        if not q:
            return []
        return list(Gene.objects(name__icontains=q))
