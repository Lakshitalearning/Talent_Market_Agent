import json
import re
import uuid
from pathlib import Path

from langgraph.types import Command

from graph import graph


def to_markdown(b: dict) -> str:
    r, notes = b["recommendations"], b["run_notes"]
    lines = [f"# {b['role']} in {b['location']}", "", "## Summary", b["summary"], "", "## Insights"]
    for i in b["insights"]:
        links = " ".join(f"[ad {n}]({u})" for n, u in enumerate(i["evidence"], 1))
        lines.append(f"- **{i['confidence']}** ({i['postings']} postings): {i['finding']} {links}")
    lines += ["", "## Recommendations",
              f"- Job title: {r['job_title']}",
              f"- Salary band: {r['salary_band']}",
              f"- Lead with: {', '.join(r['top_skills']) or 'no skills found'}",
              "", "## Hiring outlook", f"**{b['hiring_outlook']}**: {b['outlook_reason']}",
              "", "## Run notes"]
    lines += [f"- {key.replace('_', ' ')}: {value}" for key, value in notes.items()]
    lines += ["", "Source: [The Adzuna API](https://www.adzuna.co.uk/)"]
    return "\n".join(lines) + "\n"


def remove_app_id(brief: dict) -> dict:
    """Adzuna puts the app ID in ad links (utm_source). Strip it before showing or saving."""
    return json.loads(re.sub(r'utm_source=[^&"\s)]*&?', "", json.dumps(brief)))


def save(brief: dict) -> Path:
    Path("samples").mkdir(exist_ok=True)
    slug = re.sub(r"[^a-z0-9]+", "-", f"{brief['role']}-{brief['location']}".lower()).strip("-")
    path = Path("samples") / slug
    path.with_suffix(".json").write_text(json.dumps(brief, indent=2))
    path.with_suffix(".md").write_text(to_markdown(brief))
    return path


def main():
    title = input("Role: ").strip()
    location = input("Location: ").strip()
    details = input("Other details (optional): ").strip()
    if not title:
        print("Please enter a role.")
        return

    config = {"configurable": {"thread_id": str(uuid.uuid4())}}
    try:
        result = graph.invoke({"title": title, "location": location, "details": details}, config)
        if "__interrupt__" in result:
            answers = []
            for question in result["__interrupt__"][0].value["questions"]:
                answers.append(f"{question} -> {input(question + ' ').strip()}")
            result = graph.invoke(Command(resume="\n".join(answers)), config)
    except Exception as error:
        print(f"Run failed: {type(error).__name__}: {error}")
        return

    brief = remove_app_id(result["brief"])
    path = save(brief)
    print("\n" + to_markdown(brief))
    print(f"Saved {path}.json and {path}.md")


if __name__ == "__main__":
    main()
