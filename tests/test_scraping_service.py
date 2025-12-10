from app.services.scraping_service import ScrapingService


def test_fetch_trials_for_disease_returns_list_of_dicts():
    service = ScrapingService()
    trials = service.fetch_trials_for_disease("Cystic Fibrosis")

    # Should return a list
    assert isinstance(trials, list)

    # Should not be empty in normal conditions
    assert len(trials) >= 1

    # First item structure
    first = trials[0]
    assert isinstance(first, dict)

    # Expected keys in each trial
    expected_keys = {"title", "identifier", "condition", "status", "phase"}
    for key in expected_keys:
        assert key in first
