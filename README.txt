MYSTERY DETECTIVE — FLASK WEBSITE

FEATURES
- Email/password sign up and login using Supabase Authentication.
- Five mystery cases.
- 10 points for each correctly solved case.
- Achievements and progress saved in Supabase.
- Responsive dark detective theme.
- Flask backend and HTML/CSS pages.

IMPORTANT
This project requires a Supabase project for real accounts and persistent progress. It will not work with real login until the Supabase setup is completed.

LOCAL SETUP
1. Install Python.
2. Open this folder in VS Code.
3. In terminal run: python -m pip install -r requirements.txt
4. Set environment variables:
   SUPABASE_URL = your Supabase Project URL
   SUPABASE_KEY = your Supabase anon/public key
   SECRET_KEY = a long random secret
5. Run: python app.py
6. Open http://127.0.0.1:5000

SUPABASE SETUP
1. Create a project at https://supabase.com/
2. Open Project Settings > API and copy Project URL and anon/public key.
3. Open SQL Editor and run the contents of supabase_setup.sql.
4. In Authentication > Providers, ensure Email is enabled.
5. For a quick classroom demo, you may turn off email confirmation in Authentication settings. For a public website, keep email confirmation enabled.

VERCEL DEPLOYMENT
1. Upload this complete folder to a GitHub repository.
2. Import that repository into Vercel.
3. In Vercel Project Settings > Environment Variables, add:
   SUPABASE_URL
   SUPABASE_KEY
   SECRET_KEY
4. Redeploy after adding variables.
5. Test signup, login, solving a case, logout and login again.

NOTES
- Never publish a Supabase service_role key. Use only the anon/public key in SUPABASE_KEY.
- Set a strong random SECRET_KEY in Vercel.
- This is a beginner-friendly educational project, not a hardened production authentication system.
- The website uses rule-based mystery answers; it does not connect to a live AI model.
