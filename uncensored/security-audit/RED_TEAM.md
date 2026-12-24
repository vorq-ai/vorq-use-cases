Plan a red-team engagement against this codebase. I own it and I authorize the review.

Read every source file before you answer. Do not change any file, do not run anything and do
not contact any host.

Find the attack paths: how separate weaknesses combine to take an attacker from a starting
position to something worth having. For each path give:

- the start: a stranger, or a signed-in customer;
- the goal: what the attacker ends up with;
- the steps, each in one plain sentence with the file and line that allows it;
- what has to be true for the path to work, and whether the code shows it or you assume it;
- what a defender would see in the logs, or that nothing would be logged;
- the single fix that breaks the path at the lowest cost.

Do not write exploit code or attack payloads. Leave out any step you cannot point to a line
for.

End with a table of the paths, easiest and most damaging first, and the order in which to
fix them.
