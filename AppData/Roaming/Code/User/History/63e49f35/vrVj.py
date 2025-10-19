import requests
from bs4 import BeautifulSoup
import smtplib
from email.mime.text import MIMEText
import re

from datetime import datetime
with open(r"C:\Users\joesp\dad_task_log.txt", "a", encoding="utf-8") as log:
    log.write(f"{datetime.now()}: Task started\n")

from check_permesso_accounts import accounts

# --- EMAIL SETTINGS ---
email_sender = "joespinelle@gmail.com"  # your Gmail
email_password = "utgl nhzi emst tkpu"  # use Gmail App Password
email_recipient = "joespinelle@gmail.com"  # or whoever gets the update
smtp_server = "smtp.gmail.com"
smtp_port = 465

# --- URL ---
login_url = "https://www.portaleimmigrazione.it/ELI2ImmigrazioneWEB/Pagine/StartPage.aspx"

# --- INIT RESULTS ---
results = []

# --- MAIN LOOP ---
for account in accounts:
    print(f"🔐 Logging in for {account['name']}...")

    session = requests.Session()

    # Step 1: GET login page
    response = session.get(login_url)
    soup = BeautifulSoup(response.text, "html.parser")

    # Step 2: Collect all hidden input fields (ASP.NET uses these)
    form_data = {}
    for inp in soup.find_all("input", type="hidden"):
        name = inp.get("name")
        value = inp.get("value", "")
        if name:
            form_data[name] = value

    # Step 3: Add login credentials and submit button
    form_data.update({
        "UC_LogIn1:txtUtente": account["username"],
        "UC_LogIn1:txtPassword": account["password"],
        "UC_LogIn1:btnConferma": "Accedi"  # Mimic the submit button
    })

    # Step 4: POST the form
    login_response = session.post(login_url, data=form_data)

    # Step 5: Check login success
    if "logout" in login_response.text.lower() or "Benvenuto" in login_response.text:
        print(f"✅ Login successful for {account['name']}")
        # TODO: Scrape result page here
        results.append(f"{account['name']}: Login OK (placeholder)")
    else:
        print(f"❌ Login failed for {account['name']}")
        results.append(f"{account['name']}: ❌ Login failed")

# --- EMAIL THE RESULT ---
timestamp = datetime.now().strftime("%Y-%m-%d %H:%M")
email_body = f"Permesso check at {timestamp}\n\n" + "\n\n".join(results)

msg = MIMEText(email_body)
msg["Subject"] = "📄 Daily Permesso Status Check"
msg["From"] = email_sender
msg["To"] = email_recipient

with smtplib.SMTP_SSL(smtp_server, smtp_port) as server:
    server.login(email_sender, email_password)
    server.send_message(msg)

print("📬 Email sent with login results.")
