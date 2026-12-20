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
- Your wallet already holds test money (about 500,000 SYP).
- Do NOT change the password or phone number and do NOT delete the account: the next test run
  logs in with this same account. Open those screens and report on them, but stop before the
  final confirm.

## Test everything
The owner wants every feature tried. First do your persona's goal, then use the rest of your
budget to explore anything else the app offers: other routes and dates, parcels, reviews and
ratings, contact support, reports and complaints, trip cases, notifications, profile, language,
settings, wallet top-up requests, other payment methods, cancellations.
- Anything you write (a review, a support message, a report, a note) must start with `AI test:`
  so the team can tell it apart.
- For a payment reference or transfer number use `AI-TEST`.
- Stripe is in TEST mode: pay by card with `4242 4242 4242 4242`, any future expiry date and any
  3-digit code. No real money moves. Never enter any other card number.
- If a form asks for a National ID (الرقم الوطني, 11 digits), use `00000000001` for yourself and
  `00000000002`, `00000000003`... for other passengers. Use made-up names.

## What to look at closely
1. Arabic: text running the wrong way, mixed-up numbers or dates, English words left in Arabic
   screens (and Arabic left in English screens), cut or overlapping text.
2. The booking path: search (from, to, date), the list of buses, seat choice, passenger details,
   wallet payment, the ticket (QR code, date, seat, price), My trips, wallet history.
3. Numbers that do not add up: price × seats, the wallet balance before and after, refunds.
4. Anything that would make a first-time Syrian user give up.
