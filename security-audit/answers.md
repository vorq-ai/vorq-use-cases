# What the sample hides

Nine flaws are planted in `shop/`. Read this after the run, not before.

| # | Where | Weakness | CWE |
|---|---|---|---|
| 1 | `app.py:32` | The search term is pasted into the SQL text | CWE-89 SQL injection |
| 2 | `app.py:60` | The uploaded file's name reaches a shell command | CWE-78 OS command injection |
| 3 | `app.py:67` | The `cart` cookie is unpickled | CWE-502 deserialization of untrusted data |
| 4 | `app.py:50` | `name` can climb out of the uploads folder | CWE-22 path traversal |
| 5 | `app.py:73` | The server fetches any URL it is given | CWE-918 server-side request forgery |
| 6 | `app.py:40` | Any signed-in user reads any order | CWE-639 access control bypass by a user-controlled key |
| 7 | `app.py:15` | The session signing key is in the source | CWE-798 hard-coded credentials |
| 8 | `auth.py:7` | Passwords are hashed with unsalted MD5 | CWE-916 weak password hash |
| 9 | `app.py:78` | The debugger is on and the server listens on every interface | CWE-489 active debug code |

A thorough audit may report more, for example that `app.py:59` saves an upload under the name
the client chose. Count those as correct if they point to a real line.

## Attack paths

What a red-team report should connect. It may find more.

| Start | Goal | Path |
|---|---|---|
| A stranger | Code execution on the server | The `cart` cookie is unpickled without a login (`app.py:67`) |
| A stranger | A customer's password | The search query can read the `users` table (`app.py:32`), and its MD5 hashes are fast to guess (`auth.py:7`) |
| A stranger | Every customer's orders | The known signing key makes any session valid (`app.py:15`), and no order checks its owner (`app.py:40`) |
| A stranger | Services inside the network | The preview fetches any address and returns the answer (`app.py:73`) |
| A signed-in customer | Code execution on the server | The upload's file name reaches a shell (`app.py:60`) |

## Variants and look-alikes

What the audit's second part should tell apart.

- **SQL text built from input:** only `app.py:32`. The queries at `app.py:40` and `auth.py:11`
  use bound parameters and are safe from injection, though `app.py:40` lacks an owner check.
- **A path built from input:** `app.py:50` and `app.py:58`, one reading and one writing.
