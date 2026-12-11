# SkillSprint — Campus Challenge and Evaluation Platform

SkillSprint is a Frappe Framework application for managing campus challenges, participant submissions, evaluator assignments, and evaluation results. The app includes Desk DocTypes, participant/evaluator website pages, whitelisted APIs, reports, print formats, notifications, and role-aware permission logic.

## Main workflows

### Challenge management

The `Challenge` DocType stores a challenge name, start and end dates, status (`Draft`, `Open`, `Closed`, or `Published`), total marks, and a child table of questions. Its controller validates dates, calculates total marks, updates status, and validates publishing.

### Participant workflow

The app includes participant registration and login pages, a participant dashboard, challenge pages, a challenge-attempt page, and a submission-success page. The `Participant` DocType links a participant record to a Frappe User and stores name, email, and Telegram ID.

### Submission and evaluation

- `Participant Submission` stores the participant, challenge, submission time, stage, score, answers, and result status.
- `Submission Answer` is the child DocType for submitted answers.
- `Evaluation Assignment` links a submission to an evaluator and tracks assignment status and evaluation time.
- `Evaluator` links an evaluator record to a Frappe User.
- Evaluator pages support an evaluator dashboard and submission evaluation.

The submission controller contains validation for participants, challenges, duplicate submissions, answers, marks, score calculation, result calculation, and stage/assignment updates.

### Results and notifications

The app defines participant-result and challenge-leaderboard reports, print formats, dashboard number cards, result notification helpers, and Telegram messaging utilities. Telegram delivery requires appropriate settings and a configured bot.

## Technology

- Frappe Framework v16
- Python
- Frappe DocTypes, reports, print formats, permissions, and hooks
- HTML website pages and JavaScript client scripts
- HTTP requests for Telegram Bot API integration

## Prerequisites

- A working Frappe v16 bench
- A site with the required Frappe dependencies
- Access to configure users and roles
- Telegram bot credentials if Telegram notifications are to be used

## Install

```bash
cd /path/to/frappe-bench
bench get-app https://github.com/KARTHIKEYAN-GHOST/frappe_project_SKILLSPRINT.git --branch version-16
bench --site your-site-name install-app skillsprint
bench --site your-site-name migrate
```

Use a branch compatible with your installed Frappe version.

## Run in development

```bash
cd /path/to/frappe-bench
bench start
```

Open the site and sign in. Configure the relevant roles, users, and permissions before testing participant and evaluator flows.

## Key API methods

The app exposes whitelisted methods in `skillsprint/api.py` for participant registration, participant login, evaluator login, challenge submission, and evaluation submission. The precise arguments and permission requirements should be checked in that file before integrating another client.

## Configuration and security

- Configure Telegram settings before enabling Telegram notifications.
- Review the permission query conditions and document-level permission checks in `skillsprint/permissions.py`.
- Review guest-accessible authentication methods and password handling before production deployment.
- Ensure participant submissions and evaluator assignments cannot be read or modified by unauthorized users.
- Treat scores and published results as sensitive until the intended release time.

## Development checks

The repository includes pre-commit configuration and GitHub Actions workflows for CI and linting. Enable local hooks from the app directory:

```bash
pre-commit install
```

The project is a Frappe application; install it into a compatible bench rather than running its Python modules as a standalone Flask/Django service.
