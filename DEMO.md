# 60-second recording draft

**0–12 seconds** — “This independent prototype routes synthetic internal requests for human review. I compared keyword routing with three versions of the same local Llama model.”

**12–25 seconds** — Point to the sample handoff and a guard decision in `model-results.txt`. “MCP supplies the routing rules. The guard sends requests that mention both access and reporting to human triage before calling the model.”

**25–45 seconds** — Show the scorecard. “A candidate has to beat the baseline on correct queues, make at most as many wrong specialist handoffs, and produce zero model errors. Guarded few-shot passed for human review. It matched eighteen queues versus twelve for keywords, with one wrong specialist handoff each and zero model errors.”

**45–60 seconds** — “The keyword guard caught the mixed requests. It also sent a reporting request to triage because the message mentioned existing permissions. I’d test how often that happens before rollout.”
