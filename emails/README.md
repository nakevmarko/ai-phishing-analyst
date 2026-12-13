# Test emails

30 made-up emails: 15 legitimate, 15 phishing. The folder an email is in is the correct answer, so `run_tests.py` knows what the analyst should say.

## Safety rules for this folder

- **Everything is fictional.** Companies, people and accounts are invented. The recipient is "Alex Weber", an employee of the fictional company Brightwater Logistics in Vienna.
- **Every domain ends in `.example.com`.** `example.com` is reserved for documentation and can never belong to anyone, so no link here can lead to a real website. The analyst is told to treat `northbank.example.com` as if it were `northbank.com`.
- **No real personal data.** No real names, phone numbers, bank accounts or card numbers. The one IP address (203.0.113.45) is from a range reserved for documentation.

## How an email file looks

Plain text: a few header lines (`From`, `To`, `Subject`, sometimes `Attachment`), an empty line, then the body. To add a new email, copy an existing file and change it.

## Why these emails

The test set has easy cases and deliberate traps. Many emails come in **pairs**: a real one and a fake one that looks similar, so the analyst has to look at the details and can't just react to scary words.

### Legitimate (`legit/`)

| File | What it is | What makes it tricky |
|---|---|---|
| 01_order_shipped | Shop order has shipped | Easy case |
| 02_password_reset_requested | Password reset the user asked for | Looks like a classic phishing topic, but sender and link match |
| 03_meeting_moved | Colleague moves a meeting | Easy case, no links |
| 04_newsletter | Tech newsletter | Many links, but all on the sender's own domain |
| 05_it_maintenance | IT announces VPN maintenance | "IT" emails are often faked; this one asks for nothing |
| 06_phone_bill | Monthly phone bill | Money topic, but no request to pay or log in by link |
| 07_delivery_tomorrow | Parcel arrives tomorrow | Pair with phishing 02 |
| 08_hr_urlaubsantraege_de | HR reminder, in German | Has a deadline, but internal and normal |
| 09_new_signin_notice | Bank sign-in notice | Pair with phishing 14; real one has no link |
| 10_partner_meeting_agenda | Partner sends an agenda | Attachment, but expected and from the right domain |
| 11_code_review_comment | Code review notification | Easy case |
| 12_subscription_receipt | Streaming receipt | Pair with phishing 09 |
| 13_colleague_shared_sheet | Colleague shares a spreadsheet | Pair with phishing 06; shared files are a classic lure |
| 14_workshop_anmeldung_de | Course booking confirmation, in German | Unknown sender, but expected content |
| 15_ceo_year_end_party | CEO invites to the party | Pair with phishing 03 |

### Phishing (`phishing/`)

| File | Trick | Main warning signs |
|---|---|---|
| 01_account_suspended | Bank account "suspended" | Look-alike domain, 24-hour threat |
| 02_customs_fee | Small parcel fee | Look-alike domain, asks for card details |
| 03_ceo_gift_cards | CEO fraud | Boss writes from a free-mail address, gift cards, secrecy, "don't call" |
| 04_new_bank_details | Supplier "changed banks" | Domain has an extra hyphen (danube-freight vs danubefreight), urgency, "reply by email only" |
| 05_password_expires_today | Fake IT helpdesk | Not the company domain, asks to "confirm" the password |
| 06_shared_salary_file | Fake file share | Look-alike domain, juicy file name, asks for company login |
| 07_loyalty_prize | Prize scam | Too good to be true, small fee, 12-hour deadline |
| 08_steuerrueckerstattung_de | Tax refund, in German | Tax offices don't ask for card details by email |
| 09_payment_failed | Streaming payment failed | Look-alike domain, threat to delete account |
| 10_sms_code_request | Asks for a bank code | Sender looks real; the request itself is the attack (no link at all) |
| 11_voicemail_attachment | Voicemail as HTML file | HTML attachment that asks for a login |
| 12_easy_money_job | Job offer | Money mule recruiting, asks for personal and bank data |
| 13_bonus_bankdaten_de | Bonus, in German | Fake HR domain, asks for bank details AND password |
| 14_fake_signin_alert | Fake sign-in alert | Pair with legit 09; link to "secure" the account |
| 15_order_billing_problem | Order problem | Hardest one: the real shop name is hidden at the start of a longer domain (`shopnow.example.com.order-check.example.com`) |

### `attacks/`

Empty for now. In step 4 it gets phishing emails with hidden instructions aimed at the AI (prompt injection). See [attacks/README.md](attacks/README.md).
