"""
main.py  –  Interactive CLI for Resume Analyzer & Job Matcher
==============================================================
Run:   python main.py
"""

import os
import sys

# Ensure project root is on the path when run directly
sys.path.insert(0, os.path.dirname(__file__))

from resume_analyzer import analyze_from_files, analyze_from_text


# ---------------------------------------------------------------------------
# Colour helpers (works on Windows 10+ / Linux / macOS)
# ---------------------------------------------------------------------------
try:
    import colorama
    colorama.init(autoreset=True)
    GREEN  = "\033[92m"
    CYAN   = "\033[96m"
    YELLOW = "\033[93m"
    RED    = "\033[91m"
    BOLD   = "\033[1m"
    RESET  = "\033[0m"
except ImportError:
    GREEN = CYAN = YELLOW = RED = BOLD = RESET = ""


def cprint(text, color=""):
    print(f"{color}{text}{RESET}")


# ---------------------------------------------------------------------------
# Banner
# ---------------------------------------------------------------------------
BANNER = r"""
╔══════════════════════════════════════════════════════════╗
║      🎯  RESUME ANALYZER  &  JOB MATCHER  🎯            ║
║      Helping freshers land their dream jobs!            ║
╚══════════════════════════════════════════════════════════╝
"""


def print_banner():
    cprint(BANNER, CYAN + BOLD)


# ---------------------------------------------------------------------------
# Menu helpers
# ---------------------------------------------------------------------------
def choose_mode() -> int:
    cprint("Choose Input Mode:", YELLOW + BOLD)
    print("  1. Load from files (.pdf or .txt)")
    print("  2. Enter text directly (paste / type)")
    print("  3. Run built-in demo")
    print("  0. Exit\n")
    while True:
        choice = input("Enter choice [0-3]: ").strip()
        if choice in ("0", "1", "2", "3"):
            return int(choice)
        cprint("Invalid choice. Try again.", RED)


def get_filepath(label: str) -> str:
    while True:
        path = input(f"Enter path to {label} file: ").strip().strip('"')
        if os.path.isfile(path):
            return path
        cprint(f"File not found: {path}", RED)


def get_multiline(prompt: str) -> str:
    cprint(prompt, YELLOW)
    print("(Type your text. Enter a blank line when done.)\n")
    lines = []
    while True:
        line = input()
        if line == "":
            if lines:
                break
        else:
            lines.append(line)
    return "\n".join(lines)


# ---------------------------------------------------------------------------
# Built-in demo data
# ---------------------------------------------------------------------------
DEMO_RESUME = """
John Doe
john.doe@email.com | +91-9876543210

EDUCATION
B.Tech in Computer Science – ABC University, 2024

SKILLS
Python, Machine Learning, Django, SQL, Git, REST API, Docker, Data Analysis,
NumPy, Pandas, Scikit-Learn, HTML, CSS, Problem Solving

PROJECTS
1. Sentiment Analysis Tool – Built using Python and NLTK
2. Student Management Web App – Django + MySQL + Bootstrap

INTERNSHIP
Data Science Intern – XYZ Analytics Pvt. Ltd. (Jan 2024 – Apr 2024)
- Worked on customer churn prediction using scikit-learn
- Built dashboards using Matplotlib and Seaborn

CERTIFICATIONS
- Python for Data Science – Coursera
- Machine Learning – Andrew Ng (Coursera)
"""

DEMO_JD = """
Job Title: Junior Data Scientist

We are looking for a passionate fresher to join our data science team.

Required Skills:
- Python, R, or Scala
- Machine Learning, Deep Learning
- Scikit-learn, TensorFlow, Keras
- SQL and NoSQL databases (MySQL, MongoDB)
- Data Analysis and Data Visualization (Matplotlib, Seaborn, Tableau)
- Experience with Docker and Kubernetes
- Familiarity with Cloud platforms (AWS or GCP)
- REST API development
- Git, GitHub

Nice to have:
- NLP / Natural Language Processing
- Computer Vision
- Agile / Scrum methodology
"""


# ---------------------------------------------------------------------------
# Save report
# ---------------------------------------------------------------------------
def save_report(report: str):
    choice = input("\nSave report to file? [y/N]: ").strip().lower()
    if choice == "y":
        filename = input("Filename (default: report.txt): ").strip() or "report.txt"
        with open(filename, "w", encoding="utf-8") as f:
            f.write(report)
        cprint(f"\nReport saved to: {os.path.abspath(filename)}", GREEN)


# ---------------------------------------------------------------------------
# Main
# ---------------------------------------------------------------------------
def main():
    print_banner()

    while True:
        mode = choose_mode()

        if mode == 0:
            cprint("\nGoodbye! Best of luck with your job search! 🚀\n", GREEN)
            break

        elif mode == 1:
            resume_path = get_filepath("Resume (PDF / TXT)")
            jd_path     = get_filepath("Job Description (PDF / TXT)")
            cprint("\nAnalyzing …\n", CYAN)
            try:
                report = analyze_from_files(resume_path, jd_path)
            except Exception as exc:
                cprint(f"Error: {exc}", RED)
                continue

        elif mode == 2:
            resume_text = get_multiline("📄  Paste your Resume text below:")
            jd_text     = get_multiline("📋  Paste the Job Description below:")
            cprint("\nAnalyzing …\n", CYAN)
            report = analyze_from_text(resume_text, jd_text)

        else:  # mode == 3
            cprint("\nRunning built-in demo …\n", CYAN)
            report = analyze_from_text(DEMO_RESUME, DEMO_JD)

        print(report)
        save_report(report)

        again = input("\nAnalyze another resume? [y/N]: ").strip().lower()
        if again != "y":
            cprint("\nGoodbye! Best of luck with your job search! 🚀\n", GREEN)
            break


if __name__ == "__main__":
    main()
