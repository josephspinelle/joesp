import requests
from bs4 import BeautifulSoup
import smtplib
from email.mime.text import MIMEText
import re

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
with open("cils_result_debug.html", "w", encoding="utf-8") as f:
    f.write(result_page.text)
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
        for row in rows[1:]:  # Skip header
            cells = row.find_all('td')
            if len(cells) >= 8:
                exam_date = cells[0].text.strip()
                level = cells[1].text.strip()
                ascolto = cells[2].text.strip()
                lettura = cells[3].text.strip()
                metaling = cells[4].text.strip()
                scritto = cells[5].text.strip()
                orale = cells[6].text.strip()
                outcome = cells[7].text.strip()

                result_line = f"{exam_date} – {level}\n" \
                              f"Ascolto: {ascolto}, Lettura: {lettura}, Metalinguistica: {metaling}, " \
                              f"Scritto: {scritto}, Orale: {orale}\nEsito: {outcome}"
                results.append(result_line)

        result_text = "\n\n".join(results) if results else "No results data found in exam table."
else:
    result_text = "No exam result table found."



# --- EMAIL RESULT ---
msg = MIMEText(result_text)
msg['Subject'] = 'CILS B2 Result Update'
msg['From'] = your_email
msg['To'] = recipient_email

with smtplib.SMTP_SSL(smtp_server, smtp_port) as server:
    server.login(your_email, your_email_password)
    server.send_message(msg)

print("Email sent with result:")
print(result_text)
