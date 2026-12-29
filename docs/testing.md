# Reproduction

Run test.bat from a Windows checkout with Python 3.12. It checks Ruff, the pytest suite and standalone Evidence Lab. For browser automation install Chromium with .venv\\Scripts\\python.exe -m playwright install chromium, then run .venv\\Scripts\\python.exe tests/ui/smoke.py. Alternatively set TG_BROWSER to chrome with Chrome installed. The default bridge serves real FastAPI responses. TG_LIVE can point at a dedicated local test instance that is safe to reset. Set TG_CAPTURE=1 only to replace review screenshots. Never use a shared active demo for this test.

The walkthrough exercises six sizes in both languages and both views, checks horizontal overflow, opens recovery, toggles ground truth and runs replay. It cannot establish comprehension or accessibility compliance.
