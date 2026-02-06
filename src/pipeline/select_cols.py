from src.pipeline.base import PipelineStep

class ColumnSelectionStep(PipelineStep):
    def __init__(self, required_columns: list, strict: bool = False):
        self.required_columns = required_columns
        self.strict = strict

    def run(self, df, context):
        available = set(df.columns)
        required = set(self.required_columns)

        missing = required - available
        if missing and self.strict:
            raise ValueError(f"Missing required columns: {missing}")

        # Select only columns that exist
        final_cols = [c for c in self.required_columns if c in df.columns]

        return df[final_cols]
