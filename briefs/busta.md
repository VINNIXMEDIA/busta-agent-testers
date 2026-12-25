# Mission: test Bosta (بوسطة) as a real rider

First read `AGENT_BRIEF.md`: its tools, rules and final report format all apply. This file adds
what is special about Bosta. Where the two differ, this file wins.

## The app
Bosta is a Syrian app for booking intercity bus tickets (and sending parcels) from many bus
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

- New: at the first start the app may show Bosta's usage policy and ask you to agree. Read it to the
  end, report anything unclear, wrong or missing (also a message that the latest text did not load),
  then agree and go on: you are testing it on a test account.

- The clock of your phone or browser runs on UTC, up to 3 hours behind Syria. Around midnight it can
  still show the day before: go by the dates in your goal, and do not report the clock as a bug.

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

## When something goes wrong on a trip
The owner wants to know what each side can do and see when a bus is late, breaks down or has an
accident, when a passenger does not come, a parcel is missing, or a whole trip is cancelled. For each
of these your goal names, write in your report: what you could do, which words or category you had to
pick, and what you saw afterwards. If there is no way to do it, say "no way found" and where you looked.
App messages are switched off in this round: a message that does not arrive is NOT a bug. Note only
where a passenger would have needed one.

## Rules that changed this week (report anything that breaks them)
- The English name is **Bosta**. Any "Busta" a rider can read is a bug.
- MTN Cash, Syriatel Cash and Sham Cash only TOP UP THE WALLET; Bosta's team approves each request.
  They must not be offered for paying a trip. A trip is paid from the wallet or by card.
- A parcel may go the same day, until 2 hours before the bus leaves.
- A booking held without payment shows "Awaiting payment" and has no QR code.

- Known, not a new finding: a wallet top-up may still ask for at least 1,000 pounds.

## What to look at closely
0. Scroll every page to its very end with a normal swipe before you judge it. If a page does not
   scroll, say on which page and which swipe you used: that is a bug.
1. Arabic: text running the wrong way, mixed-up numbers or dates, English words left in Arabic
   screens (and Arabic left in English screens), cut or overlapping text.
2. The booking path: search (from, to, date), the list of buses, seat choice, passenger details,
   wallet payment, the ticket (QR code, date, seat, price), My trips, wallet history.
3. Numbers that do not add up: price × seats, the wallet balance before and after, refunds.
4. Anything that would make a first-time Syrian user give up.
