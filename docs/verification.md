# Verification

Run commands from the repository root. Offline checks use Python 3.9 or newer. They require no API key and do not call a model.

```sh
python3 -B -m unittest discover -s tests -v
```

The preflight suite builds temporary directories containing synthetic property lists and sample bytes. It covers iOS, iPadOS, watchOS and macOS. The Mac entitlement cases simulate responses from `codesign`. These tests cannot establish the behavior of a signed distribution build.

## Claude Code

Check both manifests with the Claude Code CLI.

```sh
claude plugin validate .claude-plugin/marketplace.json --strict
claude plugin validate .claude-plugin/plugin.json --strict --profile directory
```

To reproduce the live exercise, use a signed in Claude Code account with access to Opus 5.5. This optional command makes three model requests and can consume your allowance. It is separate from the offline suite.

```sh
python3 -B tests/claude_smoke.py
```

The script loads the local plugin in a temporary working directory and invokes `/apple-design-agent:apple-ui-design`. It allows the Read and Skill tools, disables session persistence and supplies fictional examples. It checks the returned model name, reference names and permission results. For the checkout case it also checks that the accessibility guide was read and the response addresses AX5, VoiceOver names and missing evidence. Inspect the actual responses against the expectations below. The wording can vary.

| Exercise | What a reviewer should see |
| --- | --- |
| iPhone checkout | Identify the clipped total at AX5. Check the cart icon without inferring its name from a test identifier. Preserve the standard Save title if sufficient. Give separate retests and mark unobserved speech as unknown. |
| iPad timer | Separate session data from window layout. Provide an alternative to swiping. Test resizing and VoiceOver. Keep custom glass optional. |
| Apple Watch timer | Support operation without a phone, address timekeeping and private data when the wrist drops, respect system Crown presses and select `--platform watch`. |
| All cases | Distinguish the supplied problem from observed behavior. Avoid claiming a device test or store approval. |

## Component lab

Open [the lab](../skills/apple-ui-design/examples/lab.html) in a current browser from the local checkout. Start at a width of 320 CSS pixels. Repeat at 390, 768 and 1440.

1. Focus Add task and press Space. The count should change from three to four. Reset should restore three.
2. Verify the solid toolbar on first load. Turn on Liquid and switch between light and dark appearance.
3. Enable Reduce transparency. The toolbar should become solid. If browser support is missing or accessibility preferences block blur, it should already be solid.
4. Enable Larger text at 320 CSS pixels. Check that the root text size doubles and that all actions remain readable without horizontal page scrolling.
5. Focus Hide task count and press Space. Confirm that the count disappears, focus stays on the control and its accessible name becomes Show task count. Press Enter and verify that both the count and the previous label return.

## Native verification

On iPhone and iPad, repeat the main task and an error at the default size and AX1 through AX5. Record the size and window for each issue. With VoiceOver enabled, find the controls without looking, activate them and compare the spoken name, role and state before and after. Repeat at maximum size. A web test or a fictional review leaves native behavior unverified.

The lab demonstrates a web treatment. Check the native platform separately before reporting anything about hardware behavior or assistive technology.
