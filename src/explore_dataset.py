
from pathlib import Path
import pandas as pd

# Locate the dataset
BASE_DIR = Path(__file__).resolve().parents[1]
DATA_DIR = BASE_DIR / "data"

csv_files = list(DATA_DIR.rglob("*.csv"))

if not csv_files:
    raise FileNotFoundError("No CSV dataset found.")

dataset_path = csv_files[0]

# Load the dataset
df = pd.read_csv(dataset_path)

print("\n===== CYBERSENTINEL AI =====")
print("Dataset Exploration Module")

print("\n[1] Dataset file:")
print(dataset_path.name)

print("\n[2] Dataset dimensions:")
print(f"Rows: {df.shape[0]}")
print(f"Columns: {df.shape[1]}")

print("\n[3] Available features:")
print(df.columns.tolist())

print("\n[4] First five records:")
print(df.head())

print("\n[5] Missing values:")
print(df.isnull().sum().sum())

print("\n[6] Duplicate records:")
print(df.duplicated().sum())

print("\n[7] Class distribution:")
print(df["label"].value_counts())

print("\n[8] Class distribution percentage:")
print(df["label"].value_counts(normalize=True) * 100)

print("\nDataset exploration completed.")
