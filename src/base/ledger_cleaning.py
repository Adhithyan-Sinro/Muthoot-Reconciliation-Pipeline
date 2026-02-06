import pandas as pd
import numpy as np


REQUIRED_COLUMNS = [
    "txn._date",
    "cheque_no.",
    "particulars",
    "credit_amount",
    "debit_amount",
    "source",
]

def read_raw_excel(file_path: str) -> pd.DataFrame:
    """
    Read raw ledger excel file with no headers.
    """
    return pd.read_excel(file_path, header=None, dtype=str)

def clean_raw_rows(raw: pd.DataFrame) -> pd.DataFrame:
    """
    Remove empty rows and summary rows (total / opening).
    Forward fill remaining values.
    """
    raw = raw.dropna(how="all")

    pattern = "total|opening|balance as on"
    raw = raw[~raw.apply(lambda x: x.astype(str).str.contains(pattern, case=False).any(), axis=1)]

    raw = raw.reset_index(drop=True)
    # raw = raw.ffill(axis=0)

    return raw

def extract_header_and_data(raw: pd.DataFrame) -> pd.DataFrame:
    """
    Detect header row dynamically and create dataframe.
    """
    header_row_idx = raw[
        raw.apply(lambda r: r.astype(str).str.contains("date", case=False).any(), axis=1)
    ].index[0]

    df = raw.iloc[header_row_idx + 1:].copy()
    df.columns = raw.iloc[header_row_idx]

    df = df.reset_index(drop=True)
    return df

def standardize_columns(df: pd.DataFrame) -> pd.DataFrame:
    """
    Standardize column names to required format.
    """

    df = df.replace(r"^\s*$", np.nan, regex=True)
    df = df.dropna(axis=1, how='all')
    
    df.columns = (
        df.columns.str.strip()
        .str.lower()
        .str.replace(' ', '_')
    )

    df = df.iloc[:, ~df.columns.duplicated(keep="last")]
    df = df.drop(columns=['particulars'], errors='ignore')

    new_name_mapping = {
        'date': 'txn._date',
        'chq._no.': 'cheque_no.',
        'debit': 'debit_amount',
        'credit': 'credit_amount'
    }
    df.columns = [
        "particulars" if pd.isna(col) else col 
        for col in df.columns
    ]
    df['particulars'] = df['particulars'].str.upper()

    df.rename(columns=new_name_mapping, inplace=True)
    return df

def cast_and_enrich_columns(df: pd.DataFrame, source_name: str) -> pd.DataFrame:
    """
    Type casting and business transformations.
    """
    # Date
    df["txn._date"] = pd.to_datetime(df["txn._date"], errors="coerce")

    # Amounts
    for col in ["credit_amount", "debit_amount"]:
        df[col] = pd.to_numeric(
            df[col].str.replace(",", ""),
            errors="coerce"
        ).fillna(0)

    df["source"] = source_name

    return df

def validate_and_select_columns(df: pd.DataFrame) -> pd.DataFrame:
    """
    Ensure only required columns are present.
    """
    available_columns = [c for c in REQUIRED_COLUMNS if c in df.columns]
    df = df[available_columns]
    missing = set(REQUIRED_COLUMNS) - set(df.columns)
    if missing:
        raise ValueError(f"Missing required columns: {missing}")
    
    return df

def transform_ledger(file_path: str, source_name: str) -> pd.DataFrame:
    """
    Full transformation pipeline for ledger data.
    """
    raw = read_raw_excel(file_path)
    cleaned_raw = clean_raw_rows(raw)
    df = extract_header_and_data(cleaned_raw)
    df = standardize_columns(df)
    df = cast_and_enrich_columns(df, source_name)
    df = validate_and_select_columns(df)

    return df

if __name__ == "__main__":
    # Example usage
    file_path = "path_to_ledger_file.xlsx"
    source_name = "LedgerSource"
    transformed_df = transform_ledger(file_path, source_name)
    print(transformed_df.head())