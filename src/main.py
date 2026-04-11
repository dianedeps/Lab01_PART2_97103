from pathlib import Path

from src.ingestion.download_kaggle_dataset import KaggleDatasetDownloader
from src.profiling.raw_data_profiler import RawDataProfiler
from src.ingestion.raw_to_silver_ingestion import RawToSilverIngestion
from src.ingestion.silver_to_gold_loader import SilverToGoldIngestion


def main() -> None:
    project_root = Path(__file__).resolve().parents[1]

    raw_dir = project_root / "data" / "raw"
    silver_dir = project_root / "data" / "silver"
    metadata_dir = project_root / "data" / "silver" / "metadata"
    profiling_output_dir = project_root / "outputs" / "profiling_raw"

    dataset_slug = "mos3santos/quantitativo-de-acidentes-de-trnsito-no-brasil"

    print("Step 1 - Downloading dataset from Kaggle...")
    downloader = KaggleDatasetDownloader(
        dataset_slug=dataset_slug,
        output_dir=str(raw_dir),
    )
    downloader.run()

    print("Step 2 - Profiling raw data...")
    profiler = RawDataProfiler(
        raw_dir=str(raw_dir),
        output_dir=str(profiling_output_dir),
    )
    profiler.run()

    print("Step 3 - Ingesting raw to silver...")
    ingestion = RawToSilverIngestion(
        raw_dir=str(raw_dir),
        silver_dir=str(silver_dir),
        metadata_dir=str(metadata_dir),
    )
    ingestion.run()

    print("Step 4 - Loading silver to gold...")
    loader = SilverToGoldIngestion(silver_dir=str(silver_dir))
    loader.run(truncate_before_load=True)

    print("Pipeline finished successfully.")

if __name__ == "__main__":
    main()
