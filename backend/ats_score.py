# ats_score.py
def calculate_section_scores(text: str) -> dict:
    """
    Return section wise scores and overall.
    Simple heuristics: presence of keywords and lengths.
    """
    if not text:
        return {
            "skills": 0, "education": 0, "experience": 0, "formatting": 0, "overall": 0
        }

    lowered = text.lower()

    # Skills score: count presence of tech keywords
    keywords = ["python", "java", "c", "c++", "sql", "html", "css", "javascript", "pandas", "numpy", "fastapi"]
    found = sum(1 for k in keywords if k in lowered)
    skills_score = min(100, int((found / len(keywords)) * 100))

    # Education: look for degree keywords or percentages/gpa
    edu_signals = ["b.tech", "bachelor", "m.tech", "gpa", "%", "class", "b.sc", "msc"]
    edu_found = sum(1 for k in edu_signals if k in lowered)
    education_score = min(100, edu_found * 25)  # up to 100

    # Experience: presence of words "intern", "worked", "project", "experience", "developed"
    exp_signals = ["intern", "project", "experience", "developed", "lead", "worked"]
    exp_found = sum(1 for k in exp_signals if k in lowered)
    experience_score = min(100, exp_found * 20)

    # Formatting: very naive: if there are bullet points or headings
    formatting_points = 0
    if "•" in text or "-" in text:
        formatting_points += 1
    # heading detection uppercase lines
    lines = [ln.strip() for ln in text.splitlines() if ln.strip()]
    uppercase_headings = sum(1 for ln in lines if ln.isupper() and len(ln.split()) <= 6)
    formatting_points += min(3, uppercase_headings)
    formatting_score = min(100, formatting_points * 25)

    # overall as weighted average
    overall = int((skills_score * 0.4) + (experience_score * 0.3) + (education_score * 0.15) + (formatting_score * 0.15))

    return {
        "skills": skills_score,
        "education": education_score,
        "experience": experience_score,
        "formatting": formatting_score,
        "overall": overall
    }

