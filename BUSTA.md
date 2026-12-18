# Busta AI testers

Runs from VINNIXMEDIA/busta-agent-testers (the hdrsy copy is blocked by a GitHub billing problem on hdrsy). A private copy of pierridotite/mobile-agent-testers (template commit 98f9313d), set up for the
Busta rider app (hdrsy/bosta-rider-app). Testers run on the LIVE system until the launch is
announced; see BUSTA-HANDOFF.md in the project folder for the tester accounts and their cleanup.

Changes from the template:
- `personas.json`: Busta phones `rania` (Arabic, large text), `sami` (English, small phone, dark)
  and `nour` (Arabic tablet).
- `briefs/busta.md`: the Busta brief (test everything; written text starts with "AI test:"; never change the password or phone or delete the account).
- `.github/workflows/agent-testers.yml`: one added step, "Busta tester login", writes the
  persona's own login from the `BUSTA_TESTER_LOGINS` secret to `briefs/login.md` on the runner.
- `.github/workflows/tests.yml`: manual only, so pushes do not spend Actions minutes.

Secrets: `CLAUDE_CODE_OAUTH_TOKEN`, `SOURCE_REPO_TOKEN` (read-only, the two app repos),
`ARTIFACT_PASSPHRASE`, `BUSTA_TESTER_LOGINS`. Results key: private half only on the Mac at
`~/.mobile-agent-testers/hdrsy_busta-agent-testers.pem`.

Start a run (Android only):

    gh workflow run agent-testers.yml -R VINNIXMEDIA/busta-agent-testers \
      -f source_repo=hdrsy/bosta-rider-app -f ref=trip-cases -f app_dir=. -f framework=flutter \
      -f app_id=com.hdr.busta -f brief=briefs/busta.md \
      -f android_personas=rania,sami,nour -f ios_personas=none

Collect and decrypt the results: `bash scripts/collect.sh <run id>`.
