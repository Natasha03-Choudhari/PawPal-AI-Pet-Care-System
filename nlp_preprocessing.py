import nltk
import string
from nltk.tokenize import word_tokenize
from nltk.corpus import stopwords
from nltk.stem import WordNetLemmatizer

# Download required resources (run once)
nltk.download("punkt")
nltk.download("punkt_tab")
nltk.download("stopwords")
nltk.download("wordnet")

# Initialize lemmatizer
lemmatizer = WordNetLemmatizer()

# User input
text = input("Describe your lifestyle: ")

# Lowercase
text = text.lower()

# Remove punctuation
text = text.translate(str.maketrans("", "", string.punctuation))

# Tokenize
tokens = word_tokenize(text)

# Remove stopwords
stop_words = set(stopwords.words("english"))
filtered_words = [word for word in tokens if word not in stop_words]

# Lemmatization
lemmatized_words = [lemmatizer.lemmatize(word) for word in filtered_words]

print("\nOriginal Text:")
print(text)

print("\nTokens:")
print(tokens)

print("\nAfter Stopword Removal:")
print(filtered_words)

print("\nAfter Lemmatization:")
print(lemmatized_words)