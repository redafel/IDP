# Hand-over — what changed and what you still need to do

## Where each file goes in redafel/IDP
| File in this folder | Put it at |
|---|---|
| app.py | dashboard_streamlit/app.py |
| requirements.root.txt | requirements.txt |
| requirements.dashboard.txt | dashboard_streamlit/requirements.txt |
| README.md | README.md |
| system_block_diagram.svg | docs/figures/system_block_diagram.svg |
| system_block_diagram_300dpi.png | docs/figures/png/system_block_diagram_300dpi.png |
| final_report_text_package.md | docs/final_report_text_package.md |
| five_second_test_protocol.md | docs/test/five_second_test_protocol.md |

Or apply everything at once from the repo root:  `git apply dashboard_changes.patch`
Do NOT touch outputs/ — it is unchanged.

## You must do
1. Commit + push, then open https://idpproject.streamlit.app/ and check Manage app → Logs for errors.
2. Streamlit Cloud → app Settings → confirm Python version is 3.12 (the version is set there, not in requirements.txt).
3. Run the 5-second test and 5 warm loads yourself (docs/test/five_second_test_protocol.md) and fill in the real numbers.
4. Fill the [brackets] in docs/final_report_text_package.md (official name, reflection in your own voice, check disclosure is accurate).
5. Take the 9 screenshots (use a private window: the floating "Manage app" button only appears when you are logged in as owner).
