import pandas as pd
from pathlib import Path

# The original CSV file
input_file = Path(
    r"netflix_titles.csv"
)

# The cleaned CSV and summary will be saved in the same folder
output_file = input_file.with_name("netflix_titles_cleaned.csv")
summary_file = input_file.with_name("cleaning_summary.txt")

# Read the original CSV
df = pd.read_csv(input_file)

original_rows = len(df)

# Clean the column names:
# remove extra spaces, make lowercase, and replace spaces with underscores
df.columns = (
    df.columns
    .str.strip()
    .str.lower()
    .str.replace(r"\s+", "_", regex=True)
)

# Remove leading and trailing spaces from text values
text_columns = df.select_dtypes(include="object").columns
df[text_columns] = df[text_columns].apply(lambda column: column.str.strip())

# Find and remove exact duplicate rows
duplicates_removed = int(df.duplicated().sum())
df = df.drop_duplicates()

# In a few rows, a movie duration such as "74 min" appears in the rating column.
# Move it to duration if duration is blank or marked "Unknown".
duration_is_missing = df["duration"].isna() | df["duration"].eq("Unknown")
duration_in_rating = df["rating"].str.fullmatch(r"\d+\s+min", na=False)
fix_rows = duration_is_missing & duration_in_rating

duration_values_moved = int(fix_rows.sum())

df.loc[fix_rows, "duration"] = df.loc[fix_rows, "rating"]
df.loc[fix_rows, "rating"] = pd.NA

# Fill missing descriptive or category values with "Unknown"
columns_to_fill = [
    "director",
    "cast",
    "country",
    "rating",
    "duration",
]

missing_filled = {}

for column in columns_to_fill:
    missing_filled[column] = int(df[column].isna().sum())
    df[column] = df[column].fillna("Unknown")

# Convert date_added into actual dates.
# Blank dates stay blank (as NaT) rather than being assigned an invented date.
df["date_added"] = pd.to_datetime(
    df["date_added"],
    format="%B %d, %Y",
    errors="coerce"
)

# Make sure release_year is stored as a number.
df["release_year"] = pd.to_numeric(
    df["release_year"],
    errors="coerce"
).astype("Int64")

# Save the cleaned CSV.
# Dates in the CSV will use the consistent YYYY-MM-DD format.
df.to_csv(output_file, index=False, date_format="%Y-%m-%d")

# Create a short summary of the changes
summary_lines = [
    "Netflix dataset cleaning summary",
    "",
    f"Rows in original file: {original_rows}",
    f"Rows in cleaned file: {len(df)}",
    f"Exact duplicate rows removed: {duplicates_removed}",
    f"Duration values moved out of rating: {duration_values_moved}",
    "",
    "Missing values replaced with 'Unknown':",
]

for column, count in missing_filled.items():
    summary_lines.append(f"- {column}: {count}")

summary_lines.extend([
    "",
    f"Missing date_added values kept blank: {int(df['date_added'].isna().sum())}",
    "",
    "Data types after cleaning:",
    df.dtypes.to_string(),
])

summary_file.write_text("\n".join(summary_lines), encoding="utf-8")

# Show the output locations and a preview
print("Cleaning complete.")
print(f"Cleaned CSV: {output_file}")
print(f"Summary:     {summary_file}")
print()
print(df.head())