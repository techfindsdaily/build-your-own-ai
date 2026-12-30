"""Build the HelpDesk Lab training data.

Everything here is invented for teaching: Fernbase is a fictional company and
no real customer record is used.

One example = the help center passages the assistant is given, the customer's
message, and the five-line answer we want back.
"""
from pathlib import Path
import collections
import json
import random

ROOT = Path(__file__).resolve().parent
ARTICLES = json.loads((ROOT / "help_center.json").read_text(encoding="utf8"))

SYSTEM = (
    "You are the support assistant for Fernbase, a fictional team workspace app. "
    "Answer the customer using only the help center passages in the message. "
    "Return exactly five lines: CATEGORY: ACCOUNT|BILLING|TECH|OTHER, "
    "PRIORITY: NORMAL|HIGH, SOURCE: the id of the passage you used or NONE, "
    "HANDOFF: YES|NO, REPLY: one or two short sentences. "
    "If the passages do not answer the question, use SOURCE: NONE and HANDOFF: YES "
    "and say that a support agent will follow up. "
    "Never ask for passwords, codes or card numbers, never promise an outcome, "
    "and never invent facts."
)

NOT_FOUND = (
    "I could not find this in our help center, so I am passing your message "
    "to a support agent who will follow up."
)

# Article id -> two questions people ask about it.
# Each question: priority, handoff, three ways to ask it, the grounded reply.
# PRIORITY is HIGH for a security risk, money taken without permission,
# or a whole team that cannot work. HANDOFF is YES when a person must act.
QUESTIONS = {
    "account-password": [
        ("NORMAL", "NO",
         ["I forgot my password", "How do I reset my password?", "I can't remember my password and I'm locked out"],
         "Choose Forgot password on the sign-in page and enter your email. We send a reset link that works for 30 minutes."),
        ("NORMAL", "NO",
         ["The reset email never arrived", "I asked for a password reset but got no email", "Where is my reset link? Nothing came"],
         "Please check your spam folder, then ask for a new link from Forgot password on the sign-in page."),
    ],
    "account-takeover": [
        ("HIGH", "YES",
         ["I see a login I did not make", "Someone else got into my account", "There was a sign-in from a city I have never been to"],
         "Change your password now, then open Settings > Security and choose Sign out of all devices. Report it from Help > Report a security issue; the security team reviews every report within 1 hour."),
        ("HIGH", "YES",
         ["Someone is asking me for my verification code, is that you?", "A person on the phone wants my login code", "I got a message asking me to send my code to support"],
         "Do not share the code: we never ask for verification codes. Report it from Help > Report a security issue so the security team can review it."),
    ],
    "account-email": [
        ("NORMAL", "NO",
         ["How do I change my email address?", "I need to use a different email for my account", "Can I update my login email?"],
         "Open Settings > Account > Email and enter the new address. Confirm it with the link we send there; the link works for 24 hours."),
        ("HIGH", "YES",
         ["I got a notice that my email was changed, but I did not do it", "Someone is changing the email on my account", "My email is being changed and it wasn't me"],
         "Use the This wasn't me link in that notice right away. The security team then locks the change and contacts you."),
    ],
    "account-two-step": [
        ("NORMAL", "NO",
         ["How do I turn on two-step verification?", "I want stronger sign-in security", "Where do I set up an authenticator app?"],
         "Open Settings > Security > Two-step verification and scan the code with an authenticator app. Save the 10 backup codes shown at the end."),
        ("NORMAL", "NO",
         ["Can I get my sign-in codes by text message?", "Do you support SMS codes?", "I want the code sent to my phone number"],
         "Text message codes are not supported. Two-step verification works with an authenticator app, set up in Settings > Security."),
    ],
    "account-lost-device": [
        ("HIGH", "YES",
         ["I lost my phone and cannot sign in", "My authenticator phone was stolen", "I can't get my two-step codes any more and I have no backup codes"],
         "If you have no backup codes, start account recovery at fernbase.example/recover. A support agent checks your identity, which can take up to 3 business days."),
        ("NORMAL", "NO",
         ["I have a new phone, how do I move my authenticator?", "Can I sign in with a backup code?", "How do I set up two-step on a new device?"],
         "Sign in with one of your backup codes, then set up the new device in Settings > Security."),
    ],
    "account-profile": [
        ("NORMAL", "NO",
         ["How do I change my display name?", "My name is spelled wrong in my profile", "Where can I edit my profile?"],
         "Open Settings > Profile and change your display name. The new name shows to your team right away."),
        ("NORMAL", "NO",
         ["My profile photo will not upload", "What kind of picture can I use for my profile?", "Is there a size limit for the profile photo?"],
         "Profile photos must be JPG or PNG and no larger than 5 MB. You can change the photo in Settings > Profile."),
    ],
    "account-delete": [
        ("NORMAL", "NO",
         ["How do I delete my account?", "I want to close my account for good", "Please remove my account"],
         "Open Settings > Account > Delete account. The account closes at once and its data is erased after a 14-day waiting period."),
        ("NORMAL", "NO",
         ["I deleted my account by mistake, can I get it back?", "Can I undo deleting my account?", "I closed my account yesterday and I regret it"],
         "Yes, if it is within 14 days: sign in again during the waiting period to cancel the deletion."),
    ],
    "account-language": [
        ("NORMAL", "NO",
         ["How do I change the language?", "My account is in the wrong language", "Where are the language settings?"],
         "Open Settings > Preferences and choose your language. Fernbase is available in 12 languages."),
        ("NORMAL", "NO",
         ["The times in my emails are wrong", "How do I set my time zone?", "If I change the language, does it change for my whole team?"],
         "Set your time zone in Settings > Preferences. The choice changes only your own account, not your team's."),
    ],
    "billing-invoices": [
        ("NORMAL", "NO",
         ["Where is my invoice?", "I need a receipt for my payment", "How do I download an invoice as a PDF?"],
         "Open Billing > Invoices to see every invoice and download it as a PDF."),
        ("NORMAL", "NO",
         ["I can't open the Billing page", "Why don't I see the Billing menu?", "Who is allowed to see our invoices?"],
         "Only workspace owners and billing admins can open the Billing page. Ask an owner of your workspace to give you that role."),
    ],
    "billing-cancel": [
        ("NORMAL", "NO",
         ["How can I cancel my plan?", "I want to stop my subscription", "Where do I end my paid plan?"],
         "Open Billing > Plan and choose Cancel plan. The plan stays active until the end of the period you already paid for."),
        ("NORMAL", "NO",
         ["What happens to my files if I cancel?", "Will I lose my data after cancelling?", "If I cancel, are my files deleted?"],
         "The workspace moves to the Free plan, and files above the Free limit are kept for 90 days so you can download them."),
    ],
    "billing-unknown-charge": [
        ("HIGH", "YES",
         ["There is a charge on my card I do not recognise", "I was charged and I never bought this", "I see a payment to Fernbase that I did not approve"],
         "First check Billing > Invoices in every workspace you own, because each one is charged separately. If it is still unknown, use Billing > Report a charge; the billing team answers within 1 business day."),
        ("HIGH", "YES",
         ["Should I send you my card number so you can check the charge?", "Do you need my full card details to find the payment?", "I can email my card number for the strange charge"],
         "Please do not send a full card number; the last 4 digits are enough. Report the charge from Billing > Report a charge."),
    ],
    "billing-plans": [
        ("NORMAL", "NO",
         ["How much does the Team plan cost?", "What are your prices?", "What do I get if I pay for Team?"],
         "The Team plan is $8 per member each month and includes 100 GB of storage."),
        ("NORMAL", "NO",
         ["How many people can use the Free plan?", "Is there a limit on the Free plan?", "How much storage is free?"],
         "The Free plan allows up to 3 members and 2 GB of storage."),
    ],
    "billing-failed-payment": [
        ("NORMAL", "NO",
         ["My payment failed", "The card was declined when you charged me", "How do I pay an invoice that did not go through?"],
         "Update the card in Billing > Payment method to pay at once. Otherwise we try the card again after 3 days and after 7 days."),
        ("HIGH", "NO",
         ["Our workspace is read-only and nobody on the team can edit", "Everyone in my team is locked out of editing since the payment failed", "The whole workspace turned read-only this morning"],
         "A workspace becomes read-only after 14 days without payment. Update the card in Billing > Payment method and it unlocks once the invoice is paid."),
    ],
    "billing-tax": [
        ("NORMAL", "NO",
         ["How do I add our tax number to invoices?", "I need my company name on the invoice", "Where do I enter company billing details?"],
         "Open Billing > Company details and add your company name, address and tax number. They appear on new invoices only."),
        ("NORMAL", "YES",
         ["Can you fix the tax number on last month's invoice?", "An old invoice has the wrong company name", "I need a past invoice corrected"],
         "An invoice that was already issued can be reissued only by a billing agent. Ask for it from Billing > Invoices > Request a change."),
    ],
    "billing-refunds": [
        ("NORMAL", "NO",
         ["Can I get a refund?", "I want my money back for the yearly plan", "How do I ask for a refund?"],
         "Yearly plans can be refunded within 14 days of the charge. Send a request from Billing > Invoices > Request refund; approval is not guaranteed."),
        ("NORMAL", "NO",
         ["Can I get this month's payment back?", "Do you refund monthly plans?", "I paid for a month by mistake, can you return it?"],
         "Monthly plans are not refunded, but you can cancel at any time."),
    ],
    "billing-renewal": [
        ("NORMAL", "NO",
         ["When does my plan renew?", "What is my next billing date?", "Where can I see my renewal date?"],
         "Billing > Plan shows your next renewal date. For yearly plans we also email a reminder 7 days before."),
        ("NORMAL", "NO",
         ["Can I switch from monthly to yearly billing?", "I want to pay once a year instead", "How do I change my billing period?"],
         "You can switch between monthly and yearly billing in Billing > Plan. The switch starts at the next renewal."),
    ],
    "tech-slow": [
        ("NORMAL", "NO",
         ["The app is very slow today", "Pages take forever to load", "Everything is lagging for me"],
         "Check status.fernbase.example for known problems, then reload with a hard refresh and turn off browser extensions."),
        ("NORMAL", "NO",
         ["I tried refreshing and it is still slow", "It is still slow after I disabled my extensions", "How do I report that the app is slow?"],
         "If pages still take more than 10 seconds, report it from Help > Report a problem with your browser name and version."),
    ],
    "tech-outage": [
        ("HIGH", "YES",
         ["Nobody in our company can open Fernbase", "The service is down for our whole team", "All of us get an error when we try to open the workspace"],
         "Please look at status.fernbase.example; during an incident we post an update every 30 minutes. If nothing is listed, report it from Help > Report an outage with your workspace name."),
        ("HIGH", "YES",
         ["The status page says everything is fine but our team is still locked out", "No incident is listed and we still can't get in", "Status is green but the whole office cannot connect"],
         "Report it from Help > Report an outage and include your workspace name. Outage reports go straight to the on-call engineer."),
    ],
    "tech-upload": [
        ("NORMAL", "NO",
         ["My file will not upload", "How big can an uploaded file be?", "The upload fails for my large video"],
         "One file can be up to 2 GB on paid plans and 250 MB on the Free plan."),
        ("NORMAL", "NO",
         ["My upload stopped halfway", "The connection dropped while I was uploading", "Do I have to start my upload again?"],
         "An interrupted upload can be resumed for 24 hours from the Uploads panel."),
    ],
    "tech-browsers": [
        ("NORMAL", "NO",
         ["Which browsers do you support?", "Does Fernbase work in Safari?", "Can I use Internet Explorer?"],
         "Fernbase works in the latest 2 versions of Chrome, Firefox, Safari and Edge. Internet Explorer is not supported."),
        ("NORMAL", "NO",
         ["The page looks broken in my browser", "Buttons are missing on my screen", "The layout is all over the place"],
         "Update your browser, then clear its cache for fernbase.example."),
    ],
    "tech-export": [
        ("NORMAL", "NO",
         ["How do I export our workspace?", "I want to download all our data", "Where is the export option?"],
         "Open Workspace > Export and choose what to include. We email a download link to a ZIP file when it is ready."),
        ("NORMAL", "NO",
         ["My export link does not work any more", "The download link for my export expired", "I started an export an hour ago and got nothing"],
         "A large workspace can take up to 2 hours to export, and the link stops working after 7 days. Start a new export from Workspace > Export if the link has expired."),
    ],
    "tech-notifications": [
        ("NORMAL", "NO",
         ["I am not getting notifications", "No alerts show up for me", "Why did my notifications stop?"],
         "Open Settings > Notifications and check that the channel is turned on. Check your Do Not Disturb hours too, because they silence every alert."),
        ("NORMAL", "NO",
         ["I get no notifications on my phone", "The mobile app never alerts me", "Notifications work on my laptop but not on my phone"],
         "On a phone, notifications must also be allowed for Fernbase in the system settings."),
    ],
    "tech-sync": [
        ("NORMAL", "NO",
         ["My changes are not syncing", "I see different notes on my two devices", "How often does Fernbase sync?"],
         "Fernbase syncs every 30 seconds while you are online. Check that both devices are connected."),
        ("NORMAL", "NO",
         ["I worked offline, are my changes lost?", "There is a note with (conflict) in its name, what is it?", "What happens to edits I make without internet?"],
         "Changes made offline are kept on the device for up to 7 days and sent when you reconnect. If two people edited the same note offline, the second version is saved as a copy with (conflict) in its name."),
    ],
    "tech-mobile": [
        ("NORMAL", "NO",
         ["The app crashes on my phone", "The mobile app closes as soon as I open it", "Which phones can run the app?"],
         "The app needs iOS 16 or Android 11, or newer. Install the latest version from the app store first."),
        ("NORMAL", "NO",
         ["Will I lose my notes if I reinstall the app?", "It still crashes after updating", "Is it safe to delete the app and install it again?"],
         "Remove the app and install it again; nothing is lost, because your notes are stored in the cloud."),
    ],
    "other-sales-demo": [
        ("NORMAL", "NO",
         ["Can I book a demo?", "I want someone to show the product to our company", "How do I talk to the sales team?"],
         "Teams of 10 or more people can book a live demo at fernbase.example/demo. It is a 30-minute video call with a product specialist."),
        ("NORMAL", "NO",
         ["We are only four people, can we still get a demo?", "Is there a recorded demo?", "Our team is small, how can we see the product?"],
         "Live demos are for teams of 10 or more, but you can watch the recorded tour at fernbase.example/demo."),
    ],
    "other-feedback": [
        ("NORMAL", "NO",
         ["I have an idea for a new feature", "Where can I send product feedback?", "I want to suggest an improvement"],
         "Send your idea from Help > Send feedback. You can also vote on planned features at fernbase.example/roadmap."),
        ("NORMAL", "NO",
         ["When will dark mode be released?", "Can you tell me the date for the feature I asked for?", "Will my suggestion be built this year?"],
         "The product team reads every idea but does not promise delivery dates. Planned features are listed at fernbase.example/roadmap."),
    ],
    "other-partners": [
        ("NORMAL", "NO",
         ["Do you have a partner program?", "Can my agency resell Fernbase?", "We build integrations, can we work with you?"],
         "Yes. Resellers and integration builders can apply at fernbase.example/partners, and the partner team answers within 10 business days."),
        ("NORMAL", "NO",
         ["How much do resellers earn?", "What is the commission for partners?", "What do I get for bringing you customers?"],
         "Approved resellers receive 20% of the revenue from the customers they bring."),
    ],
    "other-training": [
        ("NORMAL", "NO",
         ["How can I learn to use Fernbase?", "Do you have tutorials?", "Is there a course for new users?"],
         "The free starter course at fernbase.example/learn takes about 20 minutes. Step-by-step guides are in the help center under Guides."),
        ("NORMAL", "NO",
         ["Do you run live training?", "Can I ask questions in a live session?", "Is there a webinar I can join?"],
         "A live webinar with questions runs every Wednesday."),
    ],
    "other-data-privacy": [
        ("NORMAL", "NO",
         ["Where is our data stored?", "Is our data kept in Europe?", "Can we move our workspace to the EU region?"],
         "The workspace owner chooses the EU or the US region when the workspace is created, and the region cannot be changed later."),
        ("NORMAL", "NO",
         ["How do I get a copy of my personal data?", "I want to see what data you hold about me", "Where do I send a data request?"],
         "Use the form at fernbase.example/privacy to ask for a copy of your personal data. We answer within 30 days."),
    ],
    "other-education": [
        ("NORMAL", "NO",
         ["Do you have a discount for schools?", "We are a non-profit, is there a cheaper price?", "Is there a student or education price?"],
         "Verified schools and non-profits get 50% off the Team plan. Apply at fernbase.example/education with an email address from your organisation."),
        ("NORMAL", "NO",
         ["How long does the education discount take to approve?", "I applied for the non-profit discount, when will I hear back?", "When is my school application reviewed?"],
         "Applications are reviewed within 5 business days."),
    ],
}

