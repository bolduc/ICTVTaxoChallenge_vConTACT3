#!/usr/bin/env python
from pathlib import Path
import pandas as pd

pd.set_option("display.max_rows", 100)
pd.set_option("display.max_columns", 10)
pd.set_option("display.width", 1000)

root_dir = Path(__file__).parent

v3_result_fp = root_dir / 'ICTVTaxoChallenge_rerun_v2/exports/final_assignments.csv.bz2'
v3_result_df = pd.read_csv(v3_result_fp, header=0, index_col=0, compression='bz2')

# Drop references
v3_result_df = v3_result_df[v3_result_df['Reference'] == False]

# Rename columns prior to unification
v3_result_df.index = v3_result_df.index.astype(str)
v3_result_df.index.name = 'SequenceID'

renamer = {
    'realm_prediction': 'Realm (-viria)',
    'kingdom_prediction': 'Kingdom (-virae))',
    'phylum_prediction': 'Phylum (-viricota)',
    'class_prediction': 'Class (-viricetes)',
    'order_prediction': 'Order (-virales)',
    'family_prediction': 'Family (-viridae)',
    'subfamily_prediction': 'Subfamily (-virinae)',
    'genus_prediction': 'Genus (-virus)'
}

v3_result_df = v3_result_df.rename(columns=renamer)

template_fp = root_dir / 'results/classification_template.csv'
template_df = pd.read_csv(template_fp, header=0, index_col=0)

# Remove first (dummy) row
template_df = template_df.iloc[1:]

# Keep only v3 columns that exist in the template - ignore extras like GenomeName, Proteins
v3_overlay = v3_result_df.drop(columns=[c for c in v3_result_df.columns if c not in template_df.columns])

# Build the final output in the template column order
results_df = v3_overlay.reindex(columns=template_df.columns)

# To keep with ICTV challenge, need to void naming for any discrepency in nomenclature
# | = merged groups
# novel = newly defined groups
# _of_ = catchall of new groups
patterns = r".*(\||_of_|novel|unplaced).*"
results_df = results_df.replace(to_replace=patterns, value="NA", regex=True)
results_df = results_df.replace(to_replace='No Realm', value="NA", regex=True)

# Save
results_df.to_csv(root_dir / 'results/classification_results.csv', index=True)
