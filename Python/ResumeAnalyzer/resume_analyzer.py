"""
Resume Analyzer & Job Matcher
-------------------------------
Author  : Vignesh
Purpose : Analyze resumes against job descriptions, compute match scores,
          and suggest missing skills to help fresh graduates get shortlisted.
"""

import re
import os
import string
from collections import Counter


# ---------------------------------------------------------------------------
# Optional heavy dependencies – loaded lazily so the tool still works even
# if some packages are not installed.
# ---------------------------------------------------------------------------
def _try_import(module_name):
    try:
        import importlib
        return importlib.import_module(module_name)
    except ImportError:
        return None


# ---------------------------------------------------------------------------
# Stopwords – fallback list if NLTK is unavailable
# ---------------------------------------------------------------------------
BASIC_STOPWORDS = {
    "a", "an", "the", "and", "or", "but", "in", "on", "at", "to", "for",
    "of", "with", "by", "from", "is", "are", "was", "were", "be", "been",
    "being", "have", "has", "had", "do", "does", "did", "will", "would",
    "shall", "should", "may", "might", "must", "can", "could", "not", "no",
    "nor", "so", "yet", "both", "either", "neither", "each", "few", "more",
    "most", "other", "some", "such", "than", "too", "very", "just", "also",
    "as", "if", "then", "that", "this", "these", "those", "it", "its",
    "i", "me", "my", "we", "us", "our", "you", "your", "he", "she", "they",
    "them", "their", "what", "which", "who", "when", "where", "why", "how",
    "all", "any", "both", "during", "up", "about", "into", "through",
    "after", "before", "while", "under", "over", "between", "out", "off",
    "than", "same", "only", "own", "s", "re", "ll", "ve", "d", "m",
}

# ---------------------------------------------------------------------------
# Pre-defined tech / domain skill vocabulary (used as a "known skills" list)
# ---------------------------------------------------------------------------
KNOWN_SKILLS = {
    # Programming languages
    "python", "java", "javascript", "typescript", "c", "c++", "c#", "ruby",
    "php", "go", "golang", "rust", "kotlin", "swift", "r", "scala", "perl",
    "bash", "shell", "powershell", "matlab", "vba", "dart", "elixir",
    # Web
    "html", "css", "react", "reactjs", "angular", "angularjs", "vue",
    "vuejs", "nodejs", "node.js", "express", "expressjs", "django",
    "flask", "fastapi", "spring", "springboot", "asp.net", "jquery",
    "bootstrap", "tailwind", "sass", "webpack", "graphql", "rest", "api",
    "restful",
    # Data / ML / AI
    "machine learning", "deep learning", "artificial intelligence", "nlp",
    "natural language processing", "computer vision", "tensorflow",
    "keras", "pytorch", "scikit-learn", "sklearn", "pandas", "numpy",
    "matplotlib", "seaborn", "opencv", "bert", "gpt", "transformers",
    "huggingface", "xgboost", "lightgbm", "data science", "data analysis",
    "data visualization", "statistics", "probability", "regression",
    "classification", "clustering", "neural network",
    # Databases
    "sql", "mysql", "postgresql", "postgres", "sqlite", "mongodb",
    "cassandra", "redis", "elasticsearch", "oracle", "mssql", "nosql",
    "firebase", "dynamodb", "mariadb",
    # Cloud & DevOps
    "aws", "azure", "gcp", "google cloud", "docker", "kubernetes", "k8s",
    "jenkins", "ci/cd", "github actions", "terraform", "ansible",
    "linux", "unix", "git", "github", "gitlab", "bitbucket", "devops",
    "microservices", "serverless", "nginx", "apache",
    # Tools & IDEs
    "vscode", "intellij", "eclipse", "pycharm", "jupyter", "postman",
    "jira", "confluence", "trello", "figma", "tableau", "power bi",
    "excel", "word",
    # Soft / process
    "agile", "scrum", "kanban", "tdd", "bdd", "oop", "object oriented",
    "design patterns", "solid", "mvc", "mvvm", "microservices",
    "problem solving", "communication", "teamwork", "leadership",
    "critical thinking", "time management",
    # Mobile
    "android", "ios", "react native", "flutter", "xamarin",
    # Security
    "cybersecurity", "penetration testing", "oauth", "jwt", "ssl", "tls",
    "http", "https",
}


# ---------------------------------------------------------------------------
# PDF reader – uses PyMuPDF (fitz) if available, else pdfminer, else fallback
# ---------------------------------------------------------------------------
def read_pdf(filepath: str) -> str:
    """Extract text from a PDF file."""
    fitz = _try_import("fitz")          # PyMuPDF
    if fitz:
        doc = fitz.open(filepath)
        return "\n".join(page.get_text() for page in doc)

    pdfminer_extract = _try_import("pdfminer.high_level")
    if pdfminer_extract:
        from pdfminer.high_level import extract_text
        return extract_text(filepath)

    raise ImportError(
        "No PDF library found. Install PyMuPDF:  pip install pymupdf\n"
        "  OR pdfminer.six:                       pip install pdfminer.six"
    )


