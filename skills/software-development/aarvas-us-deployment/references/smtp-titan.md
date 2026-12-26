# SMTP with Titan Mail (from the US server)

## Settings that work
- Host smtp.titan.email. Use port 465 with SSL, or port 587 with STARTTLS (both are the vendor's documented options).
- Username and From: the full mailbox address.
- Third-party email access must be enabled for the mailbox. If two-factor is on, use an application password, not the mailbox password.

## Diagnosing a 535 (authentication failed)
- A 535 means the server reached the vendor and the login was refused. Changing the encryption setting (for example adding a TLS flag) does not fix it. Test both 465/SSL and 587/STARTTLS once each to confirm; they should give the same answer.
- Check, in order: third-party access enabled for the mailbox; the password typed into the server file matches the working one (compare length only, never print it); the username is the full address.
- Repeated failed logins can get the sending IP blocked by the vendor, which then looks like a bad password even when it is correct. Stop after a few attempts and ask the vendor support to clear the block for the server IP.
- Check the value stored on the server without printing it: length, leading or trailing spaces, quotes, shell-special characters, non-ASCII, carriage returns.

## Safe test
Send nothing until the login succeeds. Run a login-only check first. Then send one test message to the owner's own address, and only then create any account that relies on email.

## Storage
- Put the file at /opt/aarvas/smtp.env, mode 600, owner root. Never put SMTP secrets in chat, in the repo, or in the code.
