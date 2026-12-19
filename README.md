# Dadi Ke Nuskhe

**Winter home remedies in your grandmother's voice — that know who they're talking to.**

Built for WeMakeDevs x AWS Winter Hacks 2026 (17–20 Dec 2026).

> **Team note:** run `git pull` before you edit anything, and push as soon as you are
> done. See [Working together](#working-together) at the bottom.

- **Live app:** [PASTE YOUR AMPLIFY URL]
- **Demo video:** [PASTE YOUR YOUTUBE URL]
- **Full writeup:** [SUBMISSION.md](SUBMISSION.md)

---

## What it does

**Ask Dadi** — Type or speak a winter problem in Hinglish, Hindi or English
("mujhe sukhi khansi hai", "my lips are cracked") and say who it is for: adult or
baby, pregnant, diabetic, allergies. You get remedy cards in a warm, grandmotherly
voice — with anything unsafe for that person removed, and **a line telling you what
was removed and why**.

> Skipped for your safety: Shahad Adrak — contains sugar or honey, not ideal for diabetes

**Add your Dadi's nuskha** — Record your own grandmother explaining a remedy. Amazon
Transcribe converts her speech to text, Bedrock drafts a structured card, **you correct
it**, and it joins the shared library where Ask Dadi can answer from it.

Search engines give everyone the same answer. Honey and ginger is the top result for a
cough — and it is wrong for a diabetic and unsafe for a baby under one. A grandmother
would never do that, because she knows who is standing in front of her. That is the gap
this fills.

## How it stays safe

This drove the architecture, not the other way round.

| Guarantee | How |
|---|---|
| The AI never invents a remedy | It receives only `{id, name, helps_with}` — never ingredients or steps. Its only job is to return up to 4 ids. Any id not in the library is discarded. Card text comes from reviewed JSON. |
| Safety filtering is predictable | Plain Python, no AI. Remedies carry tags (`infant`, `pregnant`, `diabetic`, `dairy`, `nuts`, `gluten`, `sesame`); the profile produces tags; the overlap is removed. Same input, same result, every time. |
| Emergencies never reach the AI | 21 phrases in English, Hinglish and Devanagari — "chest pain", "seene mein dard", "साँस नहीं" — are caught first. Zero remedies returned, user pointed to a doctor or 112. Everyday phrases like "blood sugar" are excluded so they do not false-alarm. |
| Nothing enters the library unreviewed | Transcribed cards are drafts until a human edits and saves them. |

Every card carries a "See a doctor if" line.

## Architecture

```
Browser (Amplify)
   │
   └─> Lambda Function URL  ─┬─> Bedrock (Amazon Nova Lite)   pick nuskhe ids / draft card
                             ├─> S3                           voice notes + transcripts
                             ├─> Transcribe                   speech to text
                             └─> DynamoDB                     family nuskhe
```

Audio goes browser → S3 directly via a presigned URL, so voice notes never pass through
Lambda. If the DynamoDB scan fails, Ask Dadi keeps answering from the starter library
instead of going down.

## Repo layout

```
frontend/index.html          the whole web app, one file, no build step
backend/lambda_function.py   the whole backend, one function, five actions
backend/nuskhe.json          the remedy library (27 entries: 18 remedies, 9 recipes)
docs/s3-cors.json            CORS config to paste into your S3 bucket
docs/lambda-test-event.json  test payload for the Lambda Test tab
tools/local_demo.py          runs the app on your own machine, no AWS needed
tools/validate_nuskhe.py     checks the library before you commit
tools/merge_nuskhe.py        merges the draft entries into the library
docs/draft-nuskhe-additions.json   13 drafted entries (already merged; keep as a record)
```

### Adding remedies

The 13 drafted entries in `docs/draft-nuskhe-additions.json` have been merged into the
library. **They still need a human read.** Check them against what your own family
actually does - correct anything wrong, and delete any entry you do not recognise.
Pay particular attention to the `avoid_for` tags: those drive the safety filter.

To add more entries, edit `backend/nuskhe.json` directly, or drop them into the draft
file and run:

```
python tools/merge_nuskhe.py --dry-run      see what would be added
python tools/merge_nuskhe.py                add them all
python tools/merge_nuskhe.py --skip gud-adrak,makhana-kheer
python tools/merge_nuskhe.py --only til-gud-laddu
```

It backs the library up first, validates the result, and undoes the merge if validation
fails. Running it twice is safe - entries already in the library are skipped.

To check the library at any time, or after editing `backend/nuskhe.json` by hand:

```
python tools/validate_nuskhe.py
```

It catches the mistakes that break things quietly: duplicate ids, `avoid_for` tags that
are not one of the seven real ones (a typo like `diabetes` for `diabetic` is silently
ignored at runtime, so the filter just stops protecting anyone), missing safety lines,
and entries with no keywords for the AI to match. It also warns when an ingredient list
mentions honey, milk or nuts but the entry is not tagged for it. Warnings are hints, not
rules - read them and decide.

## Try it without AWS

**Quickest look:** open `frontend/index.html` in a browser. With `API_URL` empty the
page runs in demo mode with a canned answer, so you see the full UI straight away.

**Better - run the real backend locally:**

```
python tools/local_demo.py
```

then open <http://localhost:8000>. No AWS account, no install, standard library only.

The safety filter, the emergency check, the nuskhe library and the card building are
the **real** `backend/lambda_function.py` - the same code that runs on Lambda. Only the
**Bedrock call is faked**: a keyword matcher stands in for the AI when choosing which
nuskhe fit. On real AWS, Nova Lite does that job and understands the question far
better. The voice-note tab needs real AWS and will say so.

Things worth trying:

| Ask | With | You get |
|---|---|---|
| dry cough and sore throat | nothing ticked | 4 remedies |
| the same question | **Diabetic** ticked | honey and ginger removed, with the reason |
| the same question | **Baby under 1** | nothing offered, told to see a doctor |
| I have chest pain | anything | no remedies at all, pointed to 112 |

`tools/local_demo.py` is a development tool. It is not part of the deployed
architecture.

## Deploy it

Everything in **US East (N. Virginia) / us-east-1**.

1. **Bedrock** — enable model access for *Amazon Nova Lite*.
2. **S3** — create a private bucket. Permissions → CORS → paste `docs/s3-cors.json`.
3. **DynamoDB** — create table `dadi-nuskhe-user`, partition key `id` (String).
4. **Lambda** — create `dadi-api` on Python 3.12.
   - Paste in `backend/lambda_function.py`.
   - **Add `nuskhe.json` as a second file at the function root.** The code reads it at
     import time; if it is missing, every request fails.
   - Deploy. Timeout 1 min, memory 256 MB.
   - Environment variables: `BUCKET` = your bucket, `TABLE` = `dadi-nuskhe-user`.
   - Attach to the execution role: `AmazonBedrockFullAccess`,
     `AmazonTranscribeFullAccess`, `AmazonS3FullAccess`, `AmazonDynamoDBFullAccess`.
   - Create a **Function URL**, auth type `NONE`, CORS: origin `*`, header
     `content-type`, method `POST`. Copy the URL.
5. **Test** — run `docs/lambda-test-event.json` in the Test tab. On a model access
   error, set `MODEL_ID` to `us.amazon.nova-lite-v1:0` (the cross-region inference
   profile).
6. **Frontend** — paste the Function URL into `API_URL` at the top of the script in
   `frontend/index.html`.
7. **Amplify** — zip the page with `index.html` at the top level. Amplify → Create new
   app → Deploy without Git → drag the zip → Save and deploy.

### Cost

Nova Lite, short Transcribe jobs and a handful of Lambda calls cost very little, and a
new AWS account starts with up to $200 in free credits. Set a small AWS Budgets alert
anyway — the Function URL is unauthenticated (see below).

## Known limitations

- **The endpoint is open.** Auth is `NONE` and the URL ships in the page's JavaScript,
  so anyone can call it. Fine for a hackathon demo; Cognito is the first thing we would
  add.
- **Anyone can save a card** to the shared library. Human review happens, but there is
  no account behind it.
- The library is 27 entries and regionally narrow — mostly North Indian winter.
- Remedies are traditional, not clinically reviewed.

## Tools we used

The initial codebase was generated with **Claude (Anthropic), via Claude Code**. We
reviewed it, corrected its safety logic, expanded the remedy library, deployed the AWS
infrastructure, and recorded the voice notes ourselves.

## Working together

**Before you touch a file:**

```
git pull
```

**When you are done with a change:**

```
git add .
git commit -m "say what you changed"
git push
```

Push small changes often. A commit every time something works is better than one big
commit at midnight.

**Stay in your own file and you will not get conflicts.** Git only gets confused when
two people change the same file at the same time.

| Who | Owns |
|---|---|
| Person 1 (AWS) | `backend/lambda_function.py` — keep it in sync with what is pasted into the Lambda console |
| Person 2 (content) | `backend/nuskhe.json`, `docs/draft-nuskhe-additions.json` |
| Person 3 (frontend) | `frontend/index.html` |
| Person 4 (docs) | `README.md`, `SUBMISSION.md`, everything else in `docs/` |

If you need to change someone else's file, tell them in the group chat first.

**Do not commit the Function URL.** Keep `API_URL = ""` in the repo. Person 3 pastes the
real URL only into the copy that gets zipped for Amplify. If you push it by accident,
say so — do not quietly delete it, because it stays in the git history.

**If git says your push was rejected,** someone else pushed first. Run:

```
git pull --rebase
git push
```

If it then reports a conflict, open the file it names. Git marks the clash with
`<<<<<<<`, `=======` and `>>>>>>>`. Delete those three marker lines, keep the text you
want, save, then:

```
git add .
git rebase --continue
git push
```

If that goes wrong and you are short on time, `git rebase --abort` puts everything back
the way it was.

## Disclaimer

Traditional home remedies for comfort, **not medical advice**. If you feel very unwell,
see a doctor.
