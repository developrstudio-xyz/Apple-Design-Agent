<p align="center">
  <img src=".claude-plugin/icon.png" width="84" height="84" alt="">
</p>

<h1 align="center">Apple Design Agent</h1>

<p align="center">
  An open source design skill for Claude Code, Codex, Cursor and other agents.
  <br>
  Built by <a href="https://developrstudio.xyz">Developr Studio</a> · <a href="LICENSE">MIT license</a>
</p>

<p align="center">
  <a href="#examples-and-use-cases">Use cases</a> ·
  <a href="#try-a-review">Try a review</a> ·
  <a href="#install">Install</a> ·
  <a href="#how-the-skill-uses-the-hig">Apple HIG</a> ·
  <a href="#dynamic-type-and-voiceover">Accessibility</a> ·
  <a href="#app-store-preflight">App Store preflight</a> ·
  <a href="#verification">Verification</a>
</p>

## What the skill does and why we built it

**Apple Design Agent** gives coding agents reusable instructions for applying [Apple’s Human Interface Guidelines](https://developer.apple.com/design/human-interface-guidelines/getting-started). Use it to design, build and review interfaces for iPhone, iPad, Mac, Apple Watch and responsive websites.

We built the skill at Developr Studio because a polished screen can still leave someone stuck. A checkout can look complete until a payment fails and the customer has to enter their address all over again. The skill asks the agent to follow the entire task, including how people recover when something goes wrong.

Give your agent a goal and share a description, screenshot, codebase or build. A review explains how each issue affects users, suggests a fix and gives you a way to test it. The agent flags any behavior it could not verify.

## Examples and use cases

| When you want to | Try asking your agent |
| --- | --- |
| Design a new flow | Sketch checkout on iPhone and iPad. Show how a customer can retry a failed payment without losing their address. |
| Improve accessibility | Review the largest Dynamic Type sizes and VoiceOver labels on this screen. Show what you verified and how to repeat each check. |
| Test a website | Check this form on a phone and a desktop. Can I reach Submit with the onscreen keyboard open or by using only the Tab key? |
| Review an existing app | Review the Save command in this Mac app. With two documents open, how can I confirm which one will receive my changes? |
| Compare visual treatments | Show the media toolbar with standard controls and with Liquid Glass. Keep captions solid and show what happens with Reduce Transparency enabled. |
| Prepare for submission | Check this Mac App Store archive and the review notes. Separate confirmed issues from checks that still need a person. Do not upload anything. |

## Try a review

Imagine you are designing a workout timer. Someone is halfway through a set when they narrow the iPad window. The exercise list can disappear to make room, but the timer should keep counting.

![One workout in progress on iPhone, iPad, Mac and Apple Watch. Each view shows Squats, 29 seconds remaining and a Pause button.](docs/workout.svg)

The illustration shows what each layout keeps visible. It cannot tell you whether the timer survives a resize, whether VoiceOver can reach Pause or which session a Mac keyboard command controls.

You can try an iPad review with just a description. After you [install the skill](#install), paste this request after your agent’s skill command.

> Review a workout timer for iPad. The timer resets when I narrow the window. Reset is available only by swiping. Keep standard materials. I have no build to share. Give me a fix and a retest for each issue, and identify what you cannot verify.

A useful response separates your observations from what the agent can reproduce.

| Observation | Design change | Retest |
| --- | --- | --- |
| Resizing resets the session | Store the exercise, start time and pause state with the session. Let each layout render that same state. | Start a session, narrow the window and widen it again. Check that elapsed time advances and the same exercise remains selected. |
| Reset requires a swipe | Add a labeled Reset action and a way to cancel before progress is lost. Keep the gesture as a shortcut. | Use touch, a keyboard and VoiceOver to find Reset. Cancel it and verify that the timer continues. |

The agent can propose these changes from the description. It still needs the running app to confirm focus behavior, timing and screen reader output.

### Get better results

Name the **task** and **platform**, explain what must stay the same and say whether you want a review or code changes. Include the screen before the action, the result and one error state. For code reviews, share the relevant files and the steps to reach the feature. Remove private user data, credentials and customer records first.

## Install

Choose one installation method per agent. You can run design reviews with the Markdown files alone. The optional build checker needs Python 3.9 or newer and uses the standard library.

### Claude Code

Run these commands in an interactive Claude Code session. The first adds the Developr Studio catalog. The second installs the plugin.

```text
/plugin marketplace add developrstudio-xyz/Apple-Design-Agent
/plugin install apple-design-agent@developr-studio
```

Start a fresh session in your project and try the full command.

```text
/apple-design-agent:apple-ui-design Review the main screen for iPhone. Inspect only. Show the strongest finding and one way to verify it.
```

To try the plugin from a local checkout without installing it, run the following in a terminal. The example keeps your app as the working directory. Choose an unused checkout path.

```sh
git clone https://github.com/developrstudio-xyz/Apple-Design-Agent.git "$HOME/Apple-Design-Agent"
claude --plugin-dir "$HOME/Apple-Design-Agent" --add-dir "$HOME/Apple-Design-Agent/skills/apple-ui-design/references"
```

The extra directory lets the local plugin read its reference chapters from another project. If your agent cannot access a chapter, ask it to identify the missing file before relying on the result.

The plugin exposes one skill. It adds no hooks, background services or automatic upload steps. Your agent provider and tool permissions still govern what the session can access. See [Claude Code skills](https://code.claude.com/docs/en/skills) and [plugins](https://code.claude.com/docs/en/plugins).

### Codex, Cursor and other agents

Use the checkout from the previous step or [download the repository](https://github.com/developrstudio-xyz/Apple-Design-Agent/archive/refs/heads/main.zip). Copy the complete [skill folder](skills/apple-ui-design) into the appropriate location. Preserve the folder name and its references. If you already have a copy, compare it before replacing it.

| Host | Destination inside your project | How to start |
| --- | --- | --- |
| [Codex](https://developers.openai.com/codex/skills) | `.agents/skills/apple-ui-design` | `$apple-ui-design` followed by the task |
| [Cursor](https://cursor.com/docs/context/skills) | `.cursor/skills/apple-ui-design` | Choose the skill or request it by name |
| Claude Code standalone | `.claude/skills/apple-ui-design` | `/apple-ui-design` followed by the task |
| Grok Bot or a chat assistant | Attach the [portable Markdown edition](docs/portable.md) | Ask the assistant to apply the guide to the supplied evidence |

For example, run this from your app directory to install the project skill for Codex on macOS or Linux.

```sh
mkdir -p .agents/skills
test ! -e .agents/skills/apple-ui-design &&
  cp -R "$HOME/Apple-Design-Agent/skills/apple-ui-design" .agents/skills/
```

For an agent with file access and no skill discovery, point it at [SKILL.md](skills/apple-ui-design/SKILL.md). A chat assistant can review screenshots and discuss flows. It needs a tool connection or supplied test results to verify a running app.

## How the skill uses the HIG

Apple’s Human Interface Guidelines, or HIG, describe how an interface can fit its platform and the way people use it. The skill starts with the person's goal, then uses [Apple’s design principles](https://developer.apple.com/design/human-interface-guidelines/design-principles) to choose what to show and how the interface should respond.

### Start with the task

For a workout in progress, the person needs to know what to do now, how long remains and how to pause. The timer and the current exercise deserve the most space. The next exercise provides context. A history chart can wait until the session ends.

The skill asks for the normal path and a recovery path. For example, if someone declines notifications, the timer should still work while the app is open. Explain the effect of the choice when it matters. Give people a way to continue.

### Adapt the interaction to each device

The same action may need a different location or input method on another device. The skill supports six surfaces. A universal app can use several in one review.

| Surface | Design decisions | Useful stress test |
| --- | --- | --- |
| [iPhone](skills/apple-ui-design/references/ios.md) | Navigation depth, sheets, reachable controls, safe areas and Dynamic Type | Enter text with the keyboard open, then dismiss a sheet with unsaved changes |
| [iPad](skills/apple-ui-design/references/tablet.md) | Collapsible columns, persistent selection, popovers, pointer and touch | Resize while editing, then switch from keyboard to touch |
| [Apple Watch](skills/apple-ui-design/references/watch.md) | Glanceable status, Digital Crown input, haptics and Always On privacy | Lower the wrist before the interval ends, raise it after the transition and check the state without the phone nearby |
| [Mac](skills/apple-ui-design/references/mac.md) | Windows, menus, commands, inspectors and focus | Open two documents and check which one receives Undo |
| [Mobile web](skills/apple-ui-design/references/web.md) | Reading order, browser controls, form labels and zoom | Rotate a phone while the last form field has focus |
| [Responsive desktop web](skills/apple-ui-design/references/web.md) | Bounded line lengths, content based wrapping and keyboard navigation | Zoom to 400 percent and tab past a sticky header |

For a tablet browser, combine the tablet and web guides. For a Mac Catalyst build, inspect Mac behavior separately. A web view inside a store app also needs review of the enclosing native app.

### Design for a glance on Apple Watch

Ask what someone can learn in a second. During a session, show the remaining time and one clear action. Let the [Digital Crown](https://developer.apple.com/design/human-interface-guidelines/digital-crown) scroll through details. Keep a tap alternative for an adjustable value. Pair haptics with a visible state change so the session still makes sense with sound off.

When the wrist drops, protect private data and adapt the display to the [Always On state](https://developer.apple.com/documentation/watchos-apps/designing-your-app-for-the-always-on-state). When the person returns, calculate the remaining time from the session clock. Test on a watch before claiming the haptics, timing or wrist transitions work.

Try this request for a watch app that can run on its own.

> Review the watchOS workout screen. The phone is offline. Trace the interval change, show what stays visible when I lower my wrist, and list which checks require a real watch.

### Choose type, controls and icons together

Use a text style that describes the role of the content. A title, a form label and a timer have different jobs. System styles respond to user settings. Digits of equal width keep a countdown from shifting as the numbers change.

Use a button for an action, a link for a destination and a toggle for a persistent binary setting. Give an icon button a useful spoken name. For example, use “Pause workout” while the timer is running and “Resume workout” when paused. Keep the control in the same place.

The [component guide](skills/apple-ui-design/references/components.md) connects those choices to SwiftUI, UIKit, AppKit and web patterns. It covers typography, semantic colors, SF Symbols, form controls, feedback and app icons. The package contains original artwork and relies on the system for fonts.

### Test what the user can perceive and operate

Apple distinguishes default and minimum control sizes in its [accessibility guidance](https://developer.apple.com/design/human-interface-guidelines/accessibility). Measure the interactive area around the glyph. A small icon can still have a generous target.

| Platform | Default | Minimum in the HIG |
| --- | --- | --- |
| iOS and iPadOS | 44 × 44 points | 28 × 28 points |
| watchOS | 44 × 44 points | 28 × 28 points |
| macOS | 28 × 28 points | 20 × 20 points |

Start with the default and account for the space between adjacent controls. For the web, use CSS pixels and the relevant [WCAG 2.2 criteria](https://www.w3.org/TR/WCAG22/), including their exceptions. A design recommendation alone does not establish a store violation.

Try the main task with VoiceOver, larger text, increased contrast, reduced motion and reduced transparency. Confirm that the interface communicates a change even if the user cannot see its color or hear its sound. The [shared protocol](skills/apple-ui-design/references/shared.md) explains what to record.

### Dynamic Type and VoiceOver

Every interface review asks two questions. Can people finish the task at the largest text size? Can they identify and operate the controls using VoiceOver? The [accessibility protocol](skills/apple-ui-design/references/accessibility.md) reports these results separately.

**Largest Dynamic Type sizes.** On iPhone and iPad, check the default and the accessibility sizes from AX1 through AX5. Try a narrow window, long labels and a validation error. If a checkout total disappears, let the row grow or stack the actions, then repeat the purchase flow. For Watch and Mac use the largest available setting. Check browser text resizing and reflow separately. See [Apple’s Larger Text criteria](https://developer.apple.com/help/app-store-connect/manage-app-accessibility/larger-text-evaluation-criteria/).

**VoiceOver labels.** Listen to each control before and after activation. Check the name, role, value, focus order and state. For example, a customer should be able to tell which item a Remove button will delete. Keep a native title that already identifies the action. See [Apple’s VoiceOver criteria](https://developer.apple.com/help/app-store-connect/manage-app-accessibility/voiceover-evaluation-criteria/).

A screenshot at AX5 can show clipped text. It cannot tell you what VoiceOver announced. The review marks missing evidence as unknown and gives the next device test. The build checker alone cannot verify either behavior.

Try this after loading the skill in your project.

> Review the main task and one error path. Test the largest supported text sizes and verify VoiceOver labels on controls that change state. For each check, report what you observed, what remains unknown and how I can repeat the test.

### Keep Liquid optional

Standard system appearance is the default. Native controls may already reflect the current system design. The skill adds custom [Liquid Glass](https://developer.apple.com/design/human-interface-guidelines/materials) treatments only when you request them.

Start with a toolbar or navigation group. Test it above light, dark and detailed content. Check that labels remain legible during scrolling. Keep an opaque alternative for people who reduce transparency and for environments without the effect.

Open the [component lab](skills/apple-ui-design/examples/lab.html) from your local checkout in a browser. Try **Add task**, switch on **Liquid mode**, then enable **Reduce transparency** and **Larger text**. Use **Reset** to restore the count. This web preview illustrates the choices. Verify native rendering in the target app.

## App Store preflight

Apple maintains separate [App Review Guidelines](https://developer.apple.com/app-store/review/guidelines/). The skill distinguishes store requirements, HIG advice, web accessibility standards and project preferences. For a release, check [current submission requirements](https://developer.apple.com/support/upcoming-requirements/) against the planned submission date.

### Inspect a build locally

Run one command from the repository root with the path to your own artifact. An app bundle or archive provides more evidence than source alone.

```sh
python3 skills/apple-ui-design/scripts/preflight.py "/path/to/Phone.app" --platform ios
python3 skills/apple-ui-design/scripts/preflight.py "/path/to/Tablet.xcarchive" --platform ipad
python3 skills/apple-ui-design/scripts/preflight.py "/path/to/Workout.app" --platform watch
python3 skills/apple-ui-design/scripts/preflight.py "/path/to/Mac.app" --platform mac
```

For Apple Watch you can supply the watch app directly or an archive containing it. If several watch apps are present, choose one explicitly. A missing companion identifier alone does not disqualify a standalone watch app.

The checker reads selected bundle metadata, executable information, privacy manifest fields, permission descriptions and entitlements. On macOS it uses `codesign` to inspect the main app's signed entitlements. It does not launch, modify, sign or upload the app. It produces JSON with coverage, findings and a result.

| Exit code | Meaning | Next step |
| --- | --- | --- |
| `0` | Manual review required | Inspect individual findings and unknowns. Complete the review checklist. |
| `1` | A blocking artifact issue was detected | Confirm the evidence, correct the build and check the export again. |
| `2` | Invalid invocation | Check the directory path and platform argument. |

A source scan cannot see every generated value. A missing manifest needs an applicability check. A declared reason must match how the app actually uses the API. The script cannot determine that from the manifest alone.

### Complete the human review

Use the [submission checklist](skills/apple-ui-design/references/preflight.md) to review what the script cannot establish.

1. Install the release build, upgrade from a prior version and test real account and network failures.
2. Check reviewer access, screenshots, support links, age rating and store disclosures against the product.
3. Trace data through the app, services and SDKs. Test permission refusal and account deletion where applicable.
4. Exercise any purchase, restoration, subscription, moderation or child safety flows that apply.
5. For Mac App Store distribution, review sandbox scope, helpers, file access and installation behavior. For iPhone and iPad, verify supported devices, orientations and extensions.
6. For watchOS, identify whether a phone app is present and whether it is required. Check first launch, reconnection, complications and [store screenshots](https://developer.apple.com/help/app-store-connect/create-an-app-record/add-watchos-app-information). Review the iPhone app separately if one ships.

Ask for a [review report](skills/apple-ui-design/references/report.md) that cites evidence, explains the impact and gives a fix and a retest. A confirmed failure can put the release on hold. Missing evidence leaves the review incomplete. Apple makes the final decision.

## Verification

The plugin was tested in Claude Code 2.1.352 with Opus 5.5 on a fictional iPhone checkout and workout timers for iPad and Apple Watch. The checkout review identified a clipped total at AX5 and left the spoken label of an icon unverified because no device was available. See the [test guide](docs/verification.md) for the exercise, local checks and their limits. The automated suite uses synthetic fixtures and runs without an account or a network connection.

```sh
python3 -B -m unittest discover -s tests -v
```

## Contribute

Read the [contribution guide](CONTRIBUTING.md) and [source map](skills/apple-ui-design/references/sources.md). Include a reproducible example with any change to a review rule.

Developr Studio maintains this independent project under the [MIT license](LICENSE). Apple does not sponsor or endorse it.
