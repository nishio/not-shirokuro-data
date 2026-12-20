# Shirokuro Tsukenai Kaigi: lever positions and dialogue analysis data

[日本語](README_ja.md)

## The show

Shirokuro Tsukenai Kaigi ("a meeting that doesn't settle things in black and white") is a YouTube show run jointly by Cybozu and pedantic ([@not_shirokuro](https://www.youtube.com/@not_shirokuro), since February 2026). In each episode, guests discuss a question with two opposing sides, such as remote work and productivity, image-generating AI, or reselling. Each guest shows where they stand between the two sides with a lever on the screen, and moves it during the discussion. They also show their position at the start and at the end, so you can see how their positions moved through the discussion. For some episodes, the [official site](https://cybozu.co.jp/not-shirokuro/) publishes opinions extracted from viewers' comments with Kouchou AI.

These are analysis data that we made by reading the screens and subtitles of the published videos with AI. They are not official data of the show.

## These data

First version, v0.1. Covers the 84 episodes published from 2026-02-11 to 2026-11-28. AI read the lever positions shown on the screen, and classified what was said just before large changes. Each episode is identified by its publication date and video id; the URL of each episode is in `episodes.csv`. Links: [the show](https://www.youtube.com/@not_shirokuro), [the show's introduction of the analysis](https://x.com/dangphoto83/status/2129152647043440780) (Japanese), [the aim of the research](https://x.com/nishio/status/2129163416069963863) (Japanese).

## How to use

Pick one episode from `data/episodes.csv` and filter `data/readings.csv` by its `video_id`. Reading the rows of one `mark` in order of `seconds` gives how one person's position moved in that episode. Add `&t=<seconds>s` to the end of the video URL to jump to that moment. Marks such as A, B and C are valid only within one episode. Values are positions on the screen: the same 100 does not mean the same claim across episodes.

## Files (UTF-8 CSV; times are seconds from the start of the video)

- `episodes.csv` (84 rows): video id, publication date, title and video URL.
- `readings.csv` (8,565 rows): one row is one reading of an image. Keys are `video_id`, `seconds` and `mark`. `gauge_visible` says whether the scale was on screen; `value` is the 0–100 value read from the screen. Rows without a scale have an empty `mark`. An empty `value` is missing; 0 is a real value. The top of the video was checked every 5 seconds and images were chosen from stretches with little change, so the rows are not evenly spaced. All 3,080 stretches were extracted, and the published table has 2,922 (video, time) pairs. 1,665 rows have an empty value. The value did not necessarily stay the same between adjacent records.
- `positions.csv` (259 rows): the start and end value of each mark, with the time each was read. `start` is the first valid value after the first heading appears (when there is no heading, as a rule after 3 minutes); it can pick up the initial position of 50. `start2` is a separate definition set afterwards: for each mark that left 50 within the first 10 minutes, take the time it first left, and use the first valid value after the latest of those times. `end` is the last valid value. The "spread" of an episode is the difference between the largest and smallest value among its marks.
- `changes.csv` (1,336 rows): changes of each mark's position between stretches where three or more images 5 seconds apart continue. `previous_seconds` is the time of the reading compared against, `seconds` is the start of the new stretch, `before`/`after` are the values, and `delta` is after − before. The timing is less precise than a record of the moment something was said or the moment a guest moved the lever.
- The 936 rows with an absolute change of 20 or more have `flags`, which AI assigned by reading the subtitles just before. The first letter is the main class: c condition / splitting into cases, o other argument or analogy, f fact / data, a acknowledging the other side's point, e personal experience, s reflecting on one's own premise, m difference in the meaning of words, t trying something on the spot, x hard to judge or moderation. `doubtful` is 1 when the scale or mark may have been misread, 0 when no such issue was noted. Changes under 20 were not classified, and both columns are empty. The classes are interpretations of what was observed, not labels that establish cause.
- `audience.csv`: only the 5 episodes with Kouchou AI data. `opinions` is the number of opinions extracted (not the number of people or comments), `topical` is the number of opinions about the episode's question, and `topical_matched` is how many of those matched one of the show-side points. `move_points` is the number of show-side points made from large moves, and `move_points_matched` is how many of them matched one or more viewer opinions.

## Reproducing the first version's figures

Run `python3 scripts/summary.py` with Python 3.11 or later (no extra packages).

- Of the large changes, leaving out those that may have been misread and those whose main class is x, there are 866: 178 are conditions / splitting into cases and 143 are facts / data. Moments without a move were not given the same classification.
- Of the same 866, the final value is closer to the value before the change than after it in 328. One person can have several changes.
- With `start`, the spread is smaller at the end in 65 of 84 episodes; with `start2`, in 74 of 84. The show's initial placement and moves toward the center also change the spread.
- In the 5 episodes matched with viewer opinions, 49 of 50 points from large moves had a matching opinion. Conversely, of 6,631 opinions about the question, 3,248 matched a show-side point. The units of the denominators differ.

## Next update

Add episodes keyed by video id. Prepare the channel's video ids one per line, and `python3 scripts/new_videos.py < channel-ids.txt` lists the URLs not yet included. With yt-dlp, `yt-dlp --flat-playlist --print id 'https://www.youtube.com/@not_shirokuro/videos'` gives the list. Check whether each new video is an episode, and run the same analysis. Whether an edited or re-uploaded video counts as the same episode is decided by checking the original video.

After updating the analysis TSVs, `python3 scripts/export.py <analysis directory> <new output directory>` extracts the published columns. The inputs are `episodes.tsv`, `lever/<video id>.tsv`, `lever/positions.tsv`, `lever/moves.tsv`, `lever/moves_read.tsv` and `followup/task2/{clusters,points_hits}.tsv`. Give a new directory as the output. Compare existing video ids and values with the previous version; if anything is corrected, record the episode and the reason, and raise the version. Do not add zero rows for new episodes without viewer-opinion analysis.

## License

The analysis data, scripts and documentation are licensed under CC BY 4.0 (`LICENSE`). The videos, images, subtitles, episode titles and the texts of viewer comments belong to their providers; refer to the original videos and other sources.
