from pathlib import Path

from db.create_tables import PostgresSchemaCreator
from ingestion.silver_to_gold_loader import SilverToGoldIngestion
from profiling.data_quality_validator import DataQualityValidator


def main() -> None:
    project_root = Path(__file__).resolve().parents[1]

    silver_dir = project_root / "data" / "silver"
    raw_dir = project_root / "data" / "raw"
    gx_output_dir = project_root / "outputs" / "gx"

    dataset_paths = {
        "acidentes": str(raw_dir / "acidentes_dados_abertos_20230613.csv"),
        "localidade": str(raw_dir / "localidade_20230613.csv"),
        "vitimas": str(raw_dir / "vitimas_20230613.csv"),
        "tipo_veiculo": str(raw_dir / "tipoveiculo_20230613.csv"),
    }

    print("Step 1 - Creating PostgreSQL schema...")
    PostgresSchemaCreator().run()

    print("Step 2 - Loading silver to gold...")
    loader = SilverToGoldIngestion(silver_dir=str(silver_dir))
    loader.run(truncate_before_load=True)

    print("Step 3 - Running Great Expectations validations...")
    validator = DataQualityValidator(
        dataset_paths=dataset_paths,
        project_root=str(project_root),
        output_dir=str(gx_output_dir),
    )
    validator.run()

    print("Pipeline finished successfully.")


if __name__ == "__main__":
    main()