"""Checks batching and skill merging with a fake model. Uses no API calls."""
import json
from unittest.mock import patch

import analysis_nodes
from models import BatchSkills, PostingSkills


class FakeLLM:
    calls = 0

    def invoke(self, prompt):
        self.calls += 1
        ads = json.loads(prompt.split("\n", 1)[1])
        return BatchSkills(postings=[
            PostingSkills(posting_id=a["posting_id"], skills=["Postgres", "PostgreSQL", "SQL"])
            for a in ads])


postings = [{"id": str(i), "title": "Data Analyst", "description": "x",
             "url": f"https://example.com/{i}"} for i in range(450)]
fake, errors = FakeLLM(), []
with patch.object(analysis_nodes, "_structured", return_value=fake):
    counts, _ = analysis_nodes._skills(postings, errors)

assert fake.calls == 9
assert counts["postgresql"] == 450  # both spellings merged, counted once per ad
assert counts["sql"] == 450
assert not errors
print("Batching OK:", fake.calls, "batches,", dict(counts))
