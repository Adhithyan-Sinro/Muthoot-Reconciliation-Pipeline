from pathlib import Path
import logging
from src.writer import DataWriter

class BatchPipelineRunner:
    def __init__(self, pipeline):
        self.pipeline = pipeline
        self.logger = logging.getLogger("batch_pipeline")

    def run_folder(
        self,
        folder_path,
        output_dir,
        file_extension=".xls",
        output_formats=["csv"] 
    ):
        folder_path = Path(folder_path)
        output_dir = Path(output_dir)

        writer = DataWriter(output_dir)

        outputs = []
        failures = []

        for file in folder_path.iterdir():
            if not file.is_file() or file.suffix.lower() != file_extension:
                continue

            try:
                source_name = file.stem.replace(" ", "_")

                context = {
                    "source": source_name
                }

                self.logger.info(f"Processing {file.name}")

                df = self.pipeline.run(str(file), context=context)  

                base_name = source_name

                for fmt in output_formats:
                    out_path = writer.write(
                        df=df,
                        base_name=base_name,
                        fmt=fmt
                    )
                    outputs.append(out_path)

            except Exception as e:
                self.logger.error(f"Failed {file.name}", exc_info=True)
                failures.append({
                    "file": file.name,
                    "error": str(e)
                })

        return outputs, failures
