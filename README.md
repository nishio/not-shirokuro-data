# Shirokuro Tsukenai Kaigi: lever positions and dialogue analysis data

[日本語](README_ja.md)

## The show

Shirokuro Tsukenai Kaigi ("a meeting that doesn't settle things in black and white") is a YouTube show run jointly by Cybozu and pedantic ([@not_shirokuro](https://www.youtube.com/@not_shirokuro), since February 2026). In each episode, guests discuss a question with two opposing sides, such as remote work and productivity, image-generating AI, or reselling. Each guest shows where they stand between the two sides with a lever on the screen, and moves it during the discussion. They also show their position at the start and at the end, so you can see how their positions moved through the discussion. For some episodes, the [official site](https://cybozu.co.jp/not-shirokuro/) publishes opinions extracted from viewers' comments with Kouchou AI.

These are analysis data that we made by reading the screens and subtitles of the published videos with AI. They are not official data of the show.

## These data

Version 0.3 (2026-12-31; it corrects v0.2, see "Changes from v0.2" below). Covers the 84 episodes published from 2026-02-11 to 2026-11-28. AI read the lever positions shown on the screen, and classified what was said just before large changes. Each episode is identified by its publication date and video id; the URL of each episode is in `episodes.csv`. Links: [the show](https://www.youtube.com/@not_shirokuro), [the show's introduction of the analysis](https://x.com/dangphoto83/status/2129152647043440780) (Japanese), [the aim of the research](https://x.com/nishio/status/2129163416069963863) (Japanese).

## How to use

Pick one episode from `data/episodes.csv` and filter `data/readings.csv` by its `video_id`. Reading the rows of one `mark` in order of `seconds` gives how one person's position moved in that episode. Add `&t=<seconds>s` to the end of the video URL to jump to that moment. Marks such as A, B and C are valid only within one episode. Values are positions on the screen: the same 100 does not mean the same claim across episodes.

## Files (UTF-8 CSV; times are seconds from the start of the video)

- `episodes.csv` (84 rows): video id, publication date, title and video URL.
- `readings.csv` (8,598 rows): one row is one reading of an image. Keys are `video_id`, `seconds` and `mark`. `gauge_visible` says whether the scale was on screen; `value` is the 0–100 value read from the screen. Rows without a scale have an empty `mark`. An empty `value` is missing; 0 is a real value. The top of the video was checked every 5 seconds and images were chosen from stretches with little change, so the rows are not evenly spaced. All 3,080 stretches were extracted, and the published table has 2,922 (video, time) pairs. 1,123 rows have an empty value. `read_by` says how the value was read: each guest appears on the scale as a face icon with the value written on it, and `read_by` is `digits` when that number was visible, `position` (553 rows) when the number was hidden and the value was read from where the face sits on the scale. It is empty when there is no value. The value did not necessarily stay the same between adjacent records.
- `positions.csv` (259 rows): the start and end value of each mark, with the time each was read. `start` is the first valid value after the first heading appears (when there is no heading, as a rule after 3 minutes); it can pick up the initial position of 50. `start2` is a separate definition set afterwards: for each mark that left 50 within the first 10 minutes, take the time it first left, and use the first valid value after the latest of those times. `end` is the last valid value. The "spread" of an episode is the difference between the largest and smallest value among its marks.
- `changes.csv` (1,565 rows): changes of each mark's position between stretches where three or more images 5 seconds apart continue. `previous_seconds` is the time of the reading compared against, `seconds` is the start of the new stretch, `before`/`after` are the values, and `delta` is after − before. The timing is less precise than a record of the moment something was said or the moment a guest moved the lever.
- The 1,104 rows with an absolute change of 20 or more have `flags`, which AI assigned by reading the subtitles just before. The first letter is the main class: c condition / splitting into cases, o other argument or analogy, f fact / data, a acknowledging the other side's point, e personal experience, s reflecting on one's own premise, m difference in the meaning of words, t trying something on the spot, x hard to judge or moderation. `doubtful` is 1 when the scale or mark may have been misread, 0 when no such issue was noted. Changes under 20 were not classified, and both columns are empty. The classes are interpretations of what was observed, not labels that establish cause.
- `audience.csv`: only the 5 episodes with Kouchou AI data. `opinions` is the number of opinions extracted (not the number of people or comments), `topical` is the number of opinions about the episode's question, and `topical_matched` is how many of those matched one of the show-side points. `move_points` is the number of show-side points made from large moves, and `move_points_matched` is how many of them matched one or more viewer opinions.

## Reproducing the figures

Run `python3 scripts/summary.py` with Python 3.11 or later (no extra packages).

- Of the large changes, leaving out those that may have been misread and those whose main class is x, there are 1,037: 208 are conditions / splitting into cases and 164 are facts / data. Moments without a move were not given the same classification.
- Of the same 1,037, the final value is closer to the value before the change than after it in 400. One person can have several changes.
- With `start`, the spread is smaller at the end in 66 of 84 episodes; with `start2`, in 78 of 84. The show's initial placement and moves toward the center also change the spread.
- In the 5 episodes matched with viewer opinions, 55 of 56 points from large moves had a matching opinion. Conversely, of 6,630 opinions about the question, 3,230 matched a show-side point. The units of the denominators differ.

## Changes from v0.2

v0.2 left a value empty whenever the number on a face was hidden, and this made the times of some changes late. v0.3 corrects it.

- **What was wrong.** The number is hidden when another face overlaps it or when the bottom edge of the picture cuts it off. If a guest moved while the number was hidden, the change was recorded at the time the number next became visible, which could be minutes later. If the guest moved and moved back while it was hidden, the change was missing. The error was not random: faces overlap when positions are close, so v0.2 made the positions at the end look farther apart than they were.
- **What we corrected.** Each value has a fixed place on the scale, so we read 553 hidden values from the position of the face, in stretches where the picture stayed the same for 15 seconds or more. A program decided 505; for the other 48, AI (Claude) looked at the picture. Both kinds are marked `position` in the new column `read_by`, which does not tell them apart. No value whose number was visible was changed. In shorter stretches, hidden values are still empty.
- **How we checked.** Where the number is visible, the values that the program accepts agree with it: of 3,797 accepted values, none differed by 10 or more and two differed by 5. For another 324 the program was not sure enough; hidden values of that kind are the 48 that AI looked at. AI also compared 25 randomly chosen new or corrected large changes with the pictures before and after; all 25 agreed.
- **What changed in the data.** 80 episodes have at least one changed value or change row; they are listed below. Changes of 20 or more went from 982 to 1,104. 871 of them have the same time, mark, values and previous reading time as in v0.2 and keep their `flags`; the other 233 were classified from the subtitles with the same instructions and model as before. 41 of the 233 differ from v0.2 only in the previous reading time; for 8 of these the main class changed even though the change itself did not. The viewer-opinion matching was done again for the 2 episodes that gained large-move points (`naLCjAM8R5g`, `2d9XJKmtJsk`). All opinions of these episodes were judged again by AI, so `topical` and `topical_matched` moved a little too.
- **Did the conclusions change?** The direction did not, but the positions at the end are closer together than v0.2 showed. The average spread at the end went from 37.3 to 34.0 (smaller in 14 episodes, larger in none). The average spread at the start also changed: 66.7 to 63.3 with `start` and 76.8 to 78.0 with `start2`. So the average narrowing stayed about the same with `start` (29.4 to 29.3) and grew with `start2` (39.6 to 44.0). The spread is smaller at the end in 66/84 with `start` (v0.2: 66/84) and 78/84 with `start2` (v0.2: 75/84). The final value is closer to before the change in 400/1,037 (0.39; v0.2: 346/927, 0.37). The two most common classes are o (other argument), 0.24, and c (condition / splitting into cases), 0.20 (v0.2: 0.23 and 0.19).

<details><summary>Episodes with corrected values (80)</summary>

1ZJqicCtaAY, 1lpxh1uvgV0, 2-1ljbJbIKU, 23ZGxgnq8mg, 2DV-l5d1pLE, 2Io9zxhg05U, 2d9XJKmtJsk, 3Tc7AJdOgXs, 503REWXXMeI, 5jXjwmlYuZk, 6JwO2tROvwo, 6RU3rUXA5eI, 6_LCHOqAPFw, 7ggUrv-36cw, 8yqJGfuaPDs, 9-Yi1zv6RFw, 9RL4iPDPg9E, A8YADxxPV5U, C7txMZ2uUg4, ELeVoWXqF-s, EqY5yRTSb84, HtyfN7nYc40, JSt0SXjA1-A, KGNnyO7Ge5M, L66YomP7WOk, LbSnS-1e65Y, LjRdlaNJ9M4, NqgrG8y98l8, OE1LZjKNC2s, Ob1vFkJ6K-g, P0E394LY1ZE, PQJmJdInH_U, PWgOfJqqdNo, Pa5l86yNaa8, PcJenAW725o, Qh7ytrBwMio, W9Gjf1OPvg8, WYTyLNwG9hA, XvTL9Znb5PU, Y3SAvn9m7Kk, YWxskyXizYY, YtiYsLSYsyI, ZNZaEmF6NNo, ZTk33qUo2JQ, _YiCWiB20jA, _mzjiD7hHSg, akkVO9ZWL2c, eLJYB6jtMsE, eP7nnxAvc_0, emVzXtidExA, f4FBNDe1Hv4, fngQdtYfVuQ, g6HwKxp6A58, gBNKmNZGCPw, goTPtTXUu6Y, hGdbIzNsDw8, h_vAfbIs-7w, iENVIgPZH8E, jGuajhMdnIc, jR5ncwrKuJI, jsK71jdjACE, kW5jueyrzT8, lH9uWNfdIFM, lzSgAWKQS24, m7mFxSXkzuU, nOBCA0XUniA, nXqiIEVFaPk, naLCjAM8R5g, ovd3H18nK7U, pL10TfOpDXk, prGHQG4gKns, qrCB6PkC5fI, rfHAhinTSPk, syyGK2QLdXY, t5p5cO4DbGM, tqGniIWLnss, ucXNoD0vMBg, vvbWJ5IXNIs, wEBrSZey_mc, zPKUJziw23k

</details>

## Changes from v0.1

v0.1 (2026-12-07) had a timing error in the lever readings, and v0.2 (2026-12-21) corrected it. The numbers in this section are those of v0.2.

- **What was wrong.** Each stretch with little change was read from one image. For many stretches that image was a frame of the whole screen taken every 60 seconds. We assumed this frame showed the moment at the start of its 60-second interval. In fact ffmpeg's fps filter places each output frame at the middle of its interval, so the frame showed the screen about 27 seconds later. When a stretch ended less than about 27 seconds after the time we assumed for its frame, its value was read from the next stretch's picture.
- **What we corrected.** 241 readings in 75 episodes had been read from a picture outside their own stretch. 86 now use another reading of the same picture. 142 were read again by AI (Claude) from the correct picture. In 13, only the heading differed, so the values were kept. In 18 places, a value that had been missing was filled in from a picture whose time is now known.
- **What changed in the data.** 74 episodes have at least one changed value or change row; they are listed below. Changes of 20 or more went from 936 to 982. 761 are the same as in v0.1 (same time, mark, values and previous reading time) and keep their `flags`. The other 221 were classified again from the subtitles at the corrected times, with the same instructions and model as v0.1. Of the viewer-opinion matching, the 2 episodes whose large-move points changed (`naLCjAM8R5g`, `2d9XJKmtJsk`) were matched again; the other 3 reuse the v0.1 matching.
- **Did the conclusions change?** No. The comparisons listed under "Reproducing the figures" went from 65/84 and 74/84 to 66/84 and 75/84 (spread smaller at the end), and from 328/866 (0.38) to 346/927 (0.37) (final value closer to before the change). The share of c (condition / splitting into cases) among classified large changes went from 0.21 to 0.19, and c and o are still the two most common classes. For changes that only moved in time, the re-read gave the same main class in only 45 of 102: the class depends on which part of the subtitles is read, so read single classes with care.

<details><summary>Episodes with corrected values (74)</summary>

1ZJqicCtaAY, 1lpxh1uvgV0, 2-1ljbJbIKU, 23ZGxgnq8mg, 24j92inathQ, 2DV-l5d1pLE, 2Io9zxhg05U, 2d9XJKmtJsk, 3Tc7AJdOgXs, 503REWXXMeI, 5jXjwmlYuZk, 6JwO2tROvwo, 6T5V1NEWO4Q, 6_LCHOqAPFw, 7ggUrv-36cw, 8yqJGfuaPDs, 9-Yi1zv6RFw, 9RL4iPDPg9E, A8YADxxPV5U, C7txMZ2uUg4, ELeVoWXqF-s, EqY5yRTSb84, JSt0SXjA1-A, KGNnyO7Ge5M, L66YomP7WOk, NqgrG8y98l8, OE1LZjKNC2s, Ob1vFkJ6K-g, P0E394LY1ZE, PQJmJdInH_U, PWgOfJqqdNo, PcJenAW725o, Qh7ytrBwMio, W9Gjf1OPvg8, WYTyLNwG9hA, XvTL9Znb5PU, Y3SAvn9m7Kk, YWxskyXizYY, YtiYsLSYsyI, ZNZaEmF6NNo, _YiCWiB20jA, _mzjiD7hHSg, akkVO9ZWL2c, eLJYB6jtMsE, eP7nnxAvc_0, emVzXtidExA, f4FBNDe1Hv4, fngQdtYfVuQ, g6HwKxp6A58, gBNKmNZGCPw, goTPtTXUu6Y, hGdbIzNsDw8, h_vAfbIs-7w, jGuajhMdnIc, jR5ncwrKuJI, jsK71jdjACE, kW5jueyrzT8, lH9uWNfdIFM, lzSgAWKQS24, m7mFxSXkzuU, nOBCA0XUniA, nXqiIEVFaPk, naLCjAM8R5g, ovd3H18nK7U, pL10TfOpDXk, qrCB6PkC5fI, syyGK2QLdXY, t3g8JseIgPU, tqGniIWLnss, ucXNoD0vMBg, vvbWJ5IXNIs, wEBrSZey_mc, ygCX8UtTnXo, zPKUJziw23k

</details>

## Next update

Add episodes keyed by video id. Prepare the channel's video ids one per line, and `python3 scripts/new_videos.py < channel-ids.txt` lists the URLs not yet included. With yt-dlp, `yt-dlp --flat-playlist --print id 'https://www.youtube.com/@not_shirokuro/videos'` gives the list. Check whether each new video is an episode, and run the same analysis. Whether an edited or re-uploaded video counts as the same episode is decided by checking the original video.

After updating the analysis TSVs, `python3 scripts/export.py <analysis directory> <new output directory>` extracts the published columns. The inputs are `episodes.tsv`, `lever/<video id>.tsv`, `lever/positions.tsv`, `lever/moves.tsv`, `lever/moves_read.tsv`, `lever/fixes.tsv` (optional; the readings taken from the position) and `followup/task2/{clusters,points_hits}.tsv`. Give a new directory as the output. Compare existing video ids and values with the previous version; if anything is corrected, record the episode and the reason, and raise the version. Do not add zero rows for new episodes without viewer-opinion analysis.

## License

The analysis data, scripts and documentation are licensed under CC BY 4.0 (`LICENSE`). The videos, images, subtitles, episode titles and the texts of viewer comments belong to their providers; refer to the original videos and other sources.
