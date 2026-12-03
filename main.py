import pandas as pd

# Dictionary of all datasets
datasets = {
    "User Profiles": "data/01_user_profiles.xlsx",
    "Pet Information": "data/02_pet_information.xlsx",
    "Pet Care & Health": "data/03_pet_care_health.xlsx",
    "Pet FAQ": "data/04_pet_faq.xlsx",
    "Lifestyle Keywords": "data/05_lifestyle_keywords_unique.xlsx"
}

for name, path in datasets.items():
    print("=" * 60)
    print(name)

    df = pd.read_excel(path)

    print("\nShape:", df.shape)
    print("\nColumns:")
    print(df.columns.tolist())

    print("\nFirst 5 Rows:")
    print(df.head())

    print("\nMissing Values:")
    print(df.isnull().sum())

    print("\n")