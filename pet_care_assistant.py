
import pandas as pd
import subprocess
import sys


# ============================================================
# CLEAR TERMINAL SCREEN
# ============================================================

def clear_screen():
    if sys.platform.startswith("win"):
        subprocess.run("cls", shell=True)
    else:
        subprocess.run("clear", shell=True)


# ============================================================
# LOAD PET CARE DATASET
# ============================================================

care_df = pd.read_excel("data/03_pet_care_health.xlsx")

# Remove duplicate Pet Type + Breed combinations
care_df = care_df.drop_duplicates(
    subset=["Pet_Type", "Breed"],
    keep="first"
)

# Convert Pet Type and Breed to lowercase
# This makes searching easier
care_df["Pet_Type"] = care_df["Pet_Type"].astype(str).str.lower()
care_df["Breed"] = care_df["Breed"].astype(str).str.lower()


# ============================================================
# PET CARE ASSISTANT FUNCTION
# ============================================================

def pet_care_assistant(pet_type, breed):

    pet_type = pet_type.strip().lower()
    breed = breed.strip().lower()

    # Find matching pet
    result = care_df[
        (care_df["Pet_Type"] == pet_type) &
        (care_df["Breed"] == breed)
    ]

    # If pet is not found
    if result.empty:

        print("\n❌ Care information not found.")
        print("Please check the Pet Type and Breed.")

        return

    # Get first matching record
    pet = result.iloc[0]

    # ========================================================
    # MAIN MENU
    # ========================================================

    while True:

        clear_screen()

        print("=" * 60)
        print("🐾 PAWPAL PET CARE ASSISTANT")
        print("=" * 60)

        print(f"\nPet Type : {pet['Pet_Type'].title()}")
        print(f"Breed    : {pet['Breed'].title()}")

        print("\nWhat would you like to know?")
        print("----------------------------------------")
        print("1.  🍖 Feeding")
        print("2.  💧 Water")
        print("3.  🏃 Exercise")
        print("4.  🧼 Grooming")
        print("5.  💉 Vaccination")
        print("6.  💊 Deworming")
        print("7.  ❤️ Health & Diseases")
        print("8.  ⚠️ Warning Signs")
        print("9.  🩺 Vet Visits")
        print("10. 💰 Monthly Cost")
        print("11. 💡 Care Tips")
        print("12. 📋 All Care Information")
        print("13. ❌ Exit")

        choice = input("\nEnter your choice: ").strip()

        # ====================================================
        # 1. FEEDING
        # ====================================================

        if choice == "1":

            clear_screen()

            print("=" * 60)
            print("🍖 FEEDING INFORMATION")
            print("=" * 60)

            print("\nFood Type:")
            print(pet["Food_Type"])

            print("\nFeeding Frequency:")
            print(pet["Feeding_Frequency"])

            input("\nPress Enter to return to menu...")

        # ====================================================
        # 2. WATER
        # ====================================================

        elif choice == "2":

            clear_screen()

            print("=" * 60)
            print("💧 WATER REQUIREMENT")
            print("=" * 60)

            print("\nDaily Water:")
            print(pet["Daily_Water"])

            input("\nPress Enter to return to menu...")

        # ====================================================
        # 3. EXERCISE
        # ====================================================

        elif choice == "3":

            clear_screen()

            print("=" * 60)
            print("🏃 EXERCISE INFORMATION")
            print("=" * 60)

            print("\nExercise:")
            print(pet["Exercise"])

            input("\nPress Enter to return to menu...")

        # ====================================================
        # 4. GROOMING
        # ====================================================

        elif choice == "4":

            clear_screen()

            print("=" * 60)
            print("🧼 GROOMING INFORMATION")
            print("=" * 60)

            print("\nGrooming:")
            print(pet["Grooming"])

            input("\nPress Enter to return to menu...")

        # ====================================================
        # 5. VACCINATION
        # ====================================================

        elif choice == "5":

            clear_screen()

            print("=" * 60)
            print("💉 VACCINATION INFORMATION")
            print("=" * 60)

            print("\nVaccination:")
            print(pet["Vaccination"])

            input("\nPress Enter to return to menu...")

        # ====================================================
        # 6. DEWORMING
        # ====================================================

        elif choice == "6":

            clear_screen()

            print("=" * 60)
            print("💊 DEWORMING INFORMATION")
            print("=" * 60)

            print("\nDeworming:")
            print(pet["Deworming"])

            input("\nPress Enter to return to menu...")

        # ====================================================
        # 7. HEALTH & DISEASES
        # ====================================================

        elif choice == "7":

            clear_screen()

            print("=" * 60)
            print("❤️ HEALTH & DISEASE INFORMATION")
            print("=" * 60)

            print("\nCommon Diseases:")
            print(pet["Common_Diseases"])

            print("\nWarning Signs:")
            print(pet["Warning_Signs"])

            input("\nPress Enter to return to menu...")

        # ====================================================
        # 8. WARNING SIGNS
        # ====================================================

        elif choice == "8":

            clear_screen()

            print("=" * 60)
            print("⚠️ WARNING SIGNS")
            print("=" * 60)

            print("\nWarning Signs:")
            print(pet["Warning_Signs"])

            input("\nPress Enter to return to menu...")

        # ====================================================
        # 9. VET VISITS
        # ====================================================

        elif choice == "9":

            clear_screen()

            print("=" * 60)
            print("🩺 VETERINARY VISITS")
            print("=" * 60)

            print("\nVet Visit Information:")
            print(pet["Vet_Visit"])

            input("\nPress Enter to return to menu...")

        # ====================================================
        # 10. MONTHLY COST
        # ====================================================

        elif choice == "10":

            clear_screen()

            print("=" * 60)
            print("💰 AVERAGE MONTHLY COST")
            print("=" * 60)

            print("\nAverage Monthly Cost:")
            print(pet["Average_Monthly_Cost"])

            input("\nPress Enter to return to menu...")

        # ====================================================
        # 11. CARE TIPS
        # ====================================================

        elif choice == "11":

            clear_screen()

            print("=" * 60)
            print("💡 PET CARE TIPS")
            print("=" * 60)

            print("\nCare Tips:")
            print(pet["Care_Tips"])

            input("\nPress Enter to return to menu...")

        # ====================================================
        # 12. ALL CARE INFORMATION
        # ====================================================

        elif choice == "12":

            clear_screen()

            print("=" * 60)
            print("📋 COMPLETE CARE INFORMATION")
            print("=" * 60)

            print(f"\nPet Type:")
            print(pet["Pet_Type"].title())

            print(f"\nBreed:")
            print(pet["Breed"].title())

            print("\nFood Type:")
            print(pet["Food_Type"])

            print("\nFeeding Frequency:")
            print(pet["Feeding_Frequency"])

            print("\nDaily Water:")
            print(pet["Daily_Water"])

            print("\nExercise:")
            print(pet["Exercise"])

            print("\nGrooming:")
            print(pet["Grooming"])

            print("\nVaccination:")
            print(pet["Vaccination"])

            print("\nDeworming:")
            print(pet["Deworming"])

            print("\nCommon Diseases:")
            print(pet["Common_Diseases"])

            print("\nWarning Signs:")
            print(pet["Warning_Signs"])

            print("\nVet Visit:")
            print(pet["Vet_Visit"])

            print("\nAverage Monthly Cost:")
            print(pet["Average_Monthly_Cost"])

            print("\nCare Tips:")
            print(pet["Care_Tips"])

            input("\nPress Enter to return to menu...")

        # ====================================================
        # 13. EXIT
        # ====================================================

        elif choice == "13":

            clear_screen()

            print("=" * 60)
            print("🐾 Thank you for using PawPal!")
            print("=" * 60)

            break

        # ====================================================
        # INVALID CHOICE
        # ====================================================

        else:

            print("\n❌ Invalid choice.")
            print("Please enter a number from 1 to 13.")

            input("\nPress Enter to try again...")


# ============================================================
# PROGRAM START
# ============================================================

clear_screen()

print("=" * 60)
print("🐾 PAWPAL - PET CARE ASSISTANT")
print("=" * 60)

print("\nEnter the details of your pet.")

pet_type = input("\nEnter Pet Type: ")
breed = input("Enter Breed: ")

pet_care_assistant(pet_type, breed)