# The rules for the code

They hold for all the code written in a run, by you or by an agent. **When two rules conflict: security first, then correctness, then simplicity, then speed.** The rules of the project and of the user come first; when one of them lowers security, say so and ask before you follow it. A small task skips rules 1 and 2, and the design in the report.

## Design

1. **Ask four questions before writing**, and answer them in a few lines. What are we building, and for whom? What can go wrong, through what comes from outside (input, files, URLs, other services) or through what we touch (access, money, personal data, secrets)? What do we do about it? And at the end: did we do enough? Never guess who is allowed to do what: if neither the request nor the code says it, ask the user.
2. **Compare designs, then write down the choice.** Start from the pattern the project already uses for this kind of problem. If there is none, compare two or three, the plainest included: what each protects, what it costs, what it makes hard to change. Take the simplest one that is safe, and write it down before the code:

   ```text
   Design: <pattern>, in <place>, because <reason>.
   Rejected: <other design, or none>, because <reason>.
   Main risk: <what could go wrong>, stopped by <protection>.
   ```

3. **A pattern must solve a problem we have today**, not one we might have later.
4. **Make the mistake impossible rather than caught.** Each protection lives in one place that every path goes through. Types and states cannot hold a wrong value.

## Simplicity

5. **Simple code, in this order:** it passes the tests, it says what it means, it repeats nothing, it has as few parts as possible. When a protection makes the code heavy, move it. Never remove it: security comes before simplicity.
6. **One change does one thing.** Nothing that was not asked for. Reuse what the project and its framework offer before you add anything.

## Security

7. **Access: refuse by default.** Check where the caller cannot change it (the server, when there is one), at every request, that this person may do this to this very object. Being logged in is not enough. Never trust an id, a price, a role or a status sent by the client. People and programs get the least rights they need.
8. **Outside input: check it, never paste it.** Check type, length, format and range at the entrance. Never build a query, a command, a path, a URL or HTML by joining text that comes from outside: use parameters, the framework's escaping, a fixed list of folders and hosts.
9. **No secret in the code, the tests, the logs, the commits or an answer.** A password, a key or a token is named (variable, file, line), and its value is never copied.
10. **Proven libraries, and few of them.** Login, passwords, tokens and encryption are never our own work. Any other dependency is well known, checked to exist, and fixed to a version.
11. **Errors refuse and reveal nothing.** On a failure, the answer is no. The log gets the detail, without secrets or personal data. The person gets a plain message. No error is swallowed.
12. **Limits on everything that can be repeated or made huge:** login attempts, codes, uploads, lists, waiting time.
13. **Money is exact and traced.** Whole minor units or decimals, never floats. One transaction. The same request twice has one effect. A record says who did what.

## Proof

14. **Tests come with a change of behaviour, and attack it where rules 7 to 13 apply:** someone else's object, no login, the wrong role, malformed input, the same request twice. A test that still passes without the protection proves nothing. Never turn off a test, a type check or a lint to pass.
15. **Look for problems in your own diff, then fix them.** Run the project's tests, types, lint and security tools.
16. **The user decides when the need is unclear, and for what is hard to undo**, unless the request already asks for it: changing a schema or a public API already in use or the way people log in, adding a dependency or a service, a migration that can lose data, using real secrets or production data, weakening a protection. An agent that cannot ask returns the question. When nobody can answer, take the safest choice that is easy to undo, say so in the report, and leave the rest undone. For everything else, go on without waiting.

The report gives the design, the protections with the test that covers each, and any flaw that was already there.
