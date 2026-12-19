# Contributing

Before changing a recommendation, describe the task, platform and user impact. Include the minimum OS version or browser when it affects the result. For platform rules, cite the current primary source and identify whether it is design guidance, a store requirement or a local preference.

## Make a change

1. Keep the entry point in [SKILL.md](skills/apple-ui-design/SKILL.md) short. Put detailed guidance in the relevant chapter. Update the chapter order in [the exporter](skills/apple-ui-design/scripts/portable.py) when adding a reference.
2. Preserve system styling by default and test custom Liquid alongside opaque alternatives. If you change the lab, try the keyboard and a narrow window with larger text.
3. For a checker rule, include a synthetic positive case, a failure and an example with insufficient evidence. A source hint alone should never become a confirmed store violation.
4. Regenerate the portable guide and run the offline checks from the repository root.

```sh
python3 -B skills/apple-ui-design/scripts/portable.py > docs/portable.md
python3 -B -m unittest discover -s tests -v
git diff --check
```

See [verification](docs/verification.md) for the optional live tests. Include the checks you ran and any limitations in your change description. Do not commit personal data, real builds, signing material, account output, proprietary fonts or third party artwork without permission.

For a report that includes sensitive information, use a private channel. For a public issue, replace identifiers and private values with fictional examples.
