# src/ledger_cleaner.py
from src.pipeline.base import PipelineStep

class LedgerCleaningStep(PipelineStep):
    def run(self, file_path: str, context):
        from pathlib import Path
        from src.base.ledger_cleaning import (
            read_raw_excel,
            clean_raw_rows,
            extract_header_and_data,
            standardize_columns,
            cast_and_enrich_columns,
            validate_and_select_columns
        )

        raw = read_raw_excel(file_path)
        raw = clean_raw_rows(raw)
        df = extract_header_and_data(raw)
        df = standardize_columns(df)

    
        df = cast_and_enrich_columns(df, context["source"])

        df = validate_and_select_columns(df)
        return df
