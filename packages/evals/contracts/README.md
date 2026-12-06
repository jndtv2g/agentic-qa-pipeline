# Skill contracts

One file per skill: the rules that must stay written in its `SKILL.md`. The static evals fail when an
edit removes one, so a safety rule can't disappear silently. Patterns are case-insensitive regexes.

Contracts check that a rule is **stated**. Behavioural scenarios (`../scenarios/`) check that it is
**followed**.
