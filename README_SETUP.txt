CAMPUS LOST AND FOUND - UPDATED SETUP

1. Keep all Python files in the same project folder:
   main.py, storage.py, lost_items.py, found_items.py,
   view_items.py, search.py, matching.py, notifications.py

2. Install requirements in your project virtual environment:
   uv pip install -r requirements.txt

   If PyTorch CPU is not installed yet, use:
   uv pip install torch torchvision --index-url https://download.pytorch.org/whl/cpu
   uv pip install -r requirements.txt

3. Gmail email setup:
   - Enable 2-Step Verification on your Google account.
   - Create an App Password in your Google Account security settings.
   - Copy .env.example to a file named .env.
   - Put your Gmail address and App Password in .env.
   - Never share .env or upload it to GitHub.
   - If App Passwords are unavailable for your account, leave email unconfigured;
     possible matches will still be stored in Excel.

4. Run:
   uv run python main.py

5. Data files are created in data/:
   lost_items.xlsx
   found_items.xlsx
   matches.xlsx

6. Image files are saved in images/.

MATCHING:
- CLIP image similarity is compared with text similarity.
- Overall score weights: image 60%, name 10%, category 10%,
  description 10%, location 10%.
- A possible match is saved when overall score is at least 70%.
- Similarity scores are estimates, not proof of ownership.
- The lost reporter receives an email only if a valid email and Gmail
  configuration are provided.
- A successful email is not sent again for the same lost/found record pair.
- Verification status begins as Pending. Admin verification is still required.

IMPORTANT:
- Back up your existing data/ Excel files and images/ folder before replacing files.
- Existing Excel rows are retained; new columns are added if missing.
- Existing old text files are not imported automatically.
- First CLIP model use requires an internet connection to download model files.
- Matching currently runs during item submission and can take time for many records.


NEW CLAIM AND RECOVERY FEATURES:
7. Candidate clicks "My Match Results" on the home screen.
8. Candidate enters the same contact number and email address used in the lost-item report.
9. Candidate reviews matches and clicks "This Is My Item".
10. Candidate enters their name and a private identifying feature / ownership explanation.
11. Admin clicks "Admin Claims" and enters the default demo password: admin123.
12. Admin reviews the proof and approves or rejects the claim.
13. After physically handing over the item, admin clicks "Mark Item as Returned".
14. The found_items.xlsx Status changes to Returned and claims.xlsx Return Status changes to Returned.

New workbook:
- data/claims.xlsx

ADMIN PASSWORD:
- Demo default: admin123
- For a local demo, set environment variable UNIFIND_ADMIN_PASSWORD to a different value before running.
- This simple password prompt is suitable for a classroom prototype, not a production security system.
- Do not expose candidate ownership proof publicly.
- CLIP similarity is only a suggestion; an administrator must verify ownership manually.

No email account or Gmail App Password is required for these claim/recovery steps.
