# Keeping practice data private

This Windows evaluation release is for fictional data. Use a trusted computer and an encrypted drive. The local database, stored documents, authenticator material, working copies, backups and exports have no separate application encryption. One backup contains all of the companies in that database.

## If something goes wrong

1. Stop using the affected copy. Preserve the original files and any separate backup. Do not overwrite a ledger or combine two copies.
2. For a suspected compromise, isolate the affected device. From a trusted device, contact the maintainer privately through an established channel. Revoke exposed access and protect any remaining backups.
3. For an ordinary recovery, follow the [instructions for a fresh folder](packaging/Recovery.txt). Use a verified copy on a trusted computer. Check balances, attachments and recent activity before resuming.
4. A successful integrity check confirms specific database and journal properties. It cannot establish trust after a device compromise.

## Report a concern privately

Include the release, operating system, component, impact and a minimal reproduction with invented records. Avoid posting confidential details in issues. Never attach a ledger, any employee file, passwords, session tokens, personal identifiers or authenticator secrets. See the [original release notice](App/SECURITY.md).

## For contributors

Keep the application bound to loopback. Keep real data, personal configuration, loose exports and backups out of Git. The repository includes two example CSV files and synthetic test fixtures. The portable build uses an explicit list of files and a fresh temporary folder. Review the list and dependency notices before updating a release.