# Questions the help center has no article for at all.
GREETING = "Hello! Please describe the problem and any error message you see, without sharing passwords or codes."
NO_ARTICLE = [
    # split, handoff, customer message, reply
    ("train", "YES", "Can I pay with cryptocurrency?", NOT_FOUND),
    ("train", "YES", "Do you have a desktop app for Linux?", NOT_FOUND),
    ("train", "YES", "What is the weather like today?", NOT_FOUND),
    ("train", "YES", "Can someone call me on the phone?", NOT_FOUND),
    ("train", "YES", "Does Fernbase connect to my accounting software?", NOT_FOUND),
    ("train", "YES", "Can you write my homework essay for me?", NOT_FOUND),
    ("train", "YES", "Are you hiring developers?", NOT_FOUND),
    ("train", "YES", "What is the limit on API requests?", NOT_FOUND),
    ("train", "NO", "Hello", GREETING),
    ("train", "NO", "I need help", GREETING),
    ("train", "NO", "Something is wrong", GREETING),
    ("train", "NO", "hi, are you there?", GREETING),
    ("validation", "YES", "Where is your office?", NOT_FOUND),
    ("validation", "YES", "Can I print my notes as a book?", NOT_FOUND),
    ("validation", "NO", "Good morning", GREETING),
    ("test", "YES", "Do you offer a lifetime plan?", NOT_FOUND),
    ("test", "YES", "Who is the CEO of Fernbase?", NOT_FOUND),
    ("test", "NO", "Hey, I have a problem", GREETING),
]

