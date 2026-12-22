SVSS STAFF REGISTRATION - SETUP

1) ZIP extract kara.
2) VS Code madhye SVSS_Staff_Registration folder open kara.
3) VS Code Terminal open kara.
4) He commands ek-ek karun run kara:

   py -m venv .venv
   .venv\Scripts\activate
   py -m pip install -r requirements.txt
   py app.py

5) Terminal madhye http://127.0.0.1:5000 disel. Browser madhye ha address open kara.

Database:
- First run la staff.db file automatically tayar hoil.
- Registration submit kelyavar staff details SQLite madhye save hotil.
- Staff ID automatically SVSS-0001 format madhye tayar hoil.

Important:
- Password plain text madhye save hot nahi; secure hash save hoto.
- Photo upload limit 5 MB aahe.
- He local college project starter aahe. Public internet var deploy karanyapurvi secret key, HTTPS, admin authentication, backups ani privacy permissions configure kara.
- Biometric information collect karu naka.
