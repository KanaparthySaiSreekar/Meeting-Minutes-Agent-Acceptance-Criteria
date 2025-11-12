# Sample Meeting Transcripts

These sample transcripts can be used to test the Meeting Minutes Agent.

## Sample 1: Product Planning Meeting (With Agenda)

```
Product Planning Meeting - Dashboard Feature
Date: January 15, 2025
Time: 10:00 AM - 10:45 AM

Attendees:
- Sarah Johnson (Product Manager)
- Michael Chen (Engineering Lead)
- Emma Williams (UX Designer)
- David Park (QA Lead)

Agenda:
1. Dashboard feature scope
2. Timeline and milestones
3. Resource allocation
4. Risk assessment

---

Sarah: Good morning everyone. Let's start with item 1 on our agenda - the dashboard feature scope. We've received feedback from 15 enterprise customers requesting real-time analytics.

Michael: I've reviewed the technical requirements. We can implement a real-time dashboard using WebSocket connections. The backend infrastructure is already in place.

Emma: From a UX perspective, I recommend we focus on three key widgets: revenue metrics, user activity, and system health. We tested these with 5 users last week and they resonated well.

Sarah: Excellent. Let's make a decision: we'll scope the MVP to those three widgets. Anything beyond that goes into phase 2.

[Discussion continues on timeline - agenda item 2]

Sarah: Moving to our timeline. Michael, what's realistic?

Michael: We can deliver this by March 15th if we start next week. That gives us 8 weeks for development and testing.

David: I'll need at least 2 weeks for QA. So development cutoff would be March 1st.

Sarah: Agreed. Decision made: March 15th launch date with March 1st code freeze.

[Discussion on resources - agenda item 3]

Sarah: For resources, Michael, how many engineers do you need?

Michael: Two full-time engineers plus one DevOps resource for the real-time infrastructure. I'll lead the technical design.

Emma: I can dedicate 50% of my time to this project. I'll need to coordinate with the design system team.

Sarah: Perfect. David, what about QA resources?

David: I'll assign two QA engineers starting March 1st.

[Risk assessment - agenda item 4]

Sarah: Finally, let's discuss risks. What concerns do we have?

Michael: The main risk is the WebSocket scalability. We should load test with at least 10,000 concurrent connections. I'll work with DevOps on that by February 15th.

Emma: From a UX risk, we need to ensure the dashboard works on mobile. I'll create responsive designs by February 1st.

David: Testing timeline is tight. If development slips, we risk pushing the launch date.

Sarah: Good points. Let's document these risks and have mitigation plans.

---

Summary of Decisions:
1. Dashboard MVP limited to 3 widgets (revenue, activity, health)
2. Launch date: March 15, 2025
3. Code freeze: March 1, 2025
4. Resources: 2 engineers, 1 DevOps, 2 QA, 50% UX designer

Action Items:
- Michael: Complete technical design by January 22
- Michael: Coordinate WebSocket load testing by February 15
- Emma: Deliver responsive dashboard designs by February 1
- Emma: Schedule design system coordination meeting
- David: Assign QA resources for March 1 start
- Sarah: Document risks and mitigation plans by January 18

All agenda items covered. Meeting adjourned 10:45 AM.
```

## Sample 2: Marketing Campaign Retrospective (No Agenda)

```
Marketing Campaign Retrospective
Date: February 3, 2025

Attendees:
- Jennifer Lopez (Marketing Director)
- Tom Bradley (Content Lead)
- Rachel Green (Social Media Manager)
- Kevin Huang (Analytics Manager)

---

Jennifer: Thanks for joining. Let's review our holiday campaign performance. Kevin, can you share the numbers?

Kevin: Sure. We had 2.3 million impressions, 45,000 clicks, and a 3.2% conversion rate. Revenue attributed to the campaign was $890,000 against a budget of $150,000. That's a 5.9x ROI.

Jennifer: Fantastic results! What worked well?

Rachel: The Instagram reels performed exceptionally. Our top reel got 800,000 views and drove 12,000 clicks. The behind-the-scenes content really resonated with our audience.

Tom: The email sequence was also strong. We saw a 28% open rate and 6% click-through rate, both above our benchmarks.

Kevin: Interesting insight - mobile traffic was 73% of all campaign traffic. Desktop was only 27%.

Jennifer: That's a key learning. We need to prioritize mobile-first content going forward. Let's make that a standard practice for all future campaigns.

Rachel: Agreed. I also want to call out what didn't work well. Twitter engagement was disappointing - only 5,000 impressions total. We should reconsider our Twitter strategy.

Tom: I think the blog posts underperformed too. Only 2,000 views across three articles. Maybe blog isn't the right channel for promotional campaigns.

Jennifer: Good points. Decision: we'll reduce Twitter budget by 50% and reallocate to Instagram and TikTok for the next campaign.

Tom: Makes sense. I'll also experiment with shorter-form content instead of long blog posts.

Jennifer: Rachel, you mentioned wanting to try influencer partnerships. Where are we on that?

Rachel: I've identified 5 micro-influencers in our niche. They have between 50K-100K followers each. I estimate $25,000 budget for a partnership campaign. I'd like to move forward with this for Q2.

Jennifer: Let's approve a pilot with 2 influencers first, not all 5. Budget of $10,000 to test. If it works, we'll scale.

Rachel: Perfect. I'll reach out to my top two choices this week.

Kevin: One more thing - our attribution model might be undercounting the campaign impact. I want to implement multi-touch attribution to get better insights.

Jennifer: How long will that take?

Kevin: About 6 weeks to implement and validate. I'll need engineering support for about 20 hours.

Jennifer: Approved. Work with the engineering team and have it ready for our Q2 campaign.

Jennifer: To wrap up, excellent work everyone. The holiday campaign exceeded our goals. Let's apply these learnings to Q2.

---

Meeting concluded.
```

## Sample 3: Engineering Standup (Minimal Structure)

```
Daily Standup - Engineering Team
January 18, 2025

Alex: I finished the user authentication refactor yesterday. Today I'm starting on the API rate limiting feature.

Jordan: I'm still debugging the payment processing issue. It's taking longer than expected - I found a race condition in the transaction handling. Should be done today or tomorrow. No blockers.

Sam: I completed the database migration and it's deployed to staging. Today I'll monitor for any issues and start on the search optimization ticket. I'm blocked on code review for PR #847 though.

Alex: I can review that PR this morning.

Sam: Thanks!

Casey: I'm working on the mobile app push notifications. Found an issue with iOS certificate expiration - I need to coordinate with DevOps to get a new cert. That's blocking me.

Jordan: I can help with the DevOps coordination. Let's chat after standup.

Casey: Perfect, thank you.

Alex: Anyone else have blockers?

[Silence]

Alex: Okay, let's get to work. Good luck everyone!
```

## Usage Instructions

1. Copy any of these transcripts
2. Paste into the Meeting Minutes Agent
3. Click "Summarize"
4. Observe:
   - Summary quality and detail
   - Decisions extracted
   - Action items with owners
   - Agenda coverage (for Sample 1)
   - Different outputs for different transcripts
