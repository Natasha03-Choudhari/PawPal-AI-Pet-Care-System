import pandas as pd

def show_pet_care(pet_type, breed):
    """
    Fetch and display care information for the recommended pet.
    """

    care_df = pd.read_excel("data/03_pet_care_health.xlsx")

    # Convert values to lowercase for easier matching
    care_df["Pet_Type"] = care_df["Pet_Type"].astype(str).str.lower()
    care_df["Breed"] = care_df["Breed"].astype(str).str.lower()

    pet_type = str(pet_type).lower()
    breed = str(breed).lower()

    # Find the recommended pet
    result = care_df[
        (care_df["Pet_Type"] == pet_type) &
        (care_df["Breed"] == breed)
    ]

    if result.empty:
        print("\n❌ Care information for this pet was not found.")
        return

    pet = result.iloc[0]

    print("\n")
    print("=" * 60)
    print("🐾 PET CARE ASSISTANT")
    print("=" * 60)

    print(f"\nPet Type : {pet['Pet_Type'].title()}")
    print(f"Breed    : {pet['Breed'].title()}")

    print("\nCare Information")
    print("-" * 40)

    # Display all care information
    for column in care_df.columns:

        if column not in ["Pet_Type", "Breed"]:

            value = pet[column]

            if pd.notna(value):
                print(f"{column} : {value}")

    print("\n" + "=" * 60)

# ============================================================
# Load Pet Dataset
# ============================================================

# Load pet dataset
pets_df = pd.read_excel("data/02_pet_information.xlsx")

# Remove duplicate pets
pets_df = pets_df.drop_duplicates(
    subset=["Pet_Type", "Breed"],
    keep="first"
)

print("Unique pets available:", len(pets_df))

# ============================================================
# PawPal - Pet Recommendation System
# ============================================================

print("=" * 60)
print("🐾 Welcome to PawPal - AI Powered Pet Recommendation")
print("=" * 60)

home = input("Home Type (Apartment / House): ").strip().lower()
children = input("Do you have children? (Yes / No): ").strip().lower()
beginner = input("Are you a first-time pet owner? (Yes / No): ").strip().lower()
activity = input("Activity Level (Low / Medium / High): ").strip().lower()
budget = input("Maintenance Budget (Low / Medium / High): ").strip().lower()
climate = input("Climate (Hot / Cold / Moderate): ").strip().lower()
exercise = input("Exercise Time (Low / Medium / High): ").strip().lower()

# ============================================================
# Initialize Score and Reason
# ============================================================

pets_df["Score"] = 0
pets_df["Reason"] = ""

# ============================================================
# Score Each Pet
# ============================================================

for index, row in pets_df.iterrows():

    # Apartment Friendly
    if home == "apartment":
        if str(row["Apartment_Friendly"]).lower() == "yes":
            pets_df.at[index, "Score"] += 1
            pets_df.at[index, "Reason"] += "Apartment Friendly, "

    # House
    elif home == "house":
        pets_df.at[index, "Score"] += 1
        pets_df.at[index, "Reason"] += "Suitable for House, "

    # Children
    if children == "yes":
        if str(row["Child_Friendly"]).lower() == "yes":
            pets_df.at[index, "Score"] += 1
            pets_df.at[index, "Reason"] += "Child Friendly, "

    # Beginner
    if beginner == "yes":
        if str(row["Beginner_Friendly"]).lower() == "yes":
            pets_df.at[index, "Score"] += 1
            pets_df.at[index, "Reason"] += "Beginner Friendly, "

    # Energy Level
    if activity == str(row["Energy_Level"]).lower():
        pets_df.at[index, "Score"] += 1
        pets_df.at[index, "Reason"] += "Matching Energy Level, "

    # Budget
    if budget == str(row["Maintenance_Cost"]).lower():
        pets_df.at[index, "Score"] += 1
        pets_df.at[index, "Reason"] += "Budget Matches, "

    # Climate
    if climate == str(row["Climate_Suitability"]).lower():
        pets_df.at[index, "Score"] += 1
        pets_df.at[index, "Reason"] += "Suitable for Climate, "

    # Exercise Need
    if exercise == str(row["Exercise_Need"]).lower():
        pets_df.at[index, "Score"] += 1
        pets_df.at[index, "Reason"] += "Exercise Requirement Matches, "

# ============================================================
# Sort Pets
# ============================================================

recommended = pets_df.sort_values(by="Score", ascending=False)

# ============================================================
# Display Top 5 Recommendations
# ============================================================

print("\n")
print("=" * 60)
print("🐾 TOP 5 RECOMMENDED PETS")
print("=" * 60)

print(
    recommended[
        [
            "Pet_Type",
            "Breed",
            "Score"
        ]
    ].head(5)
)

# ============================================================
# Best Recommendation
# ============================================================

best = recommended.iloc[0]

print("\n")
print("=" * 60)
print("🐶 BEST PET FOR YOU")
print("=" * 60)

print(f"Pet Type : {best['Pet_Type']}")
print(f"Breed    : {best['Breed']}")
print(f"Score    : {best['Score']}")

print("\nWould you like to see the care guide for this pet?")
choice = input("Enter Yes or No: ").strip().lower()

if choice in ["yes", "y"]:
    show_pet_care(
        best["Pet_Type"],
        best["Breed"]
    )
else:
    print("\nNo problem! 🐾")

print("\nWhy this pet?")

reasons = best["Reason"].split(",")

for reason in reasons:
    reason = reason.strip()
    if reason != "":
        print("✔", reason)

print("\nDescription")
print(best["Description"])

# ============================================================
# Extra Information
# ============================================================

print("\nPet Details")
print("-" * 40)

print("Apartment Friendly :", best["Apartment_Friendly"])
print("Child Friendly     :", best["Child_Friendly"])
print("Beginner Friendly  :", best["Beginner_Friendly"])
print("Energy Level       :", best["Energy_Level"])
print("Maintenance Cost   :", best["Maintenance_Cost"])
print("Climate            :", best["Climate_Suitability"])
print("Exercise Need      :", best["Exercise_Need"])

print("\n")
print("=" * 60)
print("Thank you for using PawPal 🐾")
print("=" * 60)