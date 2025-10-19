import requests
from bs4 import BeautifulSoup
import smtplib
from email.mime.text import MIMEText
import re

from datetime import datetime
with open(r"C:\Users\joesp\task_log.txt", "a", encoding="utf-8") as log:
    log.write(f"{datetime.now()}: Task started\n")

# --- CONFIGURATION ---
student_id = '463864'
birthdate = '29/11/1971'  # Format must match the site
your_email = 'joespinelle@gmail.com'
your_email_password = 'utgl nhzi emst tkpu'  # For Gmail, use an App Password
smtp_server = 'smtp.gmail.com'
smtp_port = 465
recipient_email = 'joespinelle@gmail.com'
# Page that shows the form
form_url = 'https://online.unistrasi.it/riscils.asp'

# Page that receives the POST request
post_url = 'https://online.unistrasi.it/RisCilsEsito.asp'


# --- SESSION ---
session = requests.Session()
response = session.get(form_url)
soup = BeautifulSoup(response.text, 'html.parser')

# --- PARSE HIDDEN FIELDS ---
hidden_inputs = soup.find_all('input', type='hidden')
form_data = {inp.get('name'): inp.get('value') for inp in hidden_inputs}

# --- FIND AND SOLVE MATH CAPTCHA ---
# --- FIND AND SOLVE MATH CAPTCHA ---
math_td = soup.find('td', string=lambda text: text and 'Calcola' in text)

if not math_td:
    raise Exception("Math captcha not found on page")

import re
match = re.search(r'Calcola\s+(\d+)\s*\+\s*(\d+)', math_td.text.strip())

if not match:
    raise Exception("Could not parse math problem")

num1, num2 = map(int, match.groups())
math_answer = str(num1 + num2)


# --- ADD FORM FIELDS ---
# Split your birthdate into parts
day, month, year = birthdate.split('/')

form_data.update({
    'Matricola': student_id,
    'Giorno': day,
    'Mese': month,
    'Anno': year,
    'Check': math_answer,
    'Cerca': 'Cerca'
})

# --- SUBMIT FORM ---
result_page = session.post(post_url, data=form_data)
result_soup = BeautifulSoup(result_page.text, 'html.parser')
# --- PARSE RESULT TABLE ---
# --- PARSE RESULT TABLE ---
tables = result_soup.find_all('table')

if len(tables) >= 2:
    exam_table = tables[1]  # second table should be exam results
    rows = exam_table.find_all('tr')

    if len(rows) <= 1:
        result_text = "No exam rows found in the results table."
    else:
        results = []
        from datetime import datetime

most_recent_exam = None
latest_date = None

for row in rows[1:]:
    cells = row.find_all('td')
    if len(cells) >= 8:
        date_str = cells[0].text.strip()
        level = cells[1].text.strip()
        ascolto = cells[2].text.strip()
        lettura = cells[3].text.strip()
        metaling = cells[4].text.strip()
        scritto = cells[5].text.strip()
        orale = cells[6].text.strip()
        outcome = cells[7].text.strip()

        try:
            exam_date = datetime.strptime(date_str, "%d/%m/%Y")
        except ValueError:
            continue  # skip malformed date rows

        # Compare to latest seen so far
        if latest_date is None or exam_date > latest_date:
            latest_date = exam_date
            most_recent_exam = {
                "date": date_str,
                "level": level,
                "ascolto": ascolto,
                "lettura": lettura,
                "metaling": metaling,
                "scritto": scritto,
                "orale": orale,
                "outcome": outcome
            }

if not most_recent_exam:
    result_text = "No recent exam found."
else:
    scores = [
        most_recent_exam["ascolto"],
        most_recent_exam["lettura"],
        most_recent_exam["metaling"],
        most_recent_exam["scritto"],
        most_recent_exam["orale"]
    ]
    all_zero = all(s.strip() in ['0', ''] for s in scores)

    if all_zero:
        print("Most recent exam found, but all scores are zero. No email sent.")
        exit()  # Do not send email
    else:
        result_text = (
            f"{most_recent_exam['date']} – {most_recent_exam['level']}\n"
            f"Ascolto: {most_recent_exam['ascolto']}, Lettura: {most_recent_exam['lettura']}, "
            f"Metalinguistica: {most_recent_exam['metaling']}, Scritto: {most_recent_exam['scritto']}, "
            f"Orale: {most_recent_exam['orale']}\n"
            f"Esito: {most_recent_exam['outcome']}"
        )

# --- Decide Email Subject ---
if ("B2" in most_recent_exam["level"]) and ("superato" in most_recent_exam["outcome"].lower()):
    email_subject = "🎉 B2 SUPERATO!!!"
else:
    email_subject = "CILS B2 Result Update"


# --- EMAIL RESULT ---
msg = MIMEText(result_text)
msg['Subject'] = email_subject
msg['From'] = your_email
msg['To'] = recipient_email

with smtplib.SMTP_SSL(smtp_server, smtp_port) as server:
    server.login(your_email, your_email_password)
    server.send_message(msg)

print("Email sent with result:")
print(result_text)
