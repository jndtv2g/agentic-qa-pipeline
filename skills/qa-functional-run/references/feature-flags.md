# Feature flags

Many features are behind flags targeted per user, project or organisation. Before marking a case
blocked because a feature is missing, check whether a flag controls it and whether the test account
is in it. Calls are in the `flags` provider note (`providers.flags` in config; `none` means skip
this and ask the user).

## How to look

1. Find the flag: by key, name or description (descriptions often name the owner and the ticket).
   Match it to the feature the case needs.
2. Read the **full** conditions, not a summary: list queries often truncate the filter JSON.
3. Work out what the conditions match on: a user, a project or org id, a group property set by an
   in-app "labs" or "early access" toggle, a percentage rollout.
4. Find which user, project or org the test account actually used (recent events for the test user,
   or the app's settings page).

## What to tell the user

Name the flag, the condition set to edit, and the exact id to add, and be clear which id is which
(a project id and an org id are easy to mix up). The user edits the flag, not you. After they save,
reload the app and check the feature shows, then carry on.

## Not every gap is a flag

Some features are org settings, plan entitlements or need data first (for example a recording that
must exist before its page can be tested). Say which, and suggest who to ask.
