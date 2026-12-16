#!/usr/bin/env python3
"""Build data/intents.csv for the laya intent demo.

Two balanced classes:
  reporting  -- the user is asking a reporting question (about a report or
                reporting output: status, contents, data, metrics, where to find it).
  ticket     -- the user wants to create/open a ticket, case, or change request.

Static, hand-written rows (no random content) so the dataset is reviewable;
a seeded shuffle randomises row order only. Output: data/intents.csv with
columns state,intent.
"""
import csv
import os

HERE = os.path.dirname(os.path.abspath(__file__))
OUT = os.path.normpath(os.path.join(HERE, "..", "data", "intents.csv"))

REPORTING = [
    "Hi, is this month's Q3 ops report ready yet? I need the numbers for the exec meeting.",
    "Can you tell me when the weekly error-rate report will be published?",
    "The churn dashboard looks different this week -- does the monthly report show the same trend?",
    "Where can I download last quarter's sign-up report?",
    "I need the headcount report for the renewal discussion on Thursday. Is it final?",
    "You have a report on our onboarding funnel drop-off -- can you walk me through it?",
    "The latency report from last month shows a spike in week 3; what was the cause?",
    "Could you send me the revenue report for the EMEA region, please?",
    "How often is the security incident summary report refreshed?",
    "I'm looking at the uptime report -- why does it show 99.2% in June instead of 99.9%?",
    "Do we have a report comparing this year's support volume to last year's?",
    "The monthly report is due Friday -- what status is it at?",
    "Can you share the customer NPS report from the last survey wave?",
    "Which report contains the cost breakdown by service?",
    "I can't find the API usage report for March. Where does it live?",
    "The incident recap says 14 events in Q2 -- can you confirm the report is complete?",
    "What does the performance report say about page-load times after the upgrade?",
    "Is the quarterly business review report shared with customers?",
    "I need the failure-domain report before I write the RCA. Is it out?",
    "The marketing report shows a 20% dip in May. Can you explain the numbers?",
    "How is the data in the SLA report computed -- is it measured or estimated?",
    "Send me the resource utilisation report for the last two months.",
    "Is the fraud review report still classified L2, or can I read it now?",
    "What sections are in the platform health report?",
    "The backup report shows a gap in the audit trail for Nov 12. Is that expected?",
    "Can the billing report be broken out by team?",
    "I saw the error budget report -- are the numbers final before we close the quarter?",
    "Where do I see the report template for the monthly review?",
    "Does the retention report include cancelled accounts or only active ones?",
    "The capacity report says 80% of headroom is used. Is that a company-wide number?",
    "Who owns the weekly pipeline report, and when is the next edition?",
    "I need the customer impact report for the outage window for the postmortem.",
    "The sign-up numbers in the weekly report don't match the dashboard -- which is right?",
    "Can you add an export option to the ops report?",
    "The monthly summary is missing the on-call section -- when was it last included?",
    "What time zone are the timestamps in the latency report?",
    "Is there a report that tracks API deprecation adoption?",
    "The QBR deck referenced a report I don't have access to. Can you point me to it?",
    "Which systems are covered in the availability report?",
    "I need the incident count by severity for the board pack -- is that in the monthly report?",
    "How do I request access to the revenue report?",
    "The release notes link to a performance report -- is that the same one as in the wiki?",
    "Do the support metrics in the weekly report include chat and email?",
    "Can you regenerate the March report with the corrected currency conversion?",
    "The data quality report flagged 3 anomalies this week -- can you give me the details?",
    "Is the customer satisfaction report computed per region or per plan?",
    "Where is the report for the June migration window?",
    "What does the 'healthy' status in the platform report mean?",
    "I need yesterday's error-rate numbers for the daily standup -- is that in the report?",
    "The forecast in the Q3 report looks optimistic. Can you show me the inputs?",
    "How do I filter the incident report by team?",
    "The capacity plan references a growth report -- do we publish that?",
    "Can I get the monthly report in CSV instead of PDF?",
]

