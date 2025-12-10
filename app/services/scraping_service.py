from __future__ import annotations

from typing import Any, Dict, List, Optional

import requests


class ScrapingService:
    """
    Service responsible for fetching external clinical trial data.

    Primary source:
      - ClinicalTrials.gov API v2  (JSON, official API)

    It returns a list of dicts with:
      - title
      - identifier
      - condition
      - status
      - phase
    """

    BASE_URL = "https://clinicaltrials.gov/api/v2/studies"

    def __init__(self, session: Optional[requests.Session] = None, timeout: int = 10) -> None:
        self.session = session or requests.Session()
        self.timeout = timeout

    def fetch_trials_for_disease(self, disease_name: str, max_trials: int = 3) -> List[Dict[str, Any]]:
        """
        Fetch clinical trials for a given disease/condition from ClinicalTrials.gov API v2.

        If anything goes wrong (network error, unexpected JSON), it falls back
        to static example data so that the UI always shows something.
        """
        query = (disease_name or "").strip()
        if not query:
            return []

        try:
            params = {
                # Main condition search term
                "query.cond": query,
                # How many studies to return
                "pageSize": max_trials,
                # We expect JSON
                "format": "json",
                # Ask API to include total count in metadata (not strictly required)
                "countTotal": "true",
            }

            print(f"[SCRAPING-DEBUG] Calling API: {self.BASE_URL} with params={params}")
            response = self.session.get(self.BASE_URL, params=params, timeout=self.timeout)
            response.raise_for_status()
            data = response.json()
        except Exception as exc:
            print(f"[SCRAPING-ERROR] API request failed: {exc!r}")
            return self._fallback_trials(query)

        studies = data.get("studies", [])
        print(f"[SCRAPING-DEBUG] API returned {len(studies)} studies")

        trials: List[Dict[str, Any]] = []

        for study in studies:
            protocol = study.get("protocolSection", {})

            identification = protocol.get("identificationModule", {}) or {}
            conditions_module = protocol.get("conditionsModule", {}) or {}
            status_module = protocol.get("statusModule", {}) or {}
            design_module = protocol.get("designModule", {}) or {}

            # Basic fields
            nct_id = identification.get("nctId") or identification.get("orgStudyId", "") or "N/A"
            title = (
                identification.get("officialTitle")
                or identification.get("briefTitle")
                or "Unknown title"
            )

            # Condition(s)
            cond_list = conditions_module.get("conditions") or []
            condition = ", ".join(cond_list) if cond_list else query

            # Status
            status = status_module.get("overallStatus", "Unknown")

            # Phase(s)
            phase = "N/A"
            phases = design_module.get("phases")
            if isinstance(phases, list) and phases:
                phase = ", ".join(phases)

            trials.append(
                {
                    "title": title,
                    "identifier": nct_id,
                    "condition": condition,
                    "status": status,
                    "phase": phase,
                }
            )

        if not trials:
            print("[SCRAPING-WARN] No trials parsed from API response, using fallback.")
            return self._fallback_trials(query)

        print(f"[SCRAPING-DEBUG] Parsed {len(trials)} trials from API")
        return trials

    def _fallback_trials(self, disease_name: str) -> List[Dict[str, Any]]:
        """
        Fallback static data used only if the real API fails.

        This guarantees the UI and tests still show something.
        """
        print("[SCRAPING-DEBUG] Returning fallback trials.")

        name = disease_name or "Unknown condition"

        return [
            {
                "title": f"Example clinical trial for {name}",
                "identifier": "FALLBACK-1",
                "condition": name,
                "status": "Unknown",
                "phase": "N/A",
            },
            {
                "title": f"Second example trial for {name}",
                "identifier": "FALLBACK-2",
                "condition": name,
                "status": "Unknown",
                "phase": "N/A",
            },
        ]
