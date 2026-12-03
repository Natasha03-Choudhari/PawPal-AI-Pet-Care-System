import pandas as pd

# Load datasets
users = pd.read_excel("data/01_user_profiles.xlsx")
pets = pd.read_excel("data/02_pet_information.xlsx")
care = pd.read_excel("data/03_pet_care_health.xlsx")
faq = pd.read_excel("data/04_pet_faq.xlsx")
keywords = pd.read_excel("data/05_lifestyle_keywords_unique.xlsx")

def inspect_dataset(name, df):
    print("=" * 60)
    print(name)

    print("\nShape:")
    print(df.shape)

    print("\nData Types:")
    print(df.dtypes)

    print("\nMissing Values:")
    print(df.isnull().sum())

    print("\nDuplicate Rows:", df.duplicated().sum())

    print("\nFirst 5 Rows:")
    print(df.head())

inspect_dataset("User Profiles", users)
inspect_dataset("Pet Information", pets)
inspect_dataset("Pet Care & Health", care)
inspect_dataset("Pet FAQ", faq)
inspect_dataset("Lifestyle Keywords", keywords)