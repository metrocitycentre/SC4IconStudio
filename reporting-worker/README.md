# Reporting service

The desktop client starts a challenge, opens the service's verification page in the system browser, checks its status, and submits only after review and verification. The service emails a confirmation link. The recipient must explicitly confirm before GitHub issue creation. Email is excluded from the public issue.

## Local development

Run `python reporting-worker/mock.py` from the project root. Set the reporting service URL in Settings to `http://127.0.0.1:8765`. The mock simulates verification and email confirmation locally. It does not send email or create GitHub issues. Restart the mock to clear its in-memory data.

## Deployment preparation

The Worker is an undeployed starting point. Review and security-test it before public deployment.

1. Create a Cloudflare account, a private R2 bucket and a Worker route with HTTPS. Update the bucket name and repository in `wrangler.toml`. Configure a Turnstile widget for the Worker hostname.
2. Set Worker secrets with Wrangler for `TURNSTILE_SECRET`, `TURNSTILE_SITE_KEY`, `RESEND_API_KEY`, and `GITHUB_TOKEN`. Set `EMAIL_FROM` to a verified sender. Use a narrowly scoped GitHub token with Issues write access to the target repository.
3. Deploy with `npx wrangler deploy` from this directory after reviewing the configuration. The Durable Object stores short-lived sessions and rate counters. Its alarm removes expired records and associated private R2 objects.
4. Configure the HTTPS origin in application Settings. Test challenge, email delivery, confirmation, issue creation, retry and attachment retrieval on a staging repository before public use.

Attachments stay private in R2. The issue contains a reference ID for a maintainer to locate the corresponding objects. Add a protected maintainer retrieval workflow and a retention policy before production. Confirmation expires after 24 hours. The worker creates issues directly through GitHub's API; GitHub Actions is not used as an unauthenticated endpoint.

The local mock and worker do not establish that live email, Turnstile, R2 or GitHub integration has passed. Those require provisioned services and credentials.