TICKET = [
    "Login has been throwing 500s since 9am and users can't get in. Please open a ticket and send me the ID.",
    "The checkout is down in production -- I need a ticket raised immediately.",
    "Our integration stopped receiving webhooks 2 days ago. Can you file a ticket so we have a tracking number?",
    "The data export button no longer works. Please create a ticket and assign it to the platform team.",
    "Something is wrong with the nightly sync -- it failed three nights in a row. Log this as a ticket.",
    "I need a change request opened to bump the API rate limit for our team.",
    "The certificate on our staging environment expired yesterday. Please raise a ticket before production is affected.",
    "Users report duplicate charges since Thursday. Open a ticket and flag it as a billing incident.",
    "We are losing orders because the search page is blank. This needs a ticket now, not an email thread.",
    "Can you create a ticket for the slow report export? It takes 40 minutes now.",
    "One of our keys stopped working after the platform upgrade. Please file a ticket with the error logs attached.",
    "Please raise a ticket to provision a replica DB for the migration rehearsal.",
    "The dashboard shows stale data for 6 hours. Log a bug ticket so there is an audit trail.",
    "I'd like a ticket for the missing feature: CSV import for the roster page.",
    "Our account got locked out after a password reset. Can you open a support ticket?",
    "The mobile app crashes on startup for Android 15. Please create a ticket and link it to Jira.",
    "We need a change ticket to enable SAML for our org -- it's not possible from the UI.",
    "The backup job has been failing silently since Monday. Raise a ticket with severity high.",
    "A customer saw a 413 error uploading a 50MB file. Please log a ticket so it isn't lost.",
    "Something in the last release broke the webhook retries. File a regression ticket.",
    "Can you raise a ticket to add our domain to the allow-list?",
    "The nightly report job ran but produced an empty file. Open a ticket -- it's the second time this month.",
    "Our sandbox is out of disk and nothing gets committed. Please create an ops ticket.",
    "The password policy blocks paste from managers and we need access. Raise a ticket, please.",
    "There is a typo in the billing portal that says 'refunds are final'. I want a ticket for the fix.",
    "The email digest has been going to the wrong list since Tuesday. Log a ticket.",
    "API key rotation is unavailable in the console -- please create a ticket so the team can action it.",
    "The CSV download returns an empty file for March. Please file a ticket with the request ID from the logs.",
    "We need a case opened for the failed payment of invoice #8841.",
    "The new version shows a blank page on Safari. Create a browser-compat ticket.",
    "Our SLA credits for June were not applied. Please raise a billing ticket and reference the SLA clause.",
    "The rate limits look wrong -- we're being throttled at 30% of our plan. Open a ticket with evidence.",
    "Two of our users can't see the audit log anymore. Log a ticket, this is a compliance concern.",
    "Can you create a ticket to schedule the migration to the EU region?",
    "The widget throws a JS error on every page load since 2.3.1. File a bug ticket with the stack trace.",
    "A customer's PII is showing in a support email footer. Please open a security ticket immediately.",
    "The webhook payload is missing the 'amount' field after the update. Raise an integration ticket.",
    "Please create a ticket to increase the row limit on the export API.",
    "Our on-call got paged 40 times in one night by a flaky alert. Log a ticket for the alert owner to fix.",
    "The SSO session expires mid-form-save. Open a ticket -- it's blocking the whole finance team.",
    "Something in the last deploy broke the invoice search. Please file a regression ticket and roll back if needed.",
    "I'd like a ticket for the feature request: scheduled report delivery to Slack.",
    "The staging API returns 401 for a valid token. Create a ticket and include the correlation ID.",
    "A duplicate webhook fired for one order (we see two credits). Please log a ticket for the idempotency fix.",
    "The backup restore test failed verification. Raise a high-severity ticket before the audit on Friday.",
    "Our team's analytics pipeline stalled on the same partition twice. Can you open a ticket with the partition key?",
    "The PDF report has a missing page after print. File a ticket so we can track the fix.",
    "Please create a change ticket to rotate the shared API key -- it was pasted in a public gist.",
    "The notification email bounces for 30% of recipients. Raise a deliverability ticket.",
    "The audit log export is missing events from 14:00-15:00 UTC. Log a ticket and flag it for the data team.",
    "The feature flag 'new_checkout' is on but the feature is half-missing. Create a ticket for the rollout team.",
    "One user reports their 2FA is broken after a phone change. Open a support ticket with their account ID.",
]


EDGE = [
    "The report didn't come through this morning and the portal shows nothing on the summary tab.",
    "There's a missing page 4 in the PDF export -- the page order jumps straight to 5.",
    "I'm seeing a 500 error on the API every now and then for large requests.",
    "The monthly summary numbers look off compared to last quarter.",
    "The CSV export is returning zero rows for March even though we had activity.",
    "The portal is slow to load the analytics view for our team.",
    "The error rate chart is blank for the last 48 hours.",
    "I can't attach a file to the weekly report from the email template.",
    "The staging API is returning 401 for a token that should still be valid.",
    "Two users on my team are getting inconsistent search results for the same query.",
    "The report renders, but the charts are missing on the payments tab.",
    "The numbers for new signups in the last week's report don't line up with the dashboard.",
    "I'm getting a timeout when I download the full-year archive.",
    "The report shows a negative count for one of the metrics, which shouldn't be possible.",
    "The PDF has a missing page after the tables section.",
    "The search filters are being ignored when I combine region and plan.",
    "Our account shows a balance we didn't expect after the migration.",
    "The chart on the overview tab is showing stale data from 2025.",
    "It looks like the timezone conversion in the report is off by a few hours.",
    "We had a spike in errors over the weekend that I couldn't fully account for.",
    "The export took 40 minutes this time; usually it's under a minute.",
    "The dashboard widget shows a different total than the report generated for the same day.",
    "I notice the report omits the on-call roster section that was there in May.",
    "The API is occasionally returning 429 even though we're well under our quota.",
    "One of our users reports the mobile app crashes on launch after the last update.",
    "The latency in EU is worse than usual since Tuesday.",
    "The report total for June is lower than what the live dashboard shows for the same period.",
    "The chart colors are wrong this month -- revenue is showing up in red.",
    "The export job finished, but the file we downloaded is empty.",
    "The report for April is missing the region-level breakdown we usually get.",
    "The API accepted our request but the object came back with an empty 'items' list.",
    "The portal search is returning zero results for a vendor that used to load fine.",
    "The report totals don't add up -- the sum of the regions is higher than the company row.",
]


def build():
    rows = []
    for text in REPORTING:
        rows.append({"state": text.strip(), "intent": "reporting"})
    for text in TICKET:
        rows.append({"state": text.strip(), "intent": "ticket"})
    for text in EDGE:
        rows.append({"state": text.strip(), "intent": "edge"})
    # Deterministic reviewable order: interleave classes, seeded shuffle.
    import random
    random.Random(20261215).shuffle(rows)
    os.makedirs(os.path.dirname(OUT), exist_ok=True)
    with open(OUT, "w", newline="", encoding="utf-8") as f:
        w = csv.DictWriter(f, fieldnames=["state", "intent"])
        w.writeheader()
        w.writerows(rows)
    return OUT, len(rows)


if __name__ == "__main__":
    out, n = build()
    import collections
    c = collections.Counter(r["intent"] for r in
                            [row for row in csv.DictReader(open(out, encoding="utf-8"))])
    print("wrote %s (%d rows: %s)" % (out, n, dict(c)))
