from pathlib import Path

class DataWriter:
    def __init__(self, output_dir: str):
        self.output_dir = Path(output_dir)
        self.output_dir.mkdir(parents=True, exist_ok=True)

    def write(
        self,
        df,
        base_name: str,
        fmt: str = "csv"
    ) -> Path:
        fmt = fmt.lower()

        if fmt == "parquet":
            file_path = self.output_dir / f"{base_name}.parquet"
            df.to_parquet(file_path, index=False)

        elif fmt == "csv":
            file_path = self.output_dir / f"{base_name}.csv"
            df.to_csv(file_path, index=False)

        else:
            raise ValueError(f"Unsupported format: {fmt}")

        return file_path
