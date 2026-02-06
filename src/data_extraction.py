from src.pipeline.base import PipelineStep
from src.base.detail_extraction import run_pipeline, load_names
import yaml

class DetailExtractionStep(PipelineStep):
    def __init__(self, config_path: str, name_json: str, text_col: str):
        self.cfg = yaml.safe_load(open(config_path))
        self.name_list = load_names(name_json)
        self.text_col = text_col

    def run(self, df, context):
        df = run_pipeline(
            df=df,
            text_col=self.text_col,
            cfg=self.cfg,
            name_list=self.name_list
        )

        context["review_rows"] = (df["row_status"] == "REVIEW").sum()
        return df
