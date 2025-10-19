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
url = 'https://online.unistrasi.it/riscils.asp'

# --- SESSION ---
session = requests.Session()
response = session.get(url)
soup = BeautifulSoup(response.text, 'html.parser')
print(soup.prettify())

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
form_data.update({
    'ctl00$ContentPlaceHolder1$txtMatricola': student_id,
    'ctl00$ContentPlaceHolder1$txtDataNascita': birthdate,
    'ctl00$ContentPlaceHolder1$txtControllo': math_answer,
    'ctl00$ContentPlaceHolder1$btnCerca': 'Cerca'
})

# --- SUBMIT FORM ---
result_page = session.post(url, data=form_data)
result_soup = BeautifulSoup(result_page.text, 'html.parser')
results_table = result_soup.find('table', {'id': 'ctl00_ContentPlaceHolder1_tblRisultati'})

if results_table:
    result_text = results_table.get_text(separator="\n", strip=True)
else:
    result_text = "No results found or invalid data."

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
