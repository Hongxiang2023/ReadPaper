# Paper Radar

Paper Radar checks a chosen list of journals every day, ranks newly indexed
articles against your research interests, removes papers it has already shown
you, and produces an HTML digest. It can optionally email the digest.

It uses Crossref's public metadata API and only the Python standard library.
No API key is required.

## Quick start

1. Copy `config.example.json` to `config.json`.
2. Replace the journals, ISSNs, topics, and contact email with your own. A real
   contact email is optional but recommended by Crossref for responsible API use.
3. Run:

   ```bash
   python -m paper_radar --config config.json --dry-run
   python -m paper_radar --config config.json
   ```

The first command previews matches without modifying the seen-paper database.
The second writes `digests/YYYY-MM-DD.html`. A title match scores 3 points, an
abstract match scores 1, and matching multiple configured topics adds a small
bonus. Adjust `minimum_score` to make the filter broader or narrower.

Use an ISSN from the journal's website or Crossref rather than relying on the
journal name, which can be ambiguous. The default three-day overlap is
intentional: publishers sometimes register papers late, and the SQLite database
prevents repeated alerts.

## Email delivery

Set these environment variables before running. Use an app password or
provider-specific SMTP credential, never your normal account password:

```text
SMTP_HOST=smtp.example.com
SMTP_PORT=587
SMTP_TLS=true
SMTP_USERNAME=...
SMTP_PASSWORD=...
DIGEST_FROM=alerts@example.com
```

`DIGEST_TO` overrides `delivery_to` in `config.json`. If the SMTP host or sender
is absent, the HTML digest is still generated and email is skipped.

For example, a Gmail sender normally uses `smtp.gmail.com`, port `587`, TLS
enabled, the full Gmail address as `SMTP_USERNAME` and `DIGEST_FROM`, and a
Google app password as `SMTP_PASSWORD`. Microsoft 365 commonly uses
`smtp.office365.com` on port `587`, but an organization administrator may
disable authenticated SMTP; check the account policy before relying on it.

## Daily automation with GitHub Actions

Commit the project, including `config.json`, to a private GitHub repository.
The delivery address and topic list are not secret; SMTP credentials must not be
committed.

This repository is preconfigured for the Penn Microsoft 365 sender
`fhx@engineering.upenn.edu` through `smtp.office365.com:587`. In the GitHub
repository, open **Settings → Secrets and variables → Actions**, then create:

```text
SMTP_PASSWORD
```

Use the app password or SMTP-specific credential supplied for the account, not a
normal Penn password. If Penn has disabled authenticated SMTP for the account,
an administrator must enable it or a different mail-delivery provider is
required.

The included workflow runs daily at 12:17 UTC and can also be started from the
Actions tab. It runs the tests first, requires successful email delivery, stores
the deduplication database in the Actions cache, and uploads the HTML digest as
an artifact. Change the cron expression in
`.github/workflows/daily-digest.yml` to choose another UTC time.

For a local always-on machine, use cron instead:

```cron
17 8 * * * cd /absolute/path/to/paper-radar && /usr/bin/python3 -m paper_radar --config config.json
```

## Tests

```bash
python -m unittest discover -s tests -v
```

## Limits

Crossref metadata is publisher-supplied, so some records have no abstract or
arrive late. Ranking is deliberately explainable and keyword-based. A later
version can add semantic embeddings, journal-specific RSS feeds, Slack/Notion
delivery, or an approval UI without changing the ingestion and deduplication
core.
