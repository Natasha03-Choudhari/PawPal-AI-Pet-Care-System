import pandas as pd

pets = pd.read_excel("data/02_pet_information.xlsx")

print(pets.columns.tolist())
print()
print(pets.head())