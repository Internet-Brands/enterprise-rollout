# Enterprise Rollout

This repository distributes internal Claude Code plugins across the company. It is a Claude Code **plugin marketplace**: Claude Code reads it, installs the plugins it lists, and keeps them up to date.

| Plugin | Version | What it does |
|---|---|---|
| [Claude Code Token Coach](skills/cc-coach) | 1.0.15 | Reviews your own Claude Code usage, suggests ways to use tokens better, and prepares a report for budget requests |

## Contents

- [Quick start](#quick-start)
- [Install](#install)
- [Claude Code Token Coach](#claude-code-token-coach)
- [Privacy](#privacy)
- [Troubleshooting](#troubleshooting)
- [Repository layout](#repository-layout)
- [Maintain and release](#maintain-and-release)
- [Help](#help)

## Quick start

1. Connect to the VPN.
2. Restart Claude Code. If IT manages your setup, the plugin installs by itself. If not, follow [Install it yourself](#install-it-yourself).
3. In a Claude Code session, type `check my claude usage`.
4. Open `User.pdf` for your coaching report. If you need a higher spend cap, attach `IT.pdf` to a HelpDesk ticket.

## Install

### What you need

| Requirement | Why |
|---|---|
| Claude Code (terminal, or the **Code** tab of the desktop app) | Runs the plugin. The **Chat** tab does not support Claude Code plugins. |
| Access to the `Internet-Brands` GitHub organization, authorized for single sign-on | Downloads the plugin from this repository |
| Python 3 | Runs the analysis |
| `reportlab` Python package | Creates the PDFs. Without it you still get the Markdown reports. |
| VPN | Looks up your actual spend and commit data |

Install `reportlab` with:

```bash
pip3 install reportlab
```

### Managed install

IT can turn the plugin on for everyone through Claude Code managed settings. These are the entries for this repository:

```json
{
  "extraKnownMarketplaces": {
    "enterprise-rollout": {
      "source": {
        "source": "git",
        "url": "https://github.com/Internet-Brands/enterprise-rollout.git"
      },
      "autoUpdate": true
    }
  },
  "enabledPlugins": {
    "claude-code-token-coach@enterprise-rollout": true
  }
}
```

[managed-settings.json](skills/cc-coach/managed-settings.json) is the full version, which also covers the two internal GitLab marketplaces.

### Install it yourself

Run these in a Claude Code session:

```text
/plugin marketplace add https://github.com/Internet-Brands/enterprise-rollout.git
/plugin install claude-code-token-coach@enterprise-rollout
```

### Check that it worked

- **Terminal:** run `/plugin` and open the **Installed** tab. **Claude Code Token Coach** should be listed and enabled.
- **Desktop app:** in the **Code** tab, click **+** next to the prompt box and choose **Plugins**.

You may also see **Claude Code Token Coach 2**. That is the same plugin from another internal marketplace, and you only need one of them.

## Claude Code Token Coach

The coach reads the session history that Claude Code already keeps on your machine. It gives you a grade, explains it, and suggests what to change.

### Use it

Ask in plain language:

| You want to | Say something like |
|---|---|
| See how you are doing | `check my claude usage` |
| Understand a problem | `why is my context filling up so fast` |
| Request a higher cap | `help me request a Claude Code budget increase` |

You can also run it without a Claude Code session. From a copy of this repository:

```bash
bash skills/cc-coach/run.sh --days 30 --json-out report.json
```

On Windows, in PowerShell:

```powershell
.\skills\cc-coach\run.ps1 --days 30 --json-out report.json
```

| Option | Effect |
|---|---|
| `--days N` | Covers the last N days. The default is 30 days across all projects. |
| `--project PATH` | Covers one project folder under `~/.claude/projects/` |
| `--session FILE` | Covers one session file |
| `--out-dir PATH` | Saves the reports in another folder |
| `--no-history` | Does not read or save your score trend |

### What you get

| File | For | Contains |
|---|---|---|
| `User.md`, `User.pdf` | You | Grade, tokens, spend, models, repositories and advice for each habit |
| `IT.md`, `IT.pdf` | Your manager or the IT HelpDesk | Spend, repositories, scores and an efficiency verdict. No file paths, prompts or session details. |
| `report.json` | The budget packet script | The same results as data. Created when you use `--json-out`. |

Your last 12 scores are kept in `~/.cc-coach/history.json` on your machine, so each report can show a trend.

### How the grade works

| Habit | Weight | What good looks like |
|---|--:|---|
| Cache efficiency | 28 | Your instructions and tools stay the same during a session |
| Targeted reads | 20 | Claude reads the part of a file it needs, not all of it |
| Output size | 19 | Long command output is filtered |
| Context discipline | 17 | You use `/clear` between unrelated tasks |
| Model efficiency | 16 | Short, simple replies do not run on the most expensive model |

**Grades:** A is 90 or more, B is 80, C is 70, D is 60, and F is below 60.

The report also comments on things Claude decides for itself, such as repeated file reads and failed tool calls. These do not affect your grade.

### Spend figures

- **Actual spend** comes from company billing data for the calendar month. It needs the VPN.
- **Estimated spend** is calculated from your session history at list prices. The report uses it when billing data is unavailable, and labels it as an estimate.

> **Reports made before version 1.0.15 overstated tokens and estimated spend**, because some replies were counted more than once. Run the coach again before using those figures in a budget request.

### Request a higher cap

1. Run the coach and review `IT.pdf`.
2. Open a ticket with the IT HelpDesk and attach `IT.pdf`.
3. Include your current cap, the cap you want, and a one-line reason.

The coach never submits anything for you. The [user guide](skills/cc-coach/USER-GUIDE.md) explains how to build a more detailed budget packet and how spend alerts work.

## Privacy

- **Stays on your machine:** your session history, prompts, code and reports.
- **Sent on each run:** your configured email and the billing month, to the internal Athena service. This looks up your spend and commit counts.
- **Shared only by you:** reports go to IT only if you attach them to a ticket. Review `User.md` and `report.json` before sharing them, because they contain more detail than the IT report.

## Troubleshooting

| Problem | What to do |
|---|---|
| The plugin is missing or shows an error | Connect to the VPN, then fully quit and reopen Claude Code. In the terminal, `/doctor` shows plugin errors. |
| GitHub asks for a password or refuses access | Check that you can open this repository in a browser, then authorize your GitHub credentials for the `Internet-Brands` organization's single sign-on. |
| `Authoritative spend unavailable` | Connect to the VPN and run the report again. |
| No PDFs were created | Run `pip3 install reportlab`, then run the report again. |
| `User.pdf` is missing but `IT.pdf` was created | Update to version 1.0.15 or later. Earlier versions could fail on the trend line. |
| `No .jsonl transcripts found` | Claude Code has no saved sessions in the default location. Check any `--project` or `--session` path you used. |
| A repository shows `no commit data found` | No commits were found for you in that repository for the period. If this looks wrong, check that you are on the VPN. |

The [user guide](skills/cc-coach/USER-GUIDE.md) has more detail, including Windows steps.

## Repository layout

```text
.claude-plugin/
  marketplace.json        Lists the plugins in this marketplace
  plugin.json             Top-level plugin details and version
skills/cc-coach/
  .claude-plugin/
    plugin.json           Plugin name and version
  SKILL.md                Instructions Claude follows
  USER-GUIDE.md           Full guide for developers
  run.sh, run.ps1         Start the coach on macOS and Linux, or Windows
  policy.json             Approval limits for budget requests
  connectors.json         Optional HelpDesk connections, all off by default
  managed-settings.json   Settings for IT to deploy
  requirements.txt        Python packages
  references/             Scoring rules and model advice
  samples/                Example reports
  scripts/                Analysis, reports, budget packet and tests
```

## Maintain and release

### Where to make changes

| To change | Edit |
|---|---|
| Approval limits for budget requests | `skills/cc-coach/policy.json` |
| Grade weights and thresholds | `WEIGHTS` and `THRESHOLDS` in `scripts/analyze.py` |
| Model prices | `RATES` in `scripts/model_fit.py`, and `PRICING` in `scripts/analyze.py` for unknown versions |
| What Claude says and does | `skills/cc-coach/SKILL.md` |

Read [best-practices.md](skills/cc-coach/references/best-practices.md) before changing how grades are calculated.

### Run the tests

The tests use made-up data and make no network calls:

```bash
python3 -m unittest discover -s skills/cc-coach/scripts -p 'test_*.py'
```

Check the marketplace and plugin files:

```bash
claude plugin validate .
```

This check currently reports one known error: Claude Code reserves plugin names that start with `claude-`. Do not rename the plugin without a plan, because managed settings and existing installs use the current name. Any other error in the manifest section needs fixing. The plugin directory checks, such as a missing icon or license, apply only to plugins submitted to Anthropic's public directory.

### Release a new version

1. Create a branch and make your change.
2. Run the tests.
3. Raise the version in both `.claude-plugin/plugin.json` and `skills/cc-coach/.claude-plugin/plugin.json`. Claude Code uses the version to detect updates, so users will not get the change without this.
4. Update the version in the table at the top of this README.
5. Open a pull request to `main`. Users with automatic updates get the new version after it is merged.

The coach is also published in two internal GitLab marketplaces. Make the same change in each one, but keep their own plugin names and managed settings:

| Marketplace | Repository | Plugin name |
|---|---|---|
| `enterprise-rollout` | `github.com/Internet-Brands/enterprise-rollout` | `claude-code-token-coach` |
| `webmd-internal-tools` | `gitlab.webmd.com/asterix/community-marketplace` | `claude-code-token-coach` |
| `internetbrands-internal-tools` | `git.internetbrands.com/corp/ai/asterix/community-marketplace` | `claude-code-token-coach-2` |

### Add another plugin

1. Create a folder under `skills/` with a `SKILL.md` and a `.claude-plugin/plugin.json`. Do not start its name with `claude-`.
2. Add the plugin to the `plugins` list in `.claude-plugin/marketplace.json`.
3. Add it to the table at the top of this README.
4. To install it for everyone, ask IT to add it to `enabledPlugins` in managed settings.

Never commit passwords, tokens or generated reports.

## Help

Ask in the [Google Chat support space](https://chat.google.com/room/AAAALy0lfXE?cls=7). Include your operating system, whether you are on the VPN, the plugin name and the exact error text.
