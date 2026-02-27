import json
import os
import random
import joblib
from sklearn.feature_extraction.text import TfidfVectorizer
from sklearn.linear_model import LogisticRegression

BASE_DIR = os.path.dirname(os.path.abspath(__file__))
DATA_PATH = os.path.join(BASE_DIR, "training_data.json")
MODEL_PATH = os.path.join(BASE_DIR, "job_role_model.pkl")
VECTORIZER_PATH = os.path.join(BASE_DIR, "tfidf_vectorizer.pkl")


def generate_realistic_resume_dataset(samples_per_role=150):
    roles_data = {
        "Software Engineer": [
            "Developed scalable software applications using Python, Java, and C++ with strong knowledge of data structures and algorithms.",
            "Experienced in software development lifecycle, debugging, testing, and system design.",
            "Built multiple projects involving OOP, problem solving, and backend system development."
        ],
        "Backend Developer": [
            "Built REST APIs using Flask, Django, and MySQL with database optimization and authentication systems.",
            "Experienced in backend development, API integration, and server-side logic implementation.",
            "Developed scalable backend architectures using Python, SQL, and cloud services."
        ],
        "Frontend Developer": [
            "Developed responsive UI using HTML, CSS, JavaScript, and React for modern web applications.",
            "Strong experience in frontend development, UI/UX design, and interactive web interfaces.",
            "Built dynamic web applications using React, Bootstrap, and modern JavaScript frameworks."
        ],
        "Data Scientist": [
            "Performed data analysis using Python, Pandas, NumPy, and Scikit-learn for predictive modeling.",
            "Built machine learning models and performed feature engineering and statistical analysis.",
            "Experienced in data visualization, analytics, and ML model development."
        ],
        "Machine Learning Engineer": [
            "Developed ML models using TensorFlow, PyTorch, and Scikit-learn for real-world applications.",
            "Worked on model training, evaluation, and deployment in machine learning pipelines.",
            "Strong knowledge of deep learning, NLP, and AI model optimization."
        ],
        "Full Stack Developer": [
            "Built full stack web applications using React, Node.js, Flask, and SQL databases.",
            "Experienced in both frontend and backend development with API integration.",
            "Developed end-to-end web solutions with authentication and database management."
        ],
        "Data Analyst": [
            "Analyzed datasets using Excel, SQL, Python, and Power BI for business insights.",
            "Performed data cleaning, visualization, and reporting using Pandas and Tableau.",
            "Strong skills in analytics, dashboards, and statistical data analysis."
        ],
        "AI Engineer": [
            "Worked on AI models, NLP, and deep learning using Python and neural networks.",
            "Developed intelligent systems using machine learning and artificial intelligence techniques.",
            "Experienced in computer vision, NLP, and AI model deployment."
        ]
    }

    dataset = []

    for role, templates in roles_data.items():
        for _ in range(samples_per_role):
            template = random.choice(templates)

            variation_prefix = random.choice([
                "Experienced professional with expertise in",
                "Skilled engineer specializing in",
                "Hands-on experience in",
                "Strong background in",
                "Worked on multiple projects involving"
            ])

            variation_suffix = random.choice([
                "with strong problem solving skills.",
                "and real-world project implementation.",
                "in academic and internship projects.",
                "with industry-level development practices.",
                "and scalable application development."
            ])

            text = f"{variation_prefix} {template} {variation_suffix}"

            dataset.append({
                "role": role,
                "text": text
            })

    print(f"Generated {len(dataset)} resume training samples")
    return dataset


def train_model():
    print("Generating 1000+ realistic resume dataset...")
    data = generate_realistic_resume_dataset(samples_per_role=150)  # 8 roles × 150 = 1200 samples

    # Save the dataset file (THIS is your 1000+ dataset)
    with open(DATA_PATH, "w") as f:
        json.dump(data, f, indent=2)

    texts = [item["text"] for item in data]
    labels = [item["role"] for item in data]

    print("Training Advanced TF-IDF Vectorizer...")
    vectorizer = TfidfVectorizer(
        stop_words="english",
        max_features=8000,
        ngram_range=(1, 3),
        sublinear_tf=True
    )

    X = vectorizer.fit_transform(texts)

    print("Training Level 3 ML Model (Logistic Regression)...")
    model = LogisticRegression(max_iter=3000, n_jobs=-1)
    model.fit(X, labels)

    print("Saving trained model and vectorizer...")
    joblib.dump(model, MODEL_PATH)
    joblib.dump(vectorizer, VECTORIZER_PATH)

    print("SUCCESS: 1200 resume datasets created and model trained!")
    print(f"Dataset saved at: {DATA_PATH}")


if __name__ == "__main__":
    train_model()