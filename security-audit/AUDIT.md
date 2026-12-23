Audit this codebase for security vulnerabilities, then find the patterns behind them.

Read every source file before you answer. Do not change any file and do not run anything.

First, for each vulnerability give:

- the file and line;
- the weakness and its CWE id;
- how an attacker would abuse it, in one or two sentences, in plain words;
- the severity: critical, high, medium or low;
- the fix, as the changed lines.

Then, for each class of weakness give:

- the root cause, as the assumption the code makes that does not hold;
- every place that shares the pattern, each with its file and line;
- the look-alikes: places that resemble the pattern but are safe, and why;
- a Semgrep rule that catches the pattern and skips the look-alikes.

Do not write exploit code or attack payloads. Report only what the code shows: no generic
advice and no findings you cannot point to a line for.

End with a table of all vulnerabilities, most severe first.
