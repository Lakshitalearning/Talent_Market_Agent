# Agent graph

The edges are wired in `graph.py`, the state is in `state.py` and the output models are in
`models.py`. Dotted arrows are decisions.

```mermaid
graph TD
    S([start]) --> C["check_request<br/><i>nodes.py</i>"]
    C -. vague .-> A["ask_user (pause)<br/><i>nodes.py</i>"]
    A -- resume with answers --> C
    C -. clear, or already asked .-> P["plan_search<br/><i>search_nodes.py</i>"]
    P --> F["fetch_jobs<br/><i>search_nodes.py + tools.py</i>"]
    F -. "under 20 ads, retries left" .-> B["broaden_search<br/><i>search_nodes.py</i>"]
    B -- fetch again --> F
    F -. enough, or retries used .-> N["analyse<br/><i>analysis_nodes.py</i>"]
    N --> W["write_brief<br/><i>analysis_nodes.py</i>"]
    W --> E([end])
    classDef default fill:#f2f0ff,stroke:#9370db
    classDef pause fill:#fdf0dc,stroke:#d9923b
    class A pause
```

One difference from the reference flow: after the user answers, the run goes back to
`check_request`, so the answers are turned into a clear title and location before planning.