from typing import List
from app.db.models import Disease


class DiseaseRepository:
    """Repository for Disease model."""

    def search(self, query: str) -> List[Disease]:
        """
        Search diseases by name (case-insensitive, substring).
        Used by tests/test_repositories.py.
        """
        q = (query or "").strip()
        if not q:
            return []
        return list(Disease.objects(name__icontains=q))
