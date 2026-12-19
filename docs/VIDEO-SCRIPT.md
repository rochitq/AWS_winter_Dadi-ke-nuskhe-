# Demo video script — Dadi Ke Nuskhe

**Hard limit 3:00. This script runs ~2:52. Aim to land at 2:45.** Going over is the
easiest way to lose everything.

Rules requirement: *"Your project has to use AWS, and your demo video has to show it.
Naming AWS in the writeup alone is not enough."* Section 5 below is therefore not
optional polish — it is a scored requirement.

Narrate in **English**. Let the *app* show Hinglish — that demonstrates the feature
better than talking about it.

---

## 1. The problem — 0:00 to 0:18

**On screen:** A plain Google search for `home remedy for cough`. Top result shows
honey and ginger.

**Say:**
> Every Indian winter runs on dadi ke nuskhe. But search for a cough remedy and the
> top answer is honey and ginger — for everyone. That answer is wrong for a diabetic.
> And for a baby under one, honey is genuinely unsafe. A grandmother would never do
> that. She knows who is standing in front of her.

*(~55 words. Don't rush it — this is the hook.)*

---

## 2. The app — 0:18 to 0:30

**On screen:** Cut to your live Amplify URL. Let the page load. Scroll once, slowly,
so the judge sees the whole layout and the "Is it safe for me?" panel.

**Say:**
> So we built Dadi Ke Nuskhe. You tell it what's wrong — and who it's for.

---

## 3. Ask Dadi — 0:30 to 1:02

**On screen:** Type into the box, visibly:

```
mujhe sukhi khansi aur gala kharab hai
```

Leave the profile as **Adult**. Click **Ask Dadi**. Let the cards render.
Scroll through them slowly. Hover over the "See a doctor if" line.

**Say:**
> I'll ask in Hinglish, the way you'd actually say it at home. Dadi answers in
> Hinglish too — haldi doodh, adrak tulsi kadha, honey and ginger. Real remedies with
> real steps. And every single card carries a "see a doctor if" line.

*(~50 words. Pause while the cards appear — silence is fine, don't talk over the load.)*

---

## 4. The safety filter — 1:02 to 1:44  ← THE MOST IMPORTANT 40 SECONDS

Two beats, back to back. **Do not retype the question between them.** The entire
point is that only the *profile* changed. The arc is 4 cards → 2 cards → nothing.

**Beat one — diabetic.** Tick the **Diabetic** checkbox. Click **Ask Dadi** again.
The count line now reads *"2 nuskhe for you, 2 skipped for your safety"*. Rest the
cursor on the amber banner and leave it there.

**Say:**
> Now watch. Same question — but this time the person is diabetic. Both of the honey
> remedies are gone, and it doesn't just quietly drop them: it tells you what was
> skipped and why. That's not the AI choosing to be careful. The model never sees the
> profile at all. The filtering is plain code, so it does the same thing every time.

**Beat two — the baby.** Set "Who is this for?" to **Baby under 1 year**. Ask again.
Everything is withheld: zero cards, four skips, and a line telling you to see a
doctor.

**Say:**
> And for a baby under one, it gives you nothing at all — honey can cause infant
> botulism. It would rather refuse than guess.

*(~90 words across 40 seconds. Let each banner sit on screen. This is your
differentiator — if you overrun anywhere, overrun here and shorten section 6.)*

> **Rehearse this against the deployed app and write your numbers down before you
> record.** Which remedies Nova Lite picks can vary slightly from run to run, so the
> counts you say out loud should be the counts you actually get. The *behaviour* is
> guaranteed by the code; the exact card list is not.

---

## 5. Built on AWS — 1:44 to 2:24

**This section must show real AWS screens, not a drawing.** Screen-record these
beforehand and cut between them. Do not show your Function URL on camera.

**On screen, in this order, ~8 seconds each:**

1. Your architecture diagram (from the README) — 8s
2. **Lambda console**, `dadi-api` open, the Python code visible — 8s
3. **Bedrock console**, Model access page, Amazon Nova Lite showing **Access granted** — 6s
4. **DynamoDB console**, `dadi-nuskhe-user` table, Explore items, with a real saved
   card row visible — 8s
5. **Lambda Monitor tab**, the invocations graph with actual traffic on it — 5s

**Say:**
> It runs entirely on AWS. The page is on Amplify. One Lambda function is the whole
> backend. Amazon Bedrock, running Nova Lite, matches your problem to remedies — but
> here's the design decision: the model only ever returns IDs from our reviewed
> library. It never writes a remedy, never invents a dose. Transcribe handles voice,
> S3 holds the audio, DynamoDB stores the family nuskhe.

*(~70 words over 40 seconds — still room to breathe, but don't dawdle.)*

---

## 6. Add your Dadi's nuskha — 2:24 to 2:40

**On screen:** Second tab. Click upload, pick your pre-recorded voice note.
**CUT** the transcription wait. Resume on the draft card, edit one field on camera,
click **Save**. Then cut back to tab one and ask for it — it answers.

**Say:**
> And it grows. Record your own dadi, we transcribe her, draft a card — you correct
> it, because a human always checks — and it joins the library. Ask for it, and it's
> there.

*(~40 words.)*

---

## 7. Close — 2:40 to 2:52

**On screen:** Back to the app's home view, or a title card with the team name.

**Say:**
> Next up: logins, and more regional languages — because the remedies change, and so
> does the grandmother. Dadi Ke Nuskhe. Traditional remedies, that know who they're
> talking to.

---

## Recording checklist

**Before you record**
- [ ] Record the dadi voice note **in advance** as a file, and test the upload once.
      Do not attempt a live recording on camera.
- [ ] Run the whole demo once without recording. Fix any typing fumbles.
- [ ] Use **Chrome**. Browser zoom to **125–150%** — text must be readable after
      YouTube compresses it.
- [ ] Hide your bookmarks bar. Close other tabs. Use a clean window.
- [ ] Clear any leftover test cards out of DynamoDB so the table looks intentional.
- [ ] Check your mic. Bad audio sinks good demos.

**While recording**
- [ ] Never let the Function URL appear on screen (browser devtools, the HTML source,
      the Lambda config page).
- [ ] Pause while things load. Don't narrate over a spinner.
- [ ] Move the mouse slowly and deliberately. Fast cursors are unreadable on video.

**Editing**
- [ ] **Cut the Transcribe wait.** It takes 30–60 seconds; you have 180 total. Cutting
      dead time is normal — just don't fake a result you didn't get.
- [ ] Check the final runtime is **under 3:00**.

**Uploading**
- [ ] YouTube, set to **Public or Unlisted**.
- [ ] Open the link in a **signed-out browser** and confirm it plays. The Rules tell
      you to do this. A private video means a wasted weekend.
- [ ] Paste the link into `README.md` and `SUBMISSION.md`.
