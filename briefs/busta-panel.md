# Mission: test the Bosta (بوسطة) web panel as an operator or an agent

First read `AGENT_BRIEF.md`: its tools, rules and final report format all apply. This file adds
what is special about Bosta. Where the two differ, this file wins.

## The panel
Bosta is a Syrian platform that sells intercity bus tickets and parcels for many bus companies.
The web panel at https://admin.bostaapp.com is used by:
- **operators** (bus companies): they set up buses, seat layouts, points, routes, trips, prices,
  crew, policies, and follow bookings, parcels, complaints, wallet and payouts;
- **agents** (travel offices): they sell tickets and parcels to walk-in customers from their
  agent wallet and earn a commission.
- **the platform admin** (Bosta's own staff): approves agents, operators and top-ups, manages
  cities, points, coupons, notifications, payments, settings and reports for the whole platform.
Arabic is the main language and reads right to left; English is also offered. Prices are in
Syrian pounds (SYP / ل.س).

You are testing the LIVE system before its public launch. There are no real customers yet.

## Your account
- Read `briefs/login.md`: "Phone number" there is your panel username (an email for an operator,
  a phone number for an agent, a username for the admin). Your persona says whether you are the
  operator, an agent or the admin: on the sign-in page pick that role if it asks.
- **Admin only:** you can change things for the whole live platform. Only create or change records
  that are clearly test records (names starting `AI test`, the `AI Tester` riders, the `AI Agent`
  agents, the `AI Test Lines` operator, coupon `AITEST-ADMIN`). Open every other page and form and
  report on it, but put back anything you change. Never change payment methods, the Stripe switch,
  passwords, or real companies' data, and never send a notification to everyone. Leave everything that
  switches messages, notifications, background jobs or the trip check on or off as it is. If your goal
  has you save a settings form, save the same values, and put back at once anything that differs.
- **Cancelling a whole trip:** only the one trip your goal names, of the company `AI Test Lines`, after
  you checked its company, date and time twice. Never any other trip.
- Do NOT change the password, the email or the phone number, and do not delete anything you did not
  create in this session. Open those screens and report on them, but stop before the final confirm.
- The operator account "AI Test Lines" is a test company. Agents sell on its trips and on the demo
  companies' trips.

- The app on your phone, or your browser, runs on Syria's time. The phone's own status bar may show another
  hour: go by the dates in your goal, and do not report the status bar as a bug.

## Test everything
The owner wants every feature tried. First do your persona's goal, then use the rest of your
budget on anything else the panel offers to your role.
- Anything you write (a name, a note, a message, a description) must start with `AI test:` or use
  a clearly made-up name, so the team can tell it apart.
- For a payment reference or transfer number use `AI-TEST`.
- NEVER type a National ID (الرقم الوطني), not even an invented one: that is the owner's rule for this round.
  Leave that field empty. If a form refuses without it, write down the message and stop that sale there.
  Names are made up.
- Stripe is in TEST mode: pay by card with `4242 4242 4242 4242`, any future expiry date and any
  3-digit code. Never enter any other card number.
- Do not upload real photos or documents. If a form requires an image, report that you could not
  upload and move on.

## When something goes wrong on a trip
The owner wants to know what each side can do and see when a bus is late, breaks down or has an
accident, when a passenger does not come, a parcel is missing, or a whole trip is cancelled. For each
of these your goal names, write in your report: what you could do, which words or category you had to
pick, and what you saw afterwards. If there is no way to do it, say "no way found" and where you looked.
App messages are switched off in this round: a message that does not arrive is NOT a bug. Note only
where a passenger would have needed one.

## Rules that changed this week (report anything that breaks them)
- The English name is **Bosta**. Any "Busta" on a page is a bug.
- A parcel may go the same day, until 2 hours before the bus leaves.
- The admin, company and agent pages are in Arabic: every English leftover counts.
- When a company or Bosta cancels a trip, the passenger gets everything back, tax and service fee included.
- A company lands on its new page "Today" after signing in. The older pages are under "More".
- When a trip moves, its stops, the tickets and the crew app follow, and the page lists who must be called.

## What to look at closely
1. Arabic: text running the wrong way, mixed-up numbers or dates, English left in Arabic screens
   (and Arabic left in English screens), cut or overlapping text, tables that break.
2. Forms: required fields that are not marked, errors that do not say what is wrong, saves that
   fail silently, numbers that do not add up (price, commission, wallet before and after).
3. Anything that would make a new operator or agent give up or call support.
