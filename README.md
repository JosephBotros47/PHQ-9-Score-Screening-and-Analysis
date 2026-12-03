# 🧠 PHQ-9 Mental Health Screening & NHANES Analysis App

An interactive **Python** and **Streamlit** web application for screening depressive symptoms using the **PHQ-9** questionnaire (over the past two weeks) and comparing a user's score against distributions and statistics from an **NHANES** sample (`DPQ_L.csv`), featuring right-to-left (**RTL**) layout support and interactive **Plotly** visualizations.

> ⚠️ **Disclaimer:** This application is intended for informational, educational, and analytical purposes only and is not a substitute for professional medical or mental health evaluation, diagnosis, or treatment. If you are experiencing severe symptoms or thoughts of self-harm, please reach out immediately to a qualified mental health professional or trusted healthcare provider.

---

## ✨ Key Features

* **Interactive PHQ-9 Assessment (9 Items):** Automatically calculates the total score from **0 to 27** and classifies symptom severity.
* **Instant Score Summary:** Displays results inside a structured card with a progress bar (`st.progress`), comparison against the sample mean, and severity-based guidance messages.
* **NHANES Sample Analytics:** Presents summary statistics (sample size, mean, median) along with two interactive charts:
  * Overall score distribution (`Histogram`).
  * Participant counts across severity levels (`Bar Chart`) in logical ascending order.
* **RTL Layout & Custom Styling:** Custom CSS styling for cards and metric boxes paired with theme settings in `.streamlit/config.toml`.
* **Exploratory Data Analysis (`EDA.ipynb`):** Includes data inspection, cleaning, and exploratory analysis steps prior to building the app.

---

## 📊 PHQ-9 Score Interpretation

| Score Range (0 – 27) | Severity Level | General Guidance |
| :--- | :--- | :--- |
| **0 – 4** | Minimal / None | Minimal or no depressive symptoms indicated; routine self-monitoring. |
| **5 – 9** | Mild | Mild symptoms; consider monitoring symptoms and maintaining supportive mental health habits. |
| **10 – 14** | Moderate | Consulting a mental health professional for further evaluation and follow-up is recommended. |
| **15 – 19** | Moderately Severe | Strongly recommended to connect with a mental health specialist or healthcare provider. |
| **20 – 27** | Severe | Prompt evaluation and specialized medical or mental health care are recommended. |

---

## 📁 Project Structure

```text
Depression Prediction Model/
├── .streamlit/
│   └── config.toml       # Streamlit theme and color configuration
├── app.py                # Complete interactive app (questionnaire + sample analytics)
├── EDA.ipynb             # Jupyter Notebook for exploratory data analysis
└── DPQ_L.csv             # NHANES mental health questionnaire dataset
```

---

## 🛠️ Tech Stack & Libraries

* **Python**
* **Streamlit** (interactive web application framework)
* **Pandas & NumPy** (data cleaning, preprocessing, and score calculations)
* **Plotly Express** (interactive data visualizations)
* **Jupyter Notebook** (exploratory data analysis in `EDA.ipynb`)

---

## 🚀 How to Run

1. **Navigate to the project directory:**
   ```bash
   cd "Depression Prediction Model"
   ```

2. **Install the required packages:**
   ```bash
   pip install streamlit pandas numpy plotly
   ```

3. **Launch the Streamlit app:**
   ```bash
   streamlit run app.py
   ```

---

## 📝 Setup & GitHub Notes

* Ensure the configuration directory is named **`.streamlit`** (with a leading dot) so Streamlit automatically applies `config.toml`.
* Ensure **`DPQ_L.csv`** is placed in the root project directory alongside `app.py`.
* To print or save this README as a **PDF** from GitHub or a Markdown viewer, open the rendered preview and use your browser's print option (`Ctrl + P` / `Cmd + P`) with **Save as PDF**.
