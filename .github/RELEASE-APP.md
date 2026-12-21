# Release GitHub App

The package version jobs in `release.yml`, `doc-coauthoring.yml` and
`working-backwards.yml` push `plugin-release/*` branches, open or update Version
PRs and publish releases as a GitHub App (SPEC-0076). A pull request opened with
the default `GITHUB_TOKEN` gets check suites with no jobs. A pull request opened
by the App runs its checks normally.

Each version job first checks that both settings below exist. It then exchanges
them for a short-lived token with `actions/create-github-app-token`, and uses that
token for checkout, `git push` and `gh`. If a setting is missing, the job fails and
names the missing setting. If the token exchange fails, the job fails too. It
never falls back to `GITHUB_TOKEN`.

## One-time setup

Do these steps before merging a change that adds the App token to the workflows.
Otherwise, the next version job fails by design.

1. Open **Settings → Developer settings → GitHub Apps → New GitHub App** on the
   account that owns this repository.
2. Enter any unique name, for example `skills-release-<owner>`. Use the
   repository URL as the homepage URL.
3. Under **Webhook**, clear **Active**.
4. Under **Repository permissions**, set:
   - **Contents**: Read and write
   - **Pull requests**: Read and write
   - Leave every other permission at **No access**. **Metadata** stays
     Read-only automatically.
5. Under **Where can this GitHub App be installed?**, choose **Only on this
   account**. Create the App.
6. On the App page, note the **App ID**. Under **Private keys**, choose
   **Generate a private key**. A `.pem` file downloads.
7. Choose **Install App** and install it on this account. Choose
   **Only select repositories** and select only this repository.
8. In this repository, open **Settings → Secrets and variables → Actions**:
   - **Variables** tab → **New repository variable**: name `RELEASE_APP_ID`,
     value the App ID. This is a Repository variable, not a secret.
   - **Secrets** tab → **New repository secret**: name
     `RELEASE_APP_PRIVATE_KEY`, value the full contents of the `.pem` file,
     including the `BEGIN` and `END` lines. This is a Repository secret.
9. Delete the local `.pem` file after you have saved it as the secret.

## Check that it works

After the change is merged, the next Release run on `main` opens or updates a
Version PR. The PR author is `<app-name>[bot]`. Its Release, Doc coauthoring and
Working backwards checks run real jobs without a manual approval or rerun.

## Rotate or replace the key

Generate a new private key on the App page and replace the
`RELEASE_APP_PRIVATE_KEY` secret. Then delete the old key on the App page. If the
App is uninstalled or deleted, the version jobs fail until you complete the
setup again.
