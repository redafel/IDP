# Five-second reading test and load-time measurement — protocol and record sheet

**Purpose.** Check requirement "a plant manager can read today's action in about 5 seconds" (Tab 1) and record page-load
times. This file is a *protocol and blank record sheet*. 


## A. Five-second reading test

**Participants.** 5 attempts (more than one person is better; record who). Someone who has not seen the dashboard
before is the most informative.  Participants: ____ (number of different people).

**Conditions.** Language: EN or AR (alternate between attempts). Device: laptop or phone (alternate).
Browser/version: ______________   Screen size: ______________   URL: https://idpproject.streamlit.app/

**Task script (read aloud, same words every time).**
"This is a plant dashboard. When I say go, find (1) when the battery should be charged today and (2) today's expected
bill. Say the answers out loud as soon as you have both."

**Correct answers (frozen run).** Charge 00:00–03:00 and 12:00–13:00 · expected bill 462.90 SAR.
(Check these against the banner and the first KPI card before you start; if the banner differs, use the banner.)

**Timing.** Open the page first and wait until it has fully rendered. Start a stopwatch at "go" and stop it when the
participant has said *both* answers. If an answer is wrong, record the attempt as **incorrect** and still note the time.

| Attempt | Participant | Language | Device | Time (s) | Both answers correct? |
|---|---|---|---|---|---|
| 1 | P1 (Ridha Alfallani) | EN | Laptop | 3.65 | [confirm] |
| 2 | P1 (Ridha Alfallani) | AR | Laptop | 3.54 | [confirm] |
| 3 | P1 (Ridha Alfallani) | EN | Phone | 3.384 | [confirm] |
| 4 | P2 (Omer Albasha) | EN | Phone | 4.654 | [confirm] |
| 5 | P2 (Omer Albasha) | AR | Phone | 4.325 | [confirm] |

**Participants:** 2 different people (P1 and P2). **Results (n = 5):** mean **3.911 s**, sample SD **0.549 s**, maximum
**4.654 s**; **5 of 5 attempts were ≤ 5 s**. By device: laptop mean 3.595 s (n = 2), phone mean
4.121 s (n = 3). Omer, who had not built the dashboard, was slower (4.654 s and 4.325 s) than the builder
(3.384–3.65 s), which is expected and worth stating. This is a small informal usability check, not a statistical study.
Fill in the last column ("correct?") from what was actually said in each attempt; the 5 s criterion only counts
attempts where both answers were right.

**Statistics** 
 n: 5

Mean: 3.911 seconds

Sample standard deviation (SD): 0.548 seconds

Maximum: 4.65 seconds

Attempts within 5 seconds: 5/5 (100%)

Report: mean, sample standard deviation (n−1), maximum, and how many attempts were ≤ 5 s and correct.
State plainly that n = 5 is a small informal usability check, not a statistical study.

## B. Warm-load measurement (5 loads)

"Warm" = the app is already awake on Streamlit Community Cloud (open the page once, wait for it to render, then measure).

**Method ** Browser: Brave 1.101.63 (Chromium 159). Open a **new private window**, load https://idpproject.streamlit.app/, wait for the first KPI card
to appear, open DevTools → Console and run:

```js
const n = performance.getEntriesByType('navigation')[0];
Math.round(n.loadEventEnd);   // ms from navigation start to the load event
```

(`n.startTime` is 0, so this equals `loadEventEnd − navigationStart`.)

**Important limitation to state in the report.** Streamlit draws the dashboard *after* the browser's load event,
over a WebSocket, so `loadEventEnd` measures when the page shell finished loading, not when the KPI cards appeared.
If you want a user-visible time, also record "time until the first KPI card is visible" from a screen recording
(frame-by-frame), and label it separately.

| Load | loadEventEnd (ms) | Notes |
|---|---|---|
| Warm 1 | 1133 |  |
| Warm 2 | 1138 |  |
| Warm 3 | 1193 |  |
| Warm 4 | 1163 |  |
| Warm 5 | **774** | outlier, cause not confirmed (a cached page is only a guess) |
| Cold (1 reading) | 1199 | single reading, so no SD |

| First contentful paint (2 readings) | ms |
|---|---|
| Reading 1 | 2908 |
| Reading 2 | 2104 |

### Recorded results 

- **Warm loads (n = 5):** 1133, 1138, 1193, 1163 and 774 ms. Mean **1,080 ms**, sample SD **about 173 ms**.
- **Outlier:** the 774 ms reading is an outlier. Its cause is not confirmed (a cached page is only a guess), so repeating
  that load would check it. The other four readings average **about 1,157 ms** with an SD of **about 28 ms**.
  All five readings are kept in the table above.
- **Cold load (n = 1):** **1,199 ms**. It is a single reading, so there is no SD.
- **First contentful paint (n = 2):** 2,908 and 2,104 ms, about **2.5 s** on average.
- **Method:** timings are `loadEventEnd − navigationStart`, measured in Brave 1.101.63 (Chromium 159) on a Streamlit app
  that was already awake. They do not include the time Streamlit Cloud takes to wake a sleeping app.

### How to read these numbers 

`loadEventEnd` marks when the page shell finished loading (about 1.1–1.2 s). Streamlit draws the dashboard after that
event, which is why the first contentful paint (about 2.5 s, n = 2) is the better guide to when a user first sees
content. With only two paint readings and one cold reading, these are indicative figures, not a statistical result.
Repeating the 774 ms load, and taking a few more paint readings, would strengthen them.

If you repeat the 774 ms load, add the new reading as an extra row and keep the original; do not replace it.
Network: [fill in]   Date/time of the measurements: [fill in]
