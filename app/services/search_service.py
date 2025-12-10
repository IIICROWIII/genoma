from typing import List

from app.db.models import Gene, Disease, Drug
from app.repositories.gene_repo import GeneRepository
from app.repositories.disease_repo import DiseaseRepository
from app.repositories.drug_repo import DrugRepository

from typing import List

from app.db.models import Gene, Disease, Drug


class SearchService:
    def search_gene(self, query: str) -> List[Gene]:
        return list(Gene.objects(name__icontains=query))

    def search_disease(self, query: str) -> List[Disease]:
        return list(Disease.objects(name__icontains=query))

    def search_drug(self, query: str) -> List[Drug]:
        return list(Drug.objects(name__icontains=query))
