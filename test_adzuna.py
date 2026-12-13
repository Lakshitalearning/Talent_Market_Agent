from tools import search_jobs

jobs = search_jobs.invoke({"title": "data analyst", "location": "Bangalore"})

print(f"Found {len(jobs)} jobs\n")
for job in jobs[:5]:
    print(job["title"], "|", job["company"], "|", job["salary_min"])