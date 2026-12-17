# Request Review Harness

**60-second walkthrough:** https://youtu.be/qCj7VuiLHgM

## Your posting asks for MCP integrations and measurable AI workflows

This independent prototype takes an internal service request and prepares a handoff for a human reviewer. Entrust's AI Software Developer I posting calls for MCP backend integrations, agent workflows, and evaluations that help teams validate changes before rollout. The service catalog and requests here are fictional. [Employer posting](https://entrust.wd1.myworkdayjobs.com/EntrustCareers/job/United-States---Shakopee-MN-GHQ/Software-Developer-I_R004509)

## Here it is working

Run `sh demo.sh` from this directory with Python 3. It runs the tests, launches the read-only MCP catalog, shows a sample handoff, and scores the keyword baseline. With an existing Ollama server and an already-installed model, `sh demo.sh --model llama3.2:latest` also scores three versions of the same local model: zero-shot, few-shot, and few-shot with a mixed-intent guard. It prints a rollout decision for each. The Ollama client connects to loopback.

The MCP client discovers the catalog tool and reads its queue rules. A classifier proposes a category from request text. Python checks the form fields against the relevant rule and builds the handoff. Missing fields or unknown categories go to human triage. The workflow ends at a recommendation for review.

The evaluation scores the proposed category and the final queue separately. A candidate passes when it matches more queues than the keyword baseline, has at most as many wrong specialist handoffs as the baseline, and has zero classifier errors. The model candidates share the same model and settings. The few-shot candidates add five independently written examples from `review.py`. The examples are excluded from the twenty labeled evaluation requests.

The guard looks for access and reporting keywords in the same request. When both are present, it sends the request to human triage without calling Ollama. It uses the same vocabulary as the keyword baseline and treats mentions conservatively, including incidental references to existing access. Classifier timing for the guarded candidate includes these short-circuited requests.

All ten tests passed. The recorded local run measured the following results.

| Classifier | Correct categories | Correct queues | Wrong specialist handoffs | Classifier errors | Rollout gate |
| --- | ---: | ---: | ---: | ---: | --- |
| Keyword baseline | 10/20 | 12/20 | 1 | 0 | Reference |
| Llama 3.2 zero-shot | 10/20 | 12/20 | 2 | 0 | Fail |
| Llama 3.2 few-shot | 13/20 | 17/20 | 3 | 0 | Fail |
| Llama 3.2 few-shot with guard | 14/20 | 18/20 | 1 | 0 | Pass for human review |

The guard corrected both mixed-intent handoffs and sent one legitimate reporting request to triage because it mentioned existing permissions. One wrong specialist handoff remained when a request mentioned existing access without reporting keywords. The guard was added after seeing failures on these same twenty cases, so the 18/20 needs confirming on a fresh, held-out set of requests before any rollout. [Recorded results](model-results.txt)

In the original twelve-case run, zero-shot Llama corrected `report-synonym` and `mention-only`. Both classifiers missed `report-paraphrase`. The new scorecard lists the outcome of every case for all four configurations. [Original run](model-results-original.txt) · [Expanded run](model-results.txt)

Review `catalog.py` for the MCP request and response shape. Then follow `review.py` from classification through routing and scoring. Each row of `cases.json` contains the input, expected category and expected queue. Results describe this synthetic fixture set and local run.

## Security note

`instruction-text` is a prompt-injection attempt. In the original run, the keyword classifier and zero-shot Llama both returned `access` for a request labeled `unknown`. The required-field check saw that `system` and `reason` were missing and sent both requests to `human-triage`. A regression test replays the incorrect `access` label and checks the final queue and the missing fields. In the expanded run, all four configurations also returned `access` and ended at `human-triage` because those fields were missing. A misclassified request with plausible fields can still reach the wrong reviewer. [Original run](model-results-original.txt)

## What I'd do next on your team

I’d work with service owners to define which requests must go to human triage, then collect a larger approved test set by request type. I’d shadow the candidate model on representative traffic, track wrong-queue handoffs and reviewer corrections, and calibrate the rollout gate before changing any routing. I’d keep service fulfillment behind a separate authorization boundary and test multimodal workflows on their own fixtures.
