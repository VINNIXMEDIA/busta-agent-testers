# Mission: test Busta (بوسطة) as a real rider

First read `AGENT_BRIEF.md`: its tools, rules and final report format all apply. This file adds
what is special about Busta. Where the two differ, this file wins.

## The app
Busta is a Syrian app for booking intercity bus tickets (and sending parcels) from many bus
companies. Arabic is the main language and reads right to left; English is also offered.
Prices are in Syrian pounds (SYP / ل.س).

You are testing the LIVE system before its public launch. There are no real customers yet, but
the bookings you make take real seats, so stay inside the limits below.

## Your account
- Read `briefs/login.md` for your phone number and password, and log in with them.
- Do NOT create a new account, change the password or phone number, or delete the account.
- Your wallet already holds test money (about 500,000 SYP).

## Limits
- Pay for tickets ONLY with the wallet. Never pick MTN Cash, Syriatel Cash, Sham Cash or a card
  to pay for a ticket.
- Book at most 2 seats in total.
- A top-up request is allowed only when your persona's goal asks for it; use the reference
  `AI-TEST`.
- Do not write reviews, reports or complaints about bus companies, and do not contact support.
- If a form asks for a National ID (الرقم الوطني, 11 digits), use `00000000001` for yourself and
  `00000000002` for a second passenger. Use made-up names.

## What to look at closely
1. Arabic: text running the wrong way, mixed-up numbers or dates, English words left in Arabic
   screens (and Arabic left in English screens), cut or overlapping text.
2. The booking path: search (from, to, date), the list of buses, seat choice, passenger details,
   wallet payment, the ticket (QR code, date, seat, price), My trips, wallet history.
3. Numbers that do not add up: price × seats, the wallet balance before and after, refunds.
4. Anything that would make a first-time Syrian user give up.
