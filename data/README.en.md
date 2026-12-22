# Raw data

[한국어](README.md) | English

This data lets you recompute the numbers in the tables of the [report](../README.en.md). The recordings, the sound clips cut from them, the trained models, and the training programs are not included. The reasons are in [section 9](../README.en.md#9-ethics-and-what-is-published) of the report.

| Name | Content |
|---|---|
| [score.py](score.py) | Recomputes the numbers and 95% intervals in the tables for stages A–E (its output is in Korean) |
| [key_logs](key_logs) | Logs of which key was pressed when, for all nine recordings |
| [results](results) | Model outputs for each test sound (probabilities of 36 keys) and summaries |
| [C2_talking.csv](C2_talking.csv) | Whether each of the 900 presses in C2 was made while talking (1) or paused (0) |

## Recomputing

You need only Python and numpy. It takes 1–2 minutes.

```
pip install numpy
python score.py
```

score.py does not compute the extra experiments (background music, gate threshold, number of samples), the chat transfer test, or the live typing test. Values for the extra experiments and the transfer test are in the summary json files inside results. The raw record of the live test is not included.

## key_logs

Folder names match the recording names in section 3 of the report. All passwords are random fakes made for this experiment, and the chat sentences were also written for it.

- `events.jsonl`: one event per line. `t` is a time in seconds (time since the PC was turned on), so only the difference between two times is meaningful.
  - `press`, `release`: when a key was pressed and released. `key` is the key, `ch` is the character entered on screen, `item` is the number of the sentence or password, and `rep` is which repetition it was.
  - `other`: keys outside the 36 (space, backspace, Enter and so on)
  - `item`: when one sentence or password was finished. `text` is what was typed.
- `items.json`: the order in which sentences or passwords were shown
- `meta.json`: keyboard, microphone, distance, start time. The field for the typist's name was removed.
- `qc.json`: recording checks. `clips` is the number of key sounds used for testing or training.

## results

Open `npz` files with numpy. `prob` holds the probabilities of the 36 keys (in the order 0–9, a–z) for each test sound, and `y` is the correct answer. `seed0`, `seed1` and `seed2` at the end of a file name are repeated runs of the same condition.

| Folder | How to read the names |
|---|---|
| A | `A1`, `A2`: one recording split into five for testing. `A1_to_A2`: trained on A1, tested on A2. `background`: only the background sound just before the press. `shuffled`: shuffled labels |
| B | `same`: same recording. `own`: trained on a separate recording that went through the same processing. `raw`: trained on unprocessed sound. The name of the processing follows |
| C | Same as B. `_g6` means the mic input was raised by 6 dB |
| E | `e1`, `e2`, `e3`: attackers E1, E2 and E3a. `5min` to `all`: amount of chat heard. `e1x`, `e2x`: transfer tests trained without one of the chat recordings. `filter`: results with stream processing |
| D | `D_kb_all`: other keyboard only. `da_e2`: practice on the other keyboard, then 5 minutes of chat. `nohammer`: without keys that overlap construction noise. `filter`: results with stream processing |
| more | `bgm`: background music level (-dB). `n3` to `n15`: samples heard per key. `voice`: simulation with synthetic speech mixed in. `strong`: an attacker with extra methods. `gate_sweep`: gate thresholds |

The processing names are `codec` (streaming compression), `speex`, `gate` (noise gate), and `rnnoise`. When there are several, they are joined in the order applied. `rngate` means `rnnoise` followed by `gate`.
