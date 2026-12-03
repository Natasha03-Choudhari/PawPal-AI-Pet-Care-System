import pandas as pd

care_df = pd.read_excel("data/03_pet_care_health.xlsx")

print(care_df.columns.tolist())