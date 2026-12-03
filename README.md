 🐾 PawPal – AI-Based Pet Care and Recommendation System

"PawPal" is an AI-based pet care and recommendation system designed to help pet owners make informed decisions about pet selection, health, lifestyle and daily care.

The application provides personalized pet recommendations and pet care guidance using pet-related information, Natural Language Processing (NLP) and structured datasets.

🌟 Key Features

 1. Pet Recommendation System
- Provides suitable pet recommendations based on user preferences and lifestyle.
- Helps users identify pets that align with their requirements.
- Uses pet-related information to support the recommendation process.

 2. Personalized Pet Care Guide
- Provides pet care information based on the pet's details.
- Offers guidance related to pet health, lifestyle and general care.
- Helps pet owners understand their pets' care requirements.

 3. General Breed Care Guide
- Provides information about different pet breeds.
- Includes breed-related characteristics and care requirements.
- Helps users understand the needs of different pets.

 4. AI Pet Care Assistant
- Provides an interactive assistant for pet-related queries.
- Uses NLP-based text processing to support query handling.
- Helps users access relevant pet care information.

 5. Pet Information Management
- Organizes pet-related information using structured datasets.
- Uses a database module for application data management.

🛠️ Technologies Used

| Technology | Purpose |
|---|---|
| Python | Core programming language |
| Streamlit | Web application interface |
| Pandas | Data processing and manipulation |
| Natural Language Processing (NLP) | Text preprocessing and query handling |
| SQLite | Database management |
| Excel | Structured pet information and care datasets |

 📂 Project Structure

```text
PetCareNLP/
│
├── assets/                 # Images and application assets
│
├── data/                   # Pet information and care datasets
│   ├── 02_pet_information.xlsx
│   ├── 03_pet_care_health.xlsx
│   ├── 04_pet_faq.xlsx
│   └── 05_lifestyle_keywords_unique.xlsx
│
├── database/               # Database-related Python module
│   └── database.py
│
├── app.py                  # Application entry point
├── main.py                 # Main application logic
├── faq.py                  # FAQ-related functionality
├── lifestyle_extraction.py # Lifestyle information extraction
├── nlp_preprocessing.py    # NLP preprocessing
├── pet_care_assistant.py   # Pet care assistant
├── pet_care_health.py      # Pet health and care functionality
├── pet_recommendation.py   # Pet recommendation functionality
├── preprocessing.py        # Data preprocessing
├── recommendation.py       # Recommendation logic
│
├── requirements.txt        # Project dependencies
├── .gitignore              # Git ignored files
└── README.md               # Project documentation
```

⚙️ Installation and Setup

Follow these steps to run PawPal on your local machine.

# Prerequisites

- Python installed on your system.
- Git installed on your system.
- Visual Studio Code or any Python-compatible IDE.

 Step 1: Clone the Repository

```bash
git clone https://github.com/Natasha03-Choudhari/PawPal-AI-Pet-Care-System.git
```

Step 2: Navigate to the Project Directory

```bash
cd PawPal-AI-Pet-Care-System
```

Step 3: Create a Virtual Environment

```bash
python -m venv venv
```

Activate the virtual environment.

Windows:

```bash
venv\Scripts\activate
```

Mac/Linux:

```bash
source venv/bin/activate
```

 Step 4: Install Dependencies

```bash
pip install -r requirements.txt
```

 Step 5: Run the Application

```bash
streamlit run app.py
```

The application will open in your default browser.

 📊 Dataset Information

PawPal uses structured Excel datasets containing pet-related information, including:

- Pet information
- Pet health and care details
- Frequently asked questions
- Lifestyle-related keywords

These datasets support the application's recommendation and pet care functionalities.

🚀 Future Enhancements

- Expand pet breed recommendations.
- Improve personalized pet care suggestions.
- Enhance NLP-based query understanding.
- Introduce additional pet health and wellness features.
- Improve the AI assistant's response capabilities.

📌 Project

"PawPal – AI-Based Pet Care and Recommendation System"

Developed using Python, Streamlit, NLP and data-driven techniques.

⭐ If you find this project interesting, consider giving the repository a star!
