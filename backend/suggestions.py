# suggestions.py
def generate_suggestions(text: str):
    suggestions = []

    if "python" not in text.lower():
        suggestions.append("Add Python to your skills.")

    if "project" not in text.lower():
        suggestions.append("Mention at least one project you worked on, with metrics if possible.")

    if "experience" not in text.lower() and "intern" not in text.lower():
        suggestions.append("Include internship or work experience if available.")

    if "gpa" not in text.lower() and "%" not in text and "cgpa" not in text.lower():
        suggestions.append("Add your CGPA/percentage or important academic achievements.")

    if not suggestions:
        suggestions.append("Your resume looks strong!")

    return suggestions


