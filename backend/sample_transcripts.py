"""
MeetMind — Sample Meeting Transcripts for Testing
Each transcript simulates a different meeting type and complexity level.
"""

# ──────────────────────────────────────────────
# Transcript 1: Startup Standup (~350 words)
# Clear owners, deadlines, technical tasks
# ──────────────────────────────────────────────
STARTUP_STANDUP = """
Ravi: Alright everyone, let's keep this quick. It's Monday standup, we've got a lot
to cover before the investor demo on Friday.

Priya: So I finished the authentication flow over the weekend. Login, signup, and
password reset are all working. I still need to add email verification though —
that's blocked on the SendGrid API key. Arjun, can you set that up in the env today?

Arjun: Yeah, I'll get the SendGrid key configured by end of day. I also need to
finish the database migration for the new user profile fields. That should be done
by tomorrow evening.

Ravi: Good. Priya, make sure email verification is testable by Wednesday so we can
demo it Friday. What about the landing page?

Neha: I'm about 70% done with the landing page redesign. The hero section and
feature cards are done. I still need to build the pricing section and the footer.
I'll have a complete version by Thursday morning for review.

Ravi: Perfect. One more thing — we got feedback from the beta users last week. The
main complaints were about slow loading times and the confusing navigation on mobile.
Arjun, can you look into the performance issues? Maybe we need to add lazy loading
for images and optimize the API response times.

Arjun: I'll profile the API endpoints tomorrow and see where the bottlenecks are.
Lazy loading for images is a quick win, I can do that today itself.

Ravi: Great. Neha, for the mobile navigation issue, let's switch to a bottom tab bar
instead of the hamburger menu. Can you prototype that?

Neha: Sure, I'll create a quick prototype in Figma by Wednesday and we can decide
before I code it up.

Ravi: Last thing — everyone please update your task status on the Notion board by
end of day. I need to send a progress report to the investors tonight. Any blockers
besides the SendGrid key?

Everyone: No, we're good.

Ravi: Alright, let's crush it this week. Meeting done.
"""

# ──────────────────────────────────────────────
# Transcript 2: Client Call (~400 words)
# Vague action items, some missing deadlines/owners
# ──────────────────────────────────────────────
CLIENT_CALL = """
Alex: Thanks for joining the call, everyone. So we wanted to go over the current
state of the project and align on next steps.

Client (Mr. Sharma): Yes, we've been reviewing the latest build and overall we're
quite happy with the direction. However, there are a few concerns. First, the
reporting dashboard — the charts are not loading properly on Safari. Our finance
team primarily uses Safari, so this is a big issue for us.

Alex: Understood, we'll prioritize the Safari compatibility fix. I'll have our
frontend team look into it immediately.

Client (Mr. Sharma): Second, we discussed adding an export-to-PDF feature for the
reports last month, but I don't see it in the current build. Where does that stand?

Alex: Right, the PDF export is currently in our backlog. We had deprioritized it
because of the timeline crunch, but if it's important for your team, we can move
it up. How critical is it?

Client (Mr. Sharma): Very. Our board meetings require printed reports. We'd need
this within the next two weeks ideally.

Alex: Okay, we'll commit to delivering the PDF export by end of next week. I'll
get a developer assigned to it today.

Client (Mr. Sharma): Great. Third thing — the user roles and permissions. Right now
everyone can see everything. We need at least three role levels: admin, manager,
and viewer. Admin can do everything, manager can create and edit reports, viewer
can only see reports.

Alex: Makes sense. We actually have the backend support for roles already, it's
just not exposed in the UI yet. We should be able to roll this out in the sprint
after the PDF export.

Client (Mr. Sharma): That works. One last small thing — can we change the primary
color from blue to our brand green? I'll have my designer send over the exact
hex codes.

Alex: Absolutely, that's a quick config change. We'll do it as soon as we receive
the brand colors.

Client (Mr. Sharma): Perfect. I think that covers everything. Let's schedule a
follow-up call in two weeks to review progress?

Alex: Sounds good. I'll send a calendar invite. Thanks, Mr. Sharma.
"""

# ──────────────────────────────────────────────
# Transcript 3: Student Project Meeting (~200 words)
# Short, informal, fewer tasks
# ──────────────────────────────────────────────
STUDENT_PROJECT = """
Amit: Okay guys, so our final year project submission is in three weeks. Where are
we at?

Sneha: I've finished the literature review section. It's about 8 pages. I need
someone to proofread it though.

Amit: I can proofread it this weekend. What about the implementation?

Deepak: The backend API is mostly done. I'm stuck on the image classification
model — the accuracy is only at 72% and we need at least 85% for a decent grade.
I think we need more training data.

Amit: Can we use data augmentation? That might help without needing new data.

Deepak: Good idea, I'll try augmentation techniques this week and see if accuracy
improves.

Sneha: What about the frontend? Nobody has started that yet.

Amit: I'll start the React frontend this week. I should have a basic UI ready by
next Monday. Deepak, can you write the API documentation so I know what endpoints
to connect to?

Deepak: Yeah, I'll create a Swagger doc by Wednesday.

Amit: Cool. Let's all aim to have our parts integrated by two weeks from now, so
we have the last week for testing and the report. Everyone update the shared Google
Doc with your progress.
"""

# Map for easy CLI access
TRANSCRIPTS = {
    "startup": STARTUP_STANDUP,
    "client": CLIENT_CALL,
    "student": STUDENT_PROJECT,
}
