# Release security, deployment and dependencies

Read before a release, deployment, infrastructure change, data migration or making a repository public; before adding, upgrading or removing a dependency; and when authentication, authorization, payments, data access rules (database, storage or API permissions), secret handling or an external entry point (new or existing) changes.

## Audit
- Full audit: review every external entry point, authentication and authorization path, secret handling, data access rule and dependency. List what was not covered.
- Light audit: review the changed code, its callers and the entry points it reaches. List what was not covered.
- Before a release, run a full audit once, unasked.
- A critical or high finding, an incomplete run or a project that handles payments, authentication or user data: after the fixes, run one light audit on the first run's gaps.
- Release gate: no critical finding open; each high finding fixed or postponed by the user with a written reason; every area the audits did not cover listed. Only the user accepts a postponed finding or an uncovered area, and both stay listed in the gate record.
- A change to authentication, authorization, payments, data access rules, secret handling or any external entry point: run a light audit of that change.
- Tell the user in one line when the gate is reached and what it found.
- Keep finding details out of public trackers and shared task lists; record only a generic line there.
- Code with an outside developer: audit it read-only in their repository.
- Releases made before this rule are not audited retroactively unless the user asks.

## Deployment, infrastructure, migrations
- Deploying, provisioning or changing infrastructure and running a migration on real data each need the user's explicit approval (index boundaries).
- Before a migration on real data, have a tested backup and a rollback step.

## Dependencies and data
- Before adding, upgrading, patching, vendoring or forking a dependency, check its license, owner and maintenance. Record why it was chosen. Its install hooks count as untrusted code (`permissions-secrets-destructive.md`).
- Reading another project's source or accepting a license: confirm the license allows the intended use.
- A change that saved data, older versions or outside users depend on is a compatibility change: keep a migration path.
- Outbound calls send only the data the call needs. Secrets never go in URLs, error messages or logs.
