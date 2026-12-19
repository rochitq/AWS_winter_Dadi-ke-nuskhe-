# Dadi Ke Nuskhe

**Winter home remedies in your grandmother's voice — that know who they're talking to.**

- **Live app:** [PASTE YOUR AMPLIFY URL]
- **Repository:** https://github.com/rochitq/AWS_winter_Dadi-ke-nuskhe-
- **Demo video (3 min):** [PASTE YOUR YOUTUBE URL]

---

## The problem

Every Indian winter runs on nuskhe. Haldi doodh for a cough, bhap for a blocked nose,
til tel for stiff joints. The knowledge is real and it works, but it has two problems.

**It doesn't know who you are.** Search "home remedy for cough" and the top answer is
honey and ginger — which is wrong for a diabetic, and genuinely dangerous for a baby
under one year old, where honey carries a risk of infant botulism. The internet gives
everyone the same answer. A grandmother never would. She knows who is standing in
front of her.

**And it's disappearing.** The remedies live in the heads of people in their seventies
and eighties. They were never written down. When that generation goes, most of it goes
with them.

## What we built

**Ask Dadi.** Type or speak a winter problem — "mujhe sukhi khansi hai", "my lips are
cracked" — and tell the app who it's for: adult or baby, pregnant, diabetic, any
allergies. You get back remedy cards in a warm, grandmotherly voice, in Hinglish,
Hindi or English. Anything unsafe for that person is removed before you see it, **and
the app tells you what it removed and why** — "Skipped for your safety: Shahad Adrak,
contains sugar or honey, not ideal for diabetes." You learn something instead of just
being blocked.

**Add your Dadi's nuskha.** Record your own grandmother explaining a remedy. The app
transcribes her, drafts a structured card from what she said, shows it to you to
correct, and saves it to the shared library — where it becomes answerable by Ask Dadi
like any other entry. The family knowledge gets written down, by the family.

## How we made it safe

This was the hard part, and it drove the architecture.

**The AI never writes a remedy.** It receives only a catalog of ids, names and keywords
— never the ingredients or the steps. Its entire job is to pick up to four ids that
match what the user said. Every id it returns that isn't in our curated library is
discarded. The text you read on a card comes from our reviewed JSON, never from the
model. A hallucinated dose is structurally impossible, not just unlikely.

**Safety filtering is plain code, not AI.** Each remedy carries tags (`infant`,
`pregnant`, `diabetic`, `dairy`, `nuts`, `gluten`, `sesame`). The user's profile
produces tags. A deterministic function removes the overlap. The same input always
gives the same result — which is what you want from a safety layer.

**Emergencies skip the AI entirely.** Phrases like "chest pain", "seene mein dard",
"साँस नहीं" or "can't breathe" are caught before any model is called. The app returns
no remedies at all and points the user to a doctor or 112.

**Nothing enters the library unreviewed.** Transcribed cards are drafts until a human
edits and approves them. Every card carries a "See a doctor if" line and a disclaimer
that these are traditional remedies for comfort, not medical advice.

## Where AWS fits

| Service | What it does here |
|---|---|
| **Amplify** | Hosts the web app |
| **Lambda** | The entire backend — one Python function, five actions, behind a Function URL |
| **Bedrock** (Amazon Nova Lite) | Matches a user's problem to catalog ids; drafts cards from transcripts |
| **Transcribe** | Turns a grandmother's Hindi or English voice note into text |
| **S3** | Stores voice notes and transcripts; the browser uploads direct via presigned URL, so audio never passes through Lambda |
| **DynamoDB** | Stores family nuskhe added by users |

Six services, each doing real work. The app degrades gracefully: if the DynamoDB scan
fails, Ask Dadi keeps answering from the starter library rather than going down.

## What we'd do next

- **Authentication** (Cognito) — the save endpoint is currently open, fine for a demo,
  not for production.
- **Regional languages** — Transcribe supports Tamil, Bengali, Marathi and others; the
  remedies differ by region and so does the grandmother.
- **Review by a qualified practitioner** before the library grows further.

## Tools we used

The initial codebase was generated with **Claude (Anthropic), via Claude Code**. We
reviewed it, corrected its safety logic, expanded the remedy library, deployed the AWS
infrastructure, and recorded the voice notes ourselves.

## Team

[NAME] — AWS and backend · [NAME] — content and safety · [NAME] — frontend ·
[NAME] — demo and submission

---

*Traditional home remedies for comfort, not medical advice.*