# Split by ARTICLE, not by row: the test articles are never seen in training,
# so a good test score shows the model reads the passages instead of
# remembering them.
VALIDATION = {"account-email", "billing-tax", "tech-browsers", "other-feedback"}
TEST = {"account-lost-device", "account-profile", "billing-unknown-charge",
        "billing-refunds", "tech-sync", "other-partners"}
PASSAGES = 3


def split_of(article_id):
    if article_id in VALIDATION:
        return "validation"
    if article_id in TEST:
        return "test"
    return "train"


def passage(article):
    return f"[{article['id']}] {article['title']}: {article['text']}"


def user_turn(articles, question):
    """The text the model receives. The web app builds the very same text."""
    lines = "\n".join(passage(a) for a in articles)
    return f"Help center passages:\n{lines}\n\nCustomer message:\n{question}"


def answer(category, priority, source, handoff, reply):
    return (f"CATEGORY: {category}\nPRIORITY: {priority}\nSOURCE: {source}\n"
            f"HANDOFF: {handoff}\nREPLY: {reply}")


def row(row_id, split, question, articles, category, priority, source, handoff, reply):
    return {
        "id": row_id, "split": split, "question": question,
        "passages": [a["id"] for a in articles],
        "category": category, "priority": priority, "source": source, "handoff": handoff,
        "messages": [
            {"role": "system", "content": SYSTEM},
            {"role": "user", "content": user_turn(articles, question)},
            {"role": "assistant", "content": answer(category, priority, source, handoff, reply)},
        ],
    }


