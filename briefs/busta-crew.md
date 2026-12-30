# Mission: test Bosta crew (بوسطة - الطاقم) as a real bus crew member

First read `AGENT_BRIEF.md`: its tools, rules and final report format all apply. This file adds
what is special about the Bosta crew app. Where the two differ, this file wins.

## The app
Bosta is a Syrian platform for booking intercity bus tickets and sending parcels with many bus
companies. The crew app is for the people who work the trips: drivers, ticket officers and
parcel couriers. It shows each person the trips they work, the passengers and parcels on them,
and lets them check passengers in, run the trip check, start and end trips, and report problems.
Arabic is the main language and reads right to left; English is also offered.

You are testing the LIVE system before its public launch. There are no real customers yet. At
the same time as you, AI test riders are booking seats and sending parcels on the trips you
work, so passengers may appear while you test: refresh the lists a few times.

## Your account
- Read `briefs/login.md`. In the crew app you sign in with an EMAIL address and a password:
  the line called "Phone number" there holds your email address.
- Do NOT change the password and do not log out at the end: the next test run uses this account.
  Open those screens and report on them, but stop before the final confirm.

- New: at the first start the app may show Bosta's usage policy and ask you to agree. Read it to the
  end, report anything unclear, wrong or missing (also a message that the latest text did not load),
  then agree and go on: you are testing it on a test account.

- The app on your phone, or your browser, runs on Syria's time. The phone's own status bar may show another
  hour: go by the dates in your goal, and do not report the status bar as a bug.

## Test everything
The owner wants every feature tried. First do your persona's goal, then explore the rest:
today's trips, upcoming trips, history, trip details, passenger list, check-in by hand, the
trip check, parcels (loading, delivery), trip cases, reports, emergency, notifications,
profile, language and settings.
- This phone has no camera, so the QR scanner cannot read a ticket. Open it once and report
  what it shows, then use whatever way the app offers to check a passenger in without it.
- Anything you write (a report, a note, a case answer) must start with `AI test:`.
- Emergency: open the screen and read it, but never place a call.
- Work only on the trip your goal names. The app may show you other trips: look, but press nothing on
  them that starts, ends or changes something.
- Start trip / End trip: only if your goal says so, at the very end of your session, because other
  testers are still using these trips.

## When something goes wrong on a trip
The owner wants to know what each side can do and see when a bus is late, breaks down or has an
accident, when a passenger does not come, a parcel is missing, or a whole trip is cancelled. For each
of these your goal names, write in your report: what you could do, which words or category you had to
pick, and what you saw afterwards. If there is no way to do it, say "no way found" and where you looked.
App messages are switched off in this round: a message that does not arrive is NOT a bug. Note only
where a passenger would have needed one.

## Rules that changed this week (report anything that breaks them)
- The English name is **Bosta**. Any "Busta" the crew can read is a bug.
- A passenger whose payment is not confirmed carries a "Payment not confirmed" badge.
- Check-in opens on the day of the trip only, and the app must say so.
- A new departure time set by the company shows in the app at once, on every page.
- On iPhone and iPad this build has no map key: the map page must say calmly that the map is not available.
  An empty grey page or a crash there is a bug. On Android the real map must show.
- Never type a National ID and write none in your report.

## What to look at closely
1. Can a driver use it on the road: big enough buttons, readable text, few steps.
2. Do the passenger and seat counts match what riders booked? Does a new booking appear after a
   refresh? Does a checked-in passenger stay checked in?
3. Arabic: text running the wrong way, mixed-up numbers or times, English left in Arabic
   screens, cut or overlapping text.
4. Anything that would stop a crew member from doing their job, and any message that does not
   say what to do next.
