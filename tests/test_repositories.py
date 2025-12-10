from app.db.sample_data import seed_sample_data
from app.db.connection import init_db
from app.db.sample_data import seed_sample_data
from app.db.connection import init_db
from app.repositories import GeneRepository, DiseaseRepository, DrugRepository


def setup_module(module):
    """Initialize DB and seed sample data before tests."""
    init_db()
    seed_sample_data()


def test_gene_repository_search():
    repo = GeneRepository()
    results = repo.search("CFTR")

    assert isinstance(results, list)
    assert len(results) > 0

    first = results[0]
    assert hasattr(first, "name")
    assert first.name.lower() == "cftr"


def test_disease_repository_search():
    repo = DiseaseRepository()
    results = repo.search("cystic")

    assert isinstance(results, list)
    assert len(results) > 0

    first = results[0]
    assert hasattr(first, "name")
    assert "cystic" in first.name.lower()


def test_drug_repository_search():
    repo = DrugRepository()
    results = repo.search("ivacaftor")

    assert isinstance(results, list)
    assert len(results) > 0

    first = results[0]
    assert hasattr(first, "name")
    assert "ivacaftor" in first.name.lower()
