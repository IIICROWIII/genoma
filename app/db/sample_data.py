from app.db.models import Gene, Disease, Drug


def seed_sample_data() -> None:
    """
    Insert sample data into the database if it is empty.
    This function is safe to call multiple times.
    """
    if Gene.objects.count() > 0:
        print("[DB] Sample data already present, skipping seeding.")
        return

    print("[DB] Seeding sample data...")

    brca1 = Gene(
        name="BRCA1",
        full_name="Breast cancer type 1 susceptibility protein",
        description="Gene associated with breast and ovarian cancer.",
        chromosome="17q21.31",
    ).save()

    cftr = Gene(
        name="CFTR",
        full_name="Cystic fibrosis transmembrane conductance regulator",
        description="Gene mutated in cystic fibrosis.",
        chromosome="7q31.2",
    ).save()

    Disease(
        name="Cystic Fibrosis",
        description="A genetic disorder affecting lungs and digestive system.",
        omim_id="219700",
        genes=[cftr],
    ).save()

    Disease(
        name="BRCA1-related breast cancer",
        description="Cancer risk caused by mutations in BRCA1 gene.",
        omim_id="113705",
        genes=[brca1],
    ).save()

    Drug(
        name="Ivacaftor",
        description="Drug used for treating Cystic Fibrosis.",
        indication="Cystic Fibrosis",
    ).save()

    Drug(
        name="Olaparib",
        description="Drug targeting BRCA1/BR2 mutation-positive cancers.",
        indication="Breast cancer",
    ).save()

    print("[DB] Sample data inserted.")
