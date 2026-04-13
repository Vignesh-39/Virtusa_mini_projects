# 🎯 Resume Analyzer & Job Matcher

A smart command-line tool that analyzes resumes against job descriptions,  
computes a **match score**, highlights **missing skills**, and gives  
actionable **suggestions** — helping fresh graduates get shortlisted faster.

---

## 📸 Features

| Feature | Details |
|---|---|
| 📄 Resume Input | PDF or plain-text `.txt` files |
| 🔑 Skill Extraction | NLP-based keyword matching from a curated vocabulary |
| 📊 Match Scoring | `matched skills ÷ JD skills × 100` |
| ❌ Missing Skills | Exact list of what the JD needs but the resume lacks |
| 💡 Suggestions | Tailored tips to improve the resume |
| 🖥️ CLI Interface | Colorful, menu-driven interactive terminal |
| 🧪 Unit Tests | 15+ tests covering every core module |

---

## 🗂️ Project Structure

```
ResumeAnalyzer/
├── main.py              # Interactive CLI entry point
├── resume_analyzer.py   # Core NLP engine (extraction, scoring, report)
├── test_analyzer.py     # Unit tests
├── requirements.txt     # Optional dependencies
├── samples/
│   ├── sample_resume.txt
│   └── sample_jd.txt
└── README.md
```

---

## ⚙️ Setup

### 1. Clone the repository
```bash
git clone https://github.com/Vignesh-39/Virtusa_Projects.git
cd Virtusa_Projects/Python/ResumeAnalyzer
```

### 2. (Optional) Install dependencies
The tool works with **zero external dependencies**.  
Install optional packages for PDF support and coloured output:

```bash
pip install -r requirements.txt
```

| Package | Purpose | Without it |
|---|---|---|
| `pymupdf` | Read PDF resumes | Only `.txt` files supported |
| `colorama` | Coloured terminal on Windows | Plain monochrome output |

---

## ▶️ Usage

### Run the interactive CLI
```bash
python main.py
```

You will see a menu:
```
╔══════════════════════════════════════════════════════════╗
║      🎯  RESUME ANALYZER  &  JOB MATCHER  🎯            ║
╚══════════════════════════════════════════════════════════╝

Choose Input Mode:
  1. Load from files (.pdf or .txt)
  2. Enter text directly (paste / type)
  3. Run built-in demo
  0. Exit
```

### Option 3 – Built-in Demo (quickest start)
No files needed. Press `3` and see a complete analysis immediately.

### Option 1 – File Mode
Point to the sample files included in this repo:
```
Enter path to Resume file  : samples/sample_resume.txt
Enter path to Job Desc file: samples/sample_jd.txt
```

---

## 🧪 Run Tests

```bash
python -m unittest test_analyzer.py -v
```

Expected output:
```
test_email_extraction    ... ok
test_experience_fresher  ... ok
test_experience_years    ... ok
...
Ran 15 tests in 0.XXXs
OK
```

---

## 📊 Sample Output

```
============================================================
         RESUME ANALYZER & JOB MATCHER REPORT
============================================================

📄  CANDIDATE INFORMATION
------------------------------------------------------------
  Name       : John Doe
  Email      : john.doe@email.com
  Phone      : +91-9876543210
  Experience : Fresher / Not specified
  Education  :
    - B.Tech In Computer Science – Abc University, 2024

🔑  SKILLS EXTRACTED FROM RESUME
------------------------------------------------------------
  Total skills found: 14
  Django, Docker, Flask, Git, Java, Machine Learning, ...

📊  MATCH SCORE
------------------------------------------------------------
  76.92%  (10 / 13 JD skills matched)
  [████████████████████████████████░░░░░░░░] 76.92%

💬  SUGGESTIONS & RECOMMENDATIONS
------------------------------------------------------------
🟡  Good match. A few improvements can make your resume stand out.

📚  Missing Skills to Learn (3):
    • Deep Learning
    • Keras
    • Tensorflow

💡  Tips to Improve Your Resume:
    • Quantify achievements
    • Use action verbs
    • Add projects demonstrating missing skills
    • Tailor keywords from the JD into your resume
```

---

## 🧠 How It Works

```
Resume Text  ──┐
               ├──► preprocess() ──► extract_skills()  ──► resume_skills (set)
JD Text      ──┘                                                    │
                                                                    ▼
                                                      compute_match_score()
                                                                    │
                                                    ┌───────────────┴──────────────┐
                                                    │  score / matched / missing   │
                                                    └───────────────┬──────────────┘
                                                                    ▼
                                                      generate_suggestions()
                                                                    │
                                                                    ▼
                                                            build_report()
```

---

## 🛠️ Technologies Used

- **Python 3.8+** – Core language  
- **re** – Regex-based extraction (email, phone, experience)  
- **string / collections** – Text processing utilities  
- **PyMuPDF** *(optional)* – PDF text extraction  
- **colorama** *(optional)* – Windows-compatible ANSI colours  
- **unittest** – Built-in testing framework  

---

## 👤 Author

**Vignesh**  
Virtusa Python Project – 2024  
GitHub: [Vignesh-39](https://github.com/Vignesh-39)

---

## 📝 License

This project is for educational purposes as part of the Virtusa internship program.
