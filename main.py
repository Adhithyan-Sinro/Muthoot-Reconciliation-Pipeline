from src.pipeline.batch_runner import BatchPipelineRunner
from src.pipeline.runner import PipelineRunner
from src.ledger_cleaner import LedgerCleaningStep
from src.data_extraction import DetailExtractionStep
from src.pipeline.select_cols import ColumnSelectionStep
from src.config.column_map import FINAL_COLUMNS
from src.config.path_config import raw_dir_ledger, clean_dir_ledger


pipeline = PipelineRunner([
    LedgerCleaningStep(),
    DetailExtractionStep(
        config_path="src/config/anchors.yaml",
        name_json="customer_names.json",
        text_col="particulars"
    ),
    ColumnSelectionStep(
        required_columns= FINAL_COLUMNS,
        strict=False
    )
])



batch = BatchPipelineRunner(pipeline)

outputs, failures = batch.run_folder(
    folder_path=raw_dir_ledger,
    output_dir=clean_dir_ledger,
    file_extension=".xls",
    output_formats=["csv"]
)


print("Generated files:")
for f in outputs:
    print(f)

if failures:
    print("\nFailures:")
    for f in failures:
        print(f)
