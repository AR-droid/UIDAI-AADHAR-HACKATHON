
import pandas as pd
import glob
import re

# ---------------- CONFIG ----------------
FOLDER_PATH = "api_data_aadhar_enrolment/*.csv"
OUTPUT_FILE = "clean_enrolmentcsv"

# ---------------- LOAD ----------------
files = glob.glob(FOLDER_PATH)
df = pd.concat([pd.read_csv(f) for f in files], ignore_index=True)

print("Initial shape:", df.shape)

# ---------------- BASIC CLEAN ----------------
df.columns = df.columns.str.lower().str.strip().str.replace(" ", "_")
df = df.drop_duplicates()
df = df.dropna()

print("After basic cleaning:", df.shape)

# ---------------- STATE CLEAN ----------------

df['state'] = df['state'].str.lower().str.strip()

state_map = {
    r"^wb$|west bangal|west bangali|w bengal": "west bengal",
    r"orissa": "odisha",
    r"uttr pradesh|u\.p": "uttar pradesh",
    r"andhra prdesh": "andhra pradesh",
    r"^tn$": "tamil nadu",
    r"^dl$|nct delhi": "delhi"
}

for pattern, correct in state_map.items():
    df['state'] = df['state'].str.replace(pattern, correct, regex=True)

# Remove unwanted symbols
df['state'] = df['state'].str.replace("[^a-z ]", "", regex=True)

# Title case
df['state'] = df['state'].str.title()

print("Unique states:", df['state'].unique())

# ---------------- DATE ----------------
if 'date' in df.columns:
    df['date'] = pd.to_datetime(df['date'], errors='coerce')

# ---------------- NEGATIVE VALUES ----------------
num_cols = df.select_dtypes(include=['int64','float64']).columns
for col in num_cols:
    df = df[df[col] >= 0]

# ---------------- SAVE ----------------
df.to_csv(OUTPUT_FILE, index=False)

print("Final shape:", df.shape)
print("Saved:", OUTPUT_FILE)
