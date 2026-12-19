# Person 1 — AWS deployment checklist

Everything goes in **US East (N. Virginia) / us-east-1**. Check the region dropdown in
the top right of the console before every step. Most "it doesn't work" problems are
actually "I was in the wrong region".

Budget about an hour the first time. Tick each box as you go.

---

## 0. Before you start (10 min)

- [ ] AWS account created at `aws.amazon.com` (needs a card; you will not be charged)
- [ ] Signed in to the console
- [ ] **Region set to US East (N. Virginia)** — top right dropdown
- [ ] Budget alert: https://console.aws.amazon.com/billing/home#/budgets → Create budget
      → Cost budget → $5 monthly → your email. Do this now, not later.
- [ ] Credits visible: https://console.aws.amazon.com/billing/home#/credits

Student verification is separate and everyone does their own:
Builder Center, mandatory, free, ~2 minutes.

---

## 1. Bedrock model access (5 min) — DO THIS FIRST

This is the single most likely thing to block you, and it can take a few minutes to
come through, so start it before anything else.

- [ ] Go to https://us-east-1.console.aws.amazon.com/bedrock/home?region=us-east-1#/modelaccess
- [ ] Find **Amazon Nova Lite** → Enable / Request access → submit
- [ ] Wait until it says **Access granted** (usually fast for Amazon's own models)

Do not move on until this says granted.

---

## 2. S3 bucket (5 min)

Only the voice-note feature needs this, but set it up now.

- [ ] S3 → Create bucket
- [ ] Name: must be globally unique, lowercase, no spaces.
      Try `dadi-nuskhe-<yourteamname>-2026`
- [ ] Region: **US East (N. Virginia)** — same as everything else
- [ ] Leave "Block all public access" **ON** (the app uses signed URLs, not public files)
- [ ] Create
- [ ] Open the bucket → **Permissions** tab → scroll to **Cross-origin resource sharing
      (CORS)** → Edit → paste the contents of `docs/s3-cors.json` → Save

**Write your bucket name down.** You need it in step 4.

---

## 3. DynamoDB table (3 min)

- [ ] DynamoDB → Tables → Create table
- [ ] Table name: `dadi-nuskhe-user` (exactly this)
- [ ] Partition key: `id`, type **String**
- [ ] Leave all default settings → Create table

---

## 4. Lambda (20 min) — the big one

- [ ] Lambda → Create function → **Author from scratch**
- [ ] Function name: `dadi-api`
- [ ] Runtime: **Python 3.12**
- [ ] Create function

### 4a. The code

- [ ] In the **Code** tab, open `lambda_function.py` and delete everything in it
- [ ] Paste the entire contents of `backend/lambda_function.py`
- [ ] **File → New File → save it as `nuskhe.json`** at the top level, next to
      `lambda_function.py` (NOT in a folder)
- [ ] Paste the entire contents of `backend/nuskhe.json` into it
- [ ] Click **Deploy** (orange button). Nothing is saved until you do.

> **This is failure point number two.** The code reads `nuskhe.json` the moment the
> function starts. If the file is missing, misspelled, or inside a folder, *every*
> request fails — not just some. If your test later says `FileNotFoundError` or
> `Runtime.ImportModuleError`, come back here.

### 4b. Settings

- [ ] **Configuration → General configuration → Edit**
- [ ] Timeout: `1 min 0 sec` (default is 3 seconds — too short, it will fail)
- [ ] Memory: `256 MB`
- [ ] Save

### 4c. Environment variables

- [ ] **Configuration → Environment variables → Edit → Add**

| Key | Value |
|---|---|
| `BUCKET` | your bucket name from step 2 |
| `TABLE` | `dadi-nuskhe-user` |

- [ ] Save

### 4d. Permissions

- [ ] **Configuration → Permissions** → click the **Role name** link (opens IAM)
- [ ] **Add permissions → Attach policies**, add all four:
  - [ ] `AmazonBedrockFullAccess`
  - [ ] `AmazonTranscribeFullAccess`
  - [ ] `AmazonS3FullAccess`
  - [ ] `AmazonDynamoDBFullAccess`

These are broader than production should use. Fine for a weekend demo; we say so in
the README.

### 4e. Function URL

- [ ] Back in Lambda → **Configuration → Function URL → Create function URL**
- [ ] Auth type: **NONE**
- [ ] Tick **Configure cross-origin resource sharing (CORS)**
  - Allow origin: `*`
  - Allow headers: `content-type`
  - Allow methods: `POST`
- [ ] Save
- [ ] **Copy the URL** (looks like `https://xxxxx.lambda-url.us-east-1.on.aws/`)

---

## 5. Test it (5 min)

- [ ] Lambda → **Test** tab → Create new event
- [ ] Event name: `ask`
- [ ] Paste the contents of `docs/lambda-test-event.json` into the event JSON box
- [ ] Save → **Test**

**Working looks like** `"statusCode": 200` and a body containing `reply`, `cards`,
`skipped` and `disclaimer`, with at least one cough or sore-throat remedy in `cards`.

### When it isn't working

| What you see | What it means | Fix |
|---|---|---|
| `FileNotFoundError: nuskhe.json` or `Runtime.ImportModuleError` | the JSON file is missing from the function | redo step 4a |
| `AccessDeniedException` on `bedrock:InvokeModel` | model access not granted | redo step 1, check region is us-east-1 |
| `ValidationException` about the model id | Nova needs the cross-region inference profile | Configuration → Environment variables → add `MODEL_ID` = `us.amazon.nova-lite-v1:0` → Save → test again |
| `Task timed out after 3.00 seconds` | timeout never got changed | redo step 4b |
| `AccessDeniedException` on dynamodb or s3 | a policy is missing | redo step 4d |
| 200 but `cards` is empty | the model matched nothing — try the exact test event text before worrying |

### If the matching is poor

Nova Lite only has to do one job: read the catalogue of `{id, name, helps_with}` and
pick up to four ids. It is more than good enough for that, and it is very cheap. Try
these **in order** — the first two are free and usually enough:

1. **Check the `helps_with` keywords first.** If "khansi" returns nothing, the gap is
   almost always a missing keyword in `nuskhe.json`, not the model. Add it and
   re-upload. This fixes most bad matches.
2. **Try the question in plain English.** If English works and Hinglish doesn't, it is
   a keyword problem, not a model problem — go back to step 1.
3. **Only then consider a bigger model.** `MODEL_ID` is an environment variable
   (step 4c), so swapping is one console field and a **Save** — no code change.

> **If you think you might want to swap, request the access tonight.** Bedrock model
> access is granted per model, and that grant is the one thing in this build with a
> waiting period. Go to Model access and request **Nova Pro** (and a Claude model, if
> you want the option) *now*, alongside Nova Lite. Costs nothing to be approved for a
> model you never use. You cannot do this at 9pm tomorrow.
>
> To get the exact model id, open **Bedrock → Model catalog**, click the model, and
> copy the id shown there. Do not guess it and do not copy one from a blog — the
> Bedrock id format is not the same as the one in Anthropic's own SDK docs, and a
> wrong id gives you a `ValidationException` that looks like a permissions problem.

**Our recommendation: keep Nova Lite.** The architecture caps how much a better model
could help — it returns ids, not text, so a smarter model gives you slightly better
matching and nothing else. Spend the time on keywords instead.

---

## 6. Hand over (2 min)

- [ ] Send the **Function URL** to Person 3 — they paste it into `API_URL` at the top
      of the script in `frontend/index.html`, then deploy to Amplify
- [ ] Tell the team in the group chat that the backend is live
- [ ] Keep the Lambda **Monitor** tab open during the demo recording so you can see
      errors as they happen

---

## 7. Tonight's go/no-go — Saturday, before anyone sleeps

**Submission closes midnight IST Sunday 20 December.** That is one day. Make this
call tonight as a team, out loud, and write the decision in the group chat.

**The question:** is the voice feature (record → S3 → Transcribe → draft card) working
end to end, on the deployed app, with a real audio file?

- [ ] **Yes, it works** → keep it. Record section 6 of the video script tomorrow.
- [ ] **No, or "almost"** → **cut it tonight.** Do not spend Sunday on it.

### If you cut it

Cutting is a legitimate choice and costs you very little. Do this:

- [ ] Hide the second tab in `frontend/index.html` (Person 3 — one line, don't delete
      the code; it stays in the repo as built-and-shelved)
- [ ] Delete **section 6** from `docs/VIDEO-SCRIPT.md` and give those 16 seconds to
      section 4, the safety filter — which is the part that actually wins
- [ ] In `SUBMISSION.md`, move voice from what it *does* to **"What's next"**
- [ ] Say nothing about it in the video. A feature you never mention is not a missing
      feature

### Why cutting is safe

Your project does not win on the voice feature. It wins on the safety filter — same
question, different person, different answer, with the reason shown. That demo needs
Lambda, Bedrock and the library, all of which work. Voice is a nice second act, and a
broken second act on camera is worse than no second act.

**What you must not cut:** the AWS console shots in section 5. The Rules require the
video to *show* AWS, so those are scored, not optional.

---

## Notes

- The Function URL is unauthenticated and ends up visible in the web page's
  JavaScript. That is a known, documented limitation — not something to fix tonight.
  The $5 budget alert from step 0 is your safety net.
- Do not paste the Function URL into the public repo, the writeup, or the video.
- If you need to change the code later: edit in the Lambda console, click **Deploy**
  again, and keep `backend/lambda_function.py` in the repo in sync by hand.
