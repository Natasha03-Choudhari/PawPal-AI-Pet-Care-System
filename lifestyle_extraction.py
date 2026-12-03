import pandas as pd

# Load Lifestyle Keywords Dataset
keywords_df = pd.read_excel("data/05_lifestyle_keywords_unique.xlsx")

# Remove duplicate keywords (if any)
keywords_df = keywords_df.drop_duplicates(subset=["Keyword"])

# Example output after NLP preprocessing and lemmatization
lemmatized_words = [
    'apartment',
    'busy',
    'student',
    'office',
    'working',
    'children',
    'family',
    'active',
    'walk',
    'travel',
    'budget',
    'friendly',
    'playful',
    'calm',
    'house',
    'garden',
    'independent',
    'dog',
    'cat',
    'bird',
    'rabbit',
    'beginner',
    'experienced',
    'small',
    'large',
    'indoor',
    'outdoor',
    'exercise',
    'companion',
    'loyal'
]

matched_keywords = []

# Compare user words with dataset keywords
for word in lemmatized_words:
    for _, row in keywords_df.iterrows():

        keyword = str(row["Keyword"]).strip().lower()

        if word.lower() == keyword:
            matched_keywords.append({
                "Keyword": keyword,
                "Category": row["Category"],
                "Meaning": row["Meaning"]
            })

# Display matched keywords
print("\nMatched Lifestyle Keywords")
print("-" * 50)

if matched_keywords:
    for item in matched_keywords:
        print(item)
else:
    print("No matching keywords found.")

print("\nTotal Matched Keywords:", len(matched_keywords))

# Display all unique keywords in the dataset
print("\nAll Unique Keywords in Dataset")
print("-" * 50)
print(keywords_df["Keyword"].unique())