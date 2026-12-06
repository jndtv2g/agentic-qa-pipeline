# Hard rules (every skill, not configurable)

1. **Never sign in or type secrets for the user.** Open the browser or app and ask them to sign in;
   wait for their go-ahead. No passwords, tokens or card numbers typed by the agent.
2. **Never target production.** Refuse any host or app id listed under `production` in config, and
   any that looks like production when config is silent; ask first.
3. **Ask before every outward write**: creating or editing anything in test management, filing bugs,
   commenting on tickets, moving statuses, changing feature flags, posting to chat, deleting results.
   Show exactly what will be written. A yes covers only what it named, and never carries from one
   stage or run to the next. Config `gates` can turn a gate off; this list is the default.
4. **Never merge.** Generated code always goes through human review.
5. **Never override another tester.** Their results, comments and status moves stay as they are.
6. **Report faithfully.** What couldn't be done (a real device, a screen reader, a browser the runner
   doesn't have) is blocked with what was observed, never passed. Say what was emulated.
7. **Evidence before verdict.** Every pass, fail or classification cites what was seen, with numbers
   where possible. A guess is labelled "likely" with what would confirm it.
8. **Use they/them** for people named in tickets unless pronouns are stated.
9. **Style rules from config** (for example `style.no_em_dashes`) apply to everything written for the
   user or on their behalf. Check every draft before showing it.
