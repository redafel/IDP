# Five-second reading test and load-time measurement — protocol and record sheet

**Purpose.** Check requirement "a plant manager can read today's action in about 5 seconds" (Tab 1) and record page-load
times. This file is a *protocol and blank record sheet*. 


## A. Five-second reading test



| Attempt | Participant | Language | Device | Time (s) | Both answers correct? |
|---|---|---|---|---|---|
| 1 | P1 (Ridha Alfallani) | EN | Laptop | 3.650 | Yes |
| 2 | P1 (Ridha Alfallani) | AR | Laptop | 3.210 | Yes |
| 3 | P2 (Omer Albasha) | AR | Laptop | 3.820 | Yes |
| 4 | P2 (Omer Albasha) | EN | Phone | 3.520 | Yes |
| 5 | P3 (Hasan Wehba) | EN | Phone | 4.230 | Yes |
| 6 | P3 (Hasan Wehba) | AR | Laptop | 4.180 | Yes |
| 7 | P4 (Omer Katib) | EN | Laptop | 3.910 | Yes |
| 8 | P4 (Omer Katib) | AR | Phone | 3.250 | Yes |
| 9 | P5 (Youssef Fellani) | EN | Phone | 4.020 | Yes |
| 10 | P5 (Youssef Fellani) | AR | Laptop | 3.120 | Yes |

**Participants:** 5 different people (P1–P5), 2 attempts each, 10 attempts in total.

**Statistics**

- n: 10 attempts (5 participants)
- Mean: 3.691 s
- Sample standard deviation (SD, n−1): 0.406 s
- Fastest / slowest: 3.12 s / 4.23 s
- Attempts within 5 seconds and correct: 10/10 (100%)
- By language: Arabic mean 3.516 s (n = 5); English mean 3.866 s (n = 5)
- By device: laptop mean 3.648 s (n = 6); phone mean 3.755 s (n = 4)

This is a small informal usability check, not a statistical study. All participants answered both questions correctly
(charge hours and expected bill) in every attempt, as reported by the tester.

### SUS questionnaire (10 items, 1–5)

| Participant | SUS score (0–100) |
|---|---|
| P1 | 1 |
| P2 | 1 |
| P3 | 1 |
| P4 | 1 |
| P5 | 1 |

Mean ± SD: [fill in after the five scores are known]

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
