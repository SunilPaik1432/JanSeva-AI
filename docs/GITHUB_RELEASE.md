# JanSeva AI 6.0.0 RC2 local candidate

Use the verified source ZIP as the basis for a clean GitHub import. Keep the working repository and its history intact. Exclude local evidence, backups, exports, secrets and real records. No GitHub or hosting operations have been performed.

## Release notes

The workflow runner now supports cooperative cancellation, deadlines and continuation after a human decision. A replay requests its own approval. Chat personalization starts off. Profile fields stay in local eligibility processing. The business workspace compares bank statement rows against cash ledger entries and projects three closing balances. Duplicate amounts on the same day require review.

## Operator steps after authorization

1. Verify the ZIP against its adjacent SHA-256 file with Get-FileHash. Extract into a new empty directory. Review both environment templates and the GitHub Actions workflow. Keep real secrets in provider settings.
2. Create an empty private repository under the intended owner. From the extracted directory run the following only after authorizing a new repository and push.

```powershell
git init -b main
git add -- .
git diff --cached --stat
git diff --cached --check
git commit -m "Prepare JanSeva AI 6.0.0 RC2 candidate"
git remote add origin https://github.com/OWNER/REPOSITORY.git
git push -u origin main
```

3. Follow [the deployment guide](../deployment/FREE_TIER_DEPLOYMENT.md). Do not upload the local PostgreSQL volume. Review usage limits before enabling any cloud workflow.
4. With disposable accounts, verify sign-in, reload, a denied cross-account request and a document download after host restart. Confirm no real private document depends on ephemeral storage. Keep the repository private until these checks and source review are complete.

## Demo sequence

Use the isolated local demo. Show density surviving reload, a workflow awaiting approval, a cancelled replay and an approved continuation. In Business Insights compare synthetic signed statement amounts, including a duplicate. Show the unmatched IDs and projected cash. End in a new Copilot session with personalization unchecked and show the actual model label. Do not include credentials, account details or production data in the recording.