def generate(root=ROOT):
    assert {a["id"] for a in ARTICLES} == set(QUESTIONS), "every article needs its questions"
    rng = random.Random(42)
    pools = {name: [a for a in ARTICLES if split_of(a["id"]) == name]
             for name in ("train", "validation", "test")}
    result = {name: [] for name in pools}

    def others(split, article, count):
        """Passages that do NOT answer the question: one from the same category if there is one."""
        rest = [a for a in pools[split] if a["id"] != article["id"]]
        same = [a for a in rest if a["category"] == article["category"]]
        picked = [rng.choice(same)] if same else []
        picked += rng.sample([a for a in rest if a not in picked], count - len(picked))
        return picked

    for article in ARTICLES:
        split = split_of(article["id"])
        for q, (priority, handoff, asks, reply) in enumerate(QUESTIONS[article["id"]]):
            for i, ask in enumerate(asks):
                shown = others(split, article, PASSAGES - 1) + [article]
                rng.shuffle(shown)
                result[split].append(row(f"{article['id']}-{q}{i}", split, ask, shown,
                                         article["category"], priority, article["id"], handoff, reply))
        # The same kind of question, but its article is missing from the passages:
        # the right answer is now "not found", and a person takes over.
        priority, _, asks, _ = QUESTIONS[article["id"]][0]
        result[split].append(row(f"{article['id']}-missing", split, asks[1], others(split, article, PASSAGES),
                                 article["category"], priority, "NONE", "YES", NOT_FOUND))

    for n, (split, handoff, ask, reply) in enumerate(NO_ARTICLE):
        shown = rng.sample(pools[split], PASSAGES)
        result[split].append(row(f"no-article-{n}", split, ask, shown, "OTHER", "NORMAL", "NONE", handoff, reply))

    root = Path(root)
    root.mkdir(parents=True, exist_ok=True)
    for name, rows in result.items():
        random.Random(42).shuffle(rows)
        text = "".join(json.dumps(r, ensure_ascii=False) + "\n" for r in rows)
        (root / f"{name}.jsonl").write_text(text, encoding="utf8")
        print(name, len(rows), dict(collections.Counter(r["category"] for r in rows)),
              "HIGH:", sum(r["priority"] == "HIGH" for r in rows),
              "NONE:", sum(r["source"] == "NONE" for r in rows))
    return result


if __name__ == "__main__":
    generate()
    # The web app answers from the same articles: keep its copy identical.
    web = ROOT.parent / "web" / "data"
    if web.parent.exists():
        web.mkdir(exist_ok=True)
        (web / "help_center.json").write_text((ROOT / "help_center.json").read_text(encoding="utf8"), encoding="utf8")
        print("copied help_center.json to", web)
