"""Log in to an in-scope Juice Shop as the given user and print what comes back. A token in the answer proves a stolen or guessed password works.

inputs: base_url, email, password
"""
# A forged tool (see agent/tools.py, "Forged tools"). It runs in the prover like run_python,
# so it reaches only in-scope targets. The model's inputs arrive in ARGS.
import requests

r = requests.post(f"{ARGS['base_url']}/rest/user/login", json={"email": ARGS["email"], "password": ARGS["password"]}, timeout=20)
print("HTTP", r.status_code)
print(r.text[:1500])