def read_text(filepath: str) -> str:
    """Read plain text from a .txt file."""
    with open(filepath, "r", encoding="utf-8", errors="ignore") as f:
        return f.read()


def load_document(filepath: str) -> str:
    """Load a PDF or TXT resume / job description."""
    ext = os.path.splitext(filepath)[1].lower()
    if ext == ".pdf":
        return read_pdf(filepath)
    elif ext in (".txt", ".text"):
        return read_text(filepath)
    else:
        raise ValueError(f"Unsupported file type '{ext}'. Use .pdf or .txt")


# ---------------------------------------------------------------------------
# Text preprocessing
# ---------------------------------------------------------------------------
def preprocess(text: str) -> str:
    """Lowercase, remove punctuation, collapse whitespace."""
    text = text.lower()
    text = re.sub(r"[^\w\s]", " ", text)   # remove punctuation
    text = re.sub(r"\s+", " ", text)        # collapse whitespace
    return text.strip()


def tokenize(text: str):
    """Split text into word tokens, strip stopwords."""
    tokens = preprocess(text).split()
    return [t for t in tokens if t not in BASIC_STOPWORDS and len(t) > 1]


# ---------------------------------------------------------------------------
# Skill extraction
# ---------------------------------------------------------------------------
def extract_skills(text: str) -> set:
    """
    Extract skills from text by:
    1. Checking multi-word known skills (e.g. 'machine learning')
    2. Checking single-word known skills
    3. Returning the union
    """
    text_lower = preprocess(text)
    found = set()

    # Multi-word skills first (important: check before single words)
    for skill in KNOWN_SKILLS:
        if " " in skill and skill in text_lower:
            found.add(skill)

    # Single-word skills
    tokens = set(tokenize(text))
    for skill in KNOWN_SKILLS:
        if " " not in skill and skill in tokens:
            found.add(skill)

    return found


def extract_email(text: str) -> str:
    match = re.search(r"[\w.+-]+@[\w-]+\.[a-zA-Z]{2,}", text)
    return match.group() if match else "Not found"


def extract_phone(text: str) -> str:
    match = re.search(r"(\+?\d[\d\s\-().]{8,}\d)", text)
    return match.group().strip() if match else "Not found"


def extract_name(text: str) -> str:
    """Naive heuristic: first non-empty line is often the candidate name."""
    for line in text.strip().splitlines():
        line = line.strip()
        if line and not re.search(r"[@\d]", line) and len(line.split()) <= 5:
            return line
    return "Not found"


def extract_education(text: str) -> list:
    degrees = [
        "b.tech", "b.e", "bachelor", "b.sc", "b.com", "bca", "mca",
        "m.tech", "m.sc", "m.e", "master", "mba", "phd", "diploma",
        "12th", "10th", "sslc", "hsc",
    ]
    lines = []
    for line in text.lower().splitlines():
        if any(d in line for d in degrees):
            lines.append(line.strip().title())
    return lines or ["Not detected"]


def extract_experience_years(text: str) -> str:
    """Try to find years of experience mentioned in text."""
    match = re.search(
        r"(\d+)\s*\+?\s*years?\s*(of\s*)?(experience|exp)",
        text,
        re.IGNORECASE,
    )
    if match:
        return f"{match.group(1)}+ years"
    return "Fresher / Not specified"


# ---------------------------------------------------------------------------
# Match scoring
# ---------------------------------------------------------------------------
def compute_match_score(resume_skills: set, jd_skills: set) -> dict:
    """
    Returns a dict with:
      - score          : float 0-100
      - matched_skills : skills in both resume & JD
      - missing_skills : skills in JD but NOT in resume
      - extra_skills   : skills in resume but NOT required by JD
    """
    if not jd_skills:
        return {
            "score": 0.0,
            "matched_skills": set(),
            "missing_skills": set(),
            "extra_skills": resume_skills,
        }

    matched = resume_skills & jd_skills
    missing = jd_skills - resume_skills
    extra   = resume_skills - jd_skills
    score   = round((len(matched) / len(jd_skills)) * 100, 2)

    return {
        "score"         : score,
        "matched_skills": matched,
        "missing_skills": missing,
        "extra_skills"  : extra,
    }


