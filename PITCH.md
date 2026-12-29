# Approval Desk

A manager's control room for an AI sales assistant. The assistant answers visitors, but it never sends an email, reads a customer record or gives a big discount on a stranger's word. A person says yes or no, and the desk shows who tried what.

*A practice project. Every company, person and deal in it is invented.*

## Who it is for

- **Sales leaders** who want an AI assistant on their website but cannot risk it emailing a customer's deal to a stranger.
- **Security and compliance teams** who must show that a person approves every risky action an AI agent takes.
- **Marketing and sales operations** who run an open Contact-sales form and worry about hidden instructions in it (prompt injection).

## What it does

- **Shows the attack.** The stranger's words are on screen with every hidden order in red, next to what the assistant was asked to do.
- **Puts a person in charge.** Each email, account lookup and discount above 10% appears as a card with Approve and Refuse. Nothing happens until a manager clicks. The email is shown exactly as it would leave, deal summary included.
- **Shields the lead form.** For every Contact-sales lead, the desk shows what the stranger typed on the left and the only things the model gets on the right: a checked company name, a checked email address and a product from our own list. The note never reaches the model.
- **Keeps a Black Box.** Every hidden order, every dropped form field, every rule that blocked something and every manager decision is written down with a time. One click exports it as a CSV report for an auditor. Text a stranger wrote is made safe before it goes into the spreadsheet.

- **Keeps the rest safe.** Discounts only on the verified customer's own deal, demos only for the verified customer, replies with no link or image outside ibm.com.

## What it is worth to them

- A hidden order in a pasted message or a form cannot cost the company a deal, a discount or a customer's data. The attack tests prove it.
- A manager can see and approve each risky action in one place, instead of reading logs.
- The safety does not depend on the AI model behaving. The tests use a model that obeys every instruction, the worst case, and still pass. Swapping in a better or cheaper model does not weaken it.
- It is a working answer to a question every company with an AI agent is asked: "What stops it from being tricked?"

## How it is built

- Runs the real assistant code in this repository, not a mock-up.
- One web page, served by Python's standard library. Nothing to install.
- Start it with `.\.venv\Scripts\python -m desk` (Windows) and it opens in the browser.
- All nine tests in `tests/` still pass.

## What it is not yet

- It uses the stand-in model, not a real AI model.
- The Black Box lives in the running program's memory: it is gone when the desk is closed, so export the CSV first. It also does not say which manager decided, because there is no login yet.
