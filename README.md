# Business Research Agent — Quest 2: Guardrails

Extends Quest 1 with four **enforced** guardrails while retaining company research, citations, verification gaps, and PDF export.

## Run on Windows
1. Install Python and [Ollama](https://ollama.com/).
2. Run `ollama pull llama3.2` and make sure Ollama is running.
3. Double-click `run_windows.bat`, or run `pip install -r requirements.txt` and `streamlit run app.py`.
4. Open http://localhost:8501.

## Four guardrails and demo
1. **Step limit** — `RunGuard.invoke` counts each web search, webpage fetch and Ollama generation, refusing any operation beyond the configured maximum (default 10). Test via **Run offline guardrail self-test**.
2. **Allowed tools** — only `web_search`, `read_public_page`, and `local_llm` can be invoked. The self-test attempts `send_email` and shows it blocked. Public webpage fetches also require public HTTPS destinations.
3. **Cost cap** — pre-execution charge check for every tool, default $0.50. The configured tools use local Ollama and free web requests, so direct API charges are $0.00; the self-test temporarily simulates a $0.10 tool charge against a $0.05 budget and confirms it is blocked. This does **not** account for hardware, electricity, bandwidth or external service fees.
4. **Human approval** — simulated publishing refuses to proceed without a user checkbox. The self-test shows both denial and approval. **No actual posting, sending, or publishing integration exists.** A future integration must call `request_publication` before any external action, and should use a server-side authenticated approval mechanism rather than relying solely on a UI checkbox.

## Evidence for submission
Take a screenshot of the four `PASS` messages in **Run offline guardrail self-test**, and another of a completed report with its audit log. Show that publication is blocked without the approval checkbox.

## Limitations
Public search scraping may be unreliable. Source content is untrusted. DNS validation and disabling redirects mitigate some unsafe fetches, but are not a complete defense against DNS rebinding. For deployment, enforce outbound network restrictions at the infrastructure level. This application is intended as a local educational demo, not a production security boundary.