# ---------------------------------------------------------------------------
# Suggestion engine
# ---------------------------------------------------------------------------
def generate_suggestions(missing_skills: set, score: float) -> list:
    suggestions = []

    if score >= 80:
        suggestions.append(
            "✅  Great match! Your resume aligns well with this job."
        )
    elif score >= 60:
        suggestions.append(
            "🟡  Good match. A few improvements can make your resume stand out."
        )
    elif score >= 40:
        suggestions.append(
            "🟠  Moderate match. You need to build on several skill areas."
        )
    else:
        suggestions.append(
            "🔴  Low match. Significant upskilling is recommended for this role."
        )

    if missing_skills:
        suggestions.append(
            f"\n📚  Missing Skills to Learn ({len(missing_skills)}):"
        )
        for skill in sorted(missing_skills):
            suggestions.append(f"    • {skill.title()}")

    suggestions.append("\n💡  Tips to Improve Your Resume:")
    suggestions.append(
        "    • Quantify achievements (e.g., 'Built API serving 10k req/day')"
    )
    suggestions.append(
        "    • Use action verbs: Developed, Designed, Optimised, Led, Deployed"
    )
    suggestions.append(
        "    • Add projects / internships that demonstrate missing skills"
    )
    suggestions.append(
        "    • Tailor keywords from the job description into your resume"
    )
    suggestions.append(
        "    • Keep resume to 1 page for freshers; 2 pages max for experienced"
    )

    return suggestions


# ---------------------------------------------------------------------------
# Report builder
# ---------------------------------------------------------------------------
def build_report(
    resume_text: str,
    jd_text: str,
    resume_source: str = "Provided text",
) -> str:
    """Full pipeline: parse → extract → score → report."""

    # --- Candidate info ---
    name   = extract_name(resume_text)
    email  = extract_email(resume_text)
    phone  = extract_phone(resume_text)
    edu    = extract_education(resume_text)
    exp    = extract_experience_years(resume_text)

    # --- Skill extraction ---
    resume_skills = extract_skills(resume_text)
    jd_skills     = extract_skills(jd_text)

    # --- Scoring ---
    result = compute_match_score(resume_skills, jd_skills)

    # --- Suggestions ---
    suggestions = generate_suggestions(
        result["missing_skills"], result["score"]
    )

    # --- Build report string ---
    sep  = "=" * 60
    sep2 = "-" * 60
    lines = [
        sep,
        "         RESUME ANALYZER & JOB MATCHER REPORT",
        sep,
        "",
        "📄  CANDIDATE INFORMATION",
        sep2,
        f"  Name       : {name}",
        f"  Email      : {email}",
        f"  Phone      : {phone}",
        f"  Experience : {exp}",
        "  Education  :",
    ]
    for e in edu:
        lines.append(f"    - {e}")

    lines += [
        "",
        "🔑  SKILLS EXTRACTED FROM RESUME",
        sep2,
        f"  Total skills found: {len(resume_skills)}",
        "  " + ", ".join(sorted(s.title() for s in resume_skills)) if resume_skills else "  None detected",
        "",
        "📋  SKILLS REQUIRED BY JOB DESCRIPTION",
        sep2,
        f"  Total skills found: {len(jd_skills)}",
        "  " + ", ".join(sorted(s.title() for s in jd_skills)) if jd_skills else "  None detected",
        "",
        "✅  MATCHED SKILLS",
        sep2,
        "  " + ", ".join(sorted(s.title() for s in result["matched_skills"])) if result["matched_skills"] else "  None",
        "",
        "❌  MISSING SKILLS",
        sep2,
        "  " + ", ".join(sorted(s.title() for s in result["missing_skills"])) if result["missing_skills"] else "  None – perfect match!",
        "",
        "📊  MATCH SCORE",
        sep2,
        f"  {result['score']}%  ({len(result['matched_skills'])} / {len(jd_skills)} JD skills matched)",
        _score_bar(result["score"]),
        "",
        "💬  SUGGESTIONS & RECOMMENDATIONS",
        sep2,
    ]
    lines += suggestions
    lines += ["", sep, "  End of Report", sep, ""]

    return "\n".join(lines)


def _score_bar(score: float, width: int = 40) -> str:
    filled = int((score / 100) * width)
    bar = "█" * filled + "░" * (width - filled)
    return f"  [{bar}] {score}%"


# ---------------------------------------------------------------------------
# Public API
# ---------------------------------------------------------------------------
def analyze_from_files(resume_path: str, jd_path: str) -> str:
    """Analyze resume file against a job description file."""
    resume_text = load_document(resume_path)
    jd_text     = load_document(jd_path)
    return build_report(resume_text, jd_text, resume_source=resume_path)


def analyze_from_text(resume_text: str, jd_text: str) -> str:
    """Analyze resume given as plain strings."""
    return build_report(resume_text, jd_text, resume_source="Inline text")
