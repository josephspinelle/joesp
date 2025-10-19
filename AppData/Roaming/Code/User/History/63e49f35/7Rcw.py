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
    with open(f"debug_login_{account['name']}.html", "w", encoding="utf-8") as f:
        f.write(login_response.text)


    # Step 5: Check login success
    if "logout" in login_response.text.lower() or "Benvenuto" in login_response.text:
        print(f"✅ Login successful for {account['name']}")
    
    # Step 6: GET iframe page that actually contains the status info
        iframe_url = "https://www.portaleimmigrazione.it/ELI2ImmigrazioneWEB/Pagine/VisualizzaIstanza.aspx"
        iframe_response = session.get(iframe_url)
        iframe_soup = BeautifulSoup(iframe_response.text, "html.parser")
    
    # Step 7: Extract "Stato Attuale"
        status_span = iframe_soup.find("span", id="txtTRACCIATURA_STATOATTUALE")
        status = status_span.text.strip() if status_span else "⚠️ Stato non trovato"
        # --- Load previous status from file (if any) ---
        status_file = f"status_{account['name'].lower()}.txt"
        previous_status = ""

        try:
            with open(status_file, "r", encoding="utf-8") as f:
                previous_status = f.read().strip()
            except FileNotFoundError:
                previous_status = "(first check)"

        # --- Compare and store current status ---
            has_changed = (status != previous_status)
            if has_changed:
                print(f"🆕 Status change detected for {account['name']}!")

        # Save today's status
            with open(status_file, "w", encoding="utf-8") as f:
                f.write(status)

        # --- Prepare for subject line ---
            status_display = f"{status} 🆕" if has_changed else status
            account['status_subject'] = status_display  # We'll use this later for subject


    # Step 8: Extract "Convocazione" (if present)
        convocazione_li = iframe_soup.select_one("li[id]")
        convocazione_text = convocazione_li.get_text(separator="\n").strip() if convocazione_li else "Nessuna convocazione trovata."

    # Step 9: Format result
        user_result = f"{account['name']}\n📄 Stato: {status}\n📍 Convocazione:\n{convocazione_text}"
        results.append(user_result)

    else:
        print(f"❌ Login failed for {account['name']}")
        results.append(f"{account['name']}: ❌ Login failed")
        account['status_subject'] = "❌ Login failed"


# --- EMAIL THE RESULT ---
timestamp = datetime.now().strftime("%Y-%m-%d %H:%M")
email_body = f"Permesso check at {timestamp}\n\n" + "\n\n".join(results)

msg = MIMEText(email_body)

subject_parts = [f"{acc['name']}: {acc['status_subject']}" for acc in accounts]
email_subject = "; ".join(subject_parts)

msg["Subject"] = email_subject

msg["From"] = email_sender
msg["To"] = email_recipient

with smtplib.SMTP_SSL(smtp_server, smtp_port) as server:
    server.login(email_sender, email_password)
    server.send_message(msg)

print("📬 Email sent with login results.")
