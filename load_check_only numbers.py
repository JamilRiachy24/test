import pandas as pd
import re

def extract_digits(text):
    """Extract only digits from a string and remove leading zeros."""
    digits_only = re.sub(r'\D', '', str(text))
    return str(int(digits_only)) if digits_only else ''

def match_numeric_ids(file1, file2, column_name_1='Ineight Custom ID', column_name_2='Custom ID',
                      export_to_csv=False, output_file='numeric_id_matches.csv'):

    # Load data
    df1 = pd.read_csv(file1, encoding='latin1', low_memory=False)
    df2 = pd.read_csv(file2, encoding='latin1', low_memory=False)

    print('Before NAN drop:', len(df1), len(df2))

    # Extract numeric-only IDs
    df1['NumericID1'] = df1[column_name_1].apply(extract_digits)
    df2['NumericID2'] = df2[column_name_2].apply(extract_digits)


    # Remove empty numeric values
    df1 = df1[df1['NumericID1'] != '']
    df2 = df2[df2['NumericID2'] != '']

    print('After drop:', len(df1), len(df2))

    # Build a lookup for fast matching
    id_map = df2.set_index('NumericID2')
    i = 0
    matches = []
    for _, row in df1.iterrows():
        num_id = row['NumericID1']
        if num_id in id_map.index:
            match_row = id_map.loc[num_id]
            matches.append({
                'File1_Original': row[column_name_1],
                'File2_Match': match_row[column_name_2],
                'Numeric_ID': num_id
            })
        i = i + 1
        if (i + 1) % 1000 == 0:
            print(f"Checked {i + 1} entries — Matches found so far: {len(matches)}")

    print(f"Total exact numeric matches found: {len(matches)}")

    # Optional: export to CSV
    if export_to_csv:
        pd.DataFrame(matches).to_csv(output_file, index=False)
        print(f"Matches exported to: {output_file}")

    return matches

# -------------------------
# Example usage
# -------------------------
if __name__ == "__main__":
    matches = match_numeric_ids(
        file1='WIR MASTER LOG.csv',
        file2='event_excel_ineight.csv',
        column_name_1='Ineight Custom ID',
        column_name_2='Custom ID',
        export_to_csv=True
    )

    # Print first few matches
    for match in matches[:5]:
        print(f"{match['File1_Original']} <--> {match['File2_Match']} (Numeric ID: {match['Numeric_ID']})")
