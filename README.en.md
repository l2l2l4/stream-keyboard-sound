# Can Keyboard Sounds on a Stream Leak Your Password?

[한국어](README.md) | English

We typed and recorded about 10,000 keystrokes to measure whether someone watching a stream could guess a password from keyboard sounds alone. (December 2026)

**Answer: it depends on the conditions.** If a viewer has collected about 20 minutes of the streamer's chat typing, and the streamer types a password without talking and without a noise suppression filter, it is worth worrying about. With noise suppression followed by a noise gate, the password was never guessed in this experiment.

![How often an 8-character password was guessed within 10 tries under each stream setup. No filter 21.9%, noise suppression only 2.8%, gate then noise suppression 1.9%, noise suppression then gate 0%](images/en/answer.png)

- [Plain-language summary](#plain-language-summary): you can stop after this part.
- [Detailed report](#detailed-report): methods, all numbers, limitations, references.
- [Raw data](data/README.en.md): key press logs, model outputs, and a program that recomputes the numbers in the tables.

---

# Plain-language summary

## Why we measured this

In December 2026, word spread that AI can work out what you type from the keyboard sounds in a stream. Posts said some streamers were taking down videos that contained keyboard sounds ([Gameple article](https://www.gameple.co.kr/news/articleView.html?idxno=217295), [Gigglehd post](https://gigglehd.com/gg/soft/19481884), both in Korean). In the posts we read, we found no case where a password had actually been stolen. A search also turned up a post claiming real victims, but we could not read the original, so we could not confirm it.

Research on guessing keys from keyboard sounds already exists, and a figure of 95% is often quoted. But that figure comes from pressing the keys of a single laptop one at a time and recording them. A stream has noise suppression filters, compression, and speech mixed in. So we asked:

> Is it reasonable for VTubers to worry as much as they do now about leaking passwords through keyboard sounds while streaming?

## How can a viewer guess letters from sound?

Each key sounds slightly different. They sound alike to people, but a computer can tell them apart. The catch is that it must first learn which sound belongs to which letter, and a stream hands over the answers.

1. **The streamer types in chat.** The keyboard sound goes out on the stream, and the typed text appears on screen.
2. **The viewer learns from the VOD.** By pairing sounds with letters, they learn "this sound is ㅋ, this sound is ㅏ".
3. **The streamer types a password.** It is hidden on screen, but the sound goes out. The viewer guesses it using what they learned.

The "viewer" in this experiment is a program that does step 2 automatically. It was not told when each key was pressed. It got only the sound and the text shown on screen.

## A real example: `3cgwxd69`

Below is the sound of actually typing `3cgwxd69`, a fake password generated at random for this experiment. Bold characters are the ones the model got right.

![Waveform of typing the dummy password 3cgwxd69. Without a filter the model gets 7 of 8 characters, with noise suppression 5, and with a gate added there is no sound](images/en/example.png)

| Stream setup | Model's first answer | Rank of the correct password |
|---|---|---|
| No filter | `3cgwxd6g` (7 correct) | **2nd**. Guessed on the second try |
| Noise suppression (RNNoise) only | `rcgwxdul` (5 correct) | Not in the top 10,000 |
| Noise suppression, then gate | No sound, so no answer | - |

With noise suppression on, the loudest sound in this example shrinks to about 1/270, so you can barely hear it. Yet when amplified 200 times, the key marks are still there, and the model got 5 of the 8 characters. **Not being able to hear it does not mean it is gone.**

We picked this example because it explains things well. When the same password was typed two more times, even without a filter it ranked 713th once and was outside the top 10,000 the other time. The average over all 120 attempts is the chart at the top.

## Guessing a key is not the same as guessing a password

"90% accurate on keyboard sounds" does not mean 90% of passwords are guessed. For 8 characters, the model has to be right eight times in a row.

| Chance of guessing one key | Chance of getting all 8 characters at once |
|---|---|
| 95% | 66% |
| 90% | 43% |
| 75% | 10% |
| 50% | 0.4% |

So this report judges by "the chance of guessing an 8-character password within 10 tries". We chose that number because many sites lock you out after several failed logins. The criteria were set before we saw any password result.

| Chance within 10 tries | Verdict |
|---|---|
| 10% or more | Worth worrying about |
| 1–10% | Depends on the conditions |
| Under 1% | The current level of worry is overblown |

## What made the difference?

**1. Whether noise suppression was on.** A viewer who learned from 180 chat sentences (about 20 minutes of nonstop typing) guessed the password within 10 tries 21.9% of the time with no filter, and 2.8% with noise suppression (RNNoise).

**2. The order of the filters.** The same two filters give different results in a different order. A gate is a doorkeeper that opens only for loud sounds.

- With the gate first, it hears the loud key sound before it is reduced, and opens. 1.9%
- With noise suppression first, the key sound is already too quiet to open the gate. 0%, complete silence

**3. Whether the streamer was talking.** Speech covers the key sounds. In a different experiment that favored the attacker more, with no filter, the rate was 46.6% when typing during a pause in speech and 8.5% when typing while talking. With noise suppression on, it was 4.4% and 0.2%.

**4. How long the viewer listened.** Measured on sound before compression, 5 minutes of chat gave 0.8%, 10 minutes 5.6%, 15 minutes 25.6%, and 20 minutes 34.7%. It was still rising at 20 minutes.

**5. Whether the model learned from that streamer's own sound.** A model trained only on another keyboard was at the level of random guessing, and its password rate was 0%. Even an attacker who practiced on another keyboard and then heard 5 minutes of the streamer's chat reached only 0.6% after streaming compression. However, we tested only one other keyboard.

## Is it safe to hide the chat window?

No. If **another stream** that shows the chat is still available, the viewer can learn from that. We trained a model on two recordings where the chat was visible and gave it only the sound of the remaining one. This is what it wrote down.

| What was typed | What the model transcribed from sound alone |
|---|---|
| 박수 쳐 주세요 ㅋㅋㅋ ("Please clap, lol") | 박수 쳐 젱 ㅋㅋ |
| 이제 다시 집중해서 게임 할게요 ("OK, I'll focus on the game again") | 이제ㅔ 다시 집ㄱㅈㅇ해서 게임 할ㄹ게요 |
| 성공! 2분 48초 걸렸어요 ("Done! It took 2 min 48 s") | 성공1분 초 걱초 ㄱㄹ렷ㅇ요 |

These are the first sentences of each recording, not hand-picked. The model does not distinguish Shift, so an exclamation mark comes out as 1 and ㅆ as ㅅ. There was no filter and no talking, and about one key in four is wrong.

## What streamers can do

1. **Mute your mic when you type a password.** If no sound goes out, there is nothing to guess from. It costs almost nothing and is the surest option.
2. **Let a password manager fill it in.** No key presses, no sound.
3. **In the OBS mic filters, put noise suppression on top and the noise gate below it.** Use RNNoise as the suppression method. If you lower the gate threshold a lot because your voice cuts out, the sound starts leaking again.
4. **Turn on two-factor authentication.** Even if the password leaks, the account is not opened right away.

Items 1, 2 and 4 are common-sense precautions, not things we measured. Item 3 was measured by running the sound through the filters in order.

## Read these results with care

- One person typed, with one microphone placed 12 cm from the keyboard. We cannot say the results hold for every streamer.
- 0% means "never guessed in this experiment". It does not mean it will never be possible.
- We tried only one or two attack methods. Better methods, or several hours of material, could do better.
- We did not test VODs uploaded to a real streaming platform. The compression was imitated on a computer.
- All passwords were random fakes. Passwords that contain words or birthdays may be easier to guess.
- We did not test an attacker who corrects mistakes with an LLM, or who buys the same keyboard as the streamer to practice on. Other studies suggest both help the attacker ([details](#two-attacks-we-did-not-measure-but-should-consider)).

---

# Detailed report

1. [The attacker and the question](#1-the-attacker-and-the-question)
2. [Prior work](#2-prior-work)
3. [Recordings](#3-recordings)
4. [Methods](#4-methods)
5. [Results](#5-results)
6. [Overall verdict](#6-overall-verdict)
7. [Limitations](#7-limitations)
8. [What we fixed and what we did not do](#8-what-we-fixed-and-what-we-did-not-do)
9. [Ethics and what is published](#9-ethics-and-what-is-published)
10. [References](#10-references)

## 1. The attacker and the question

The attacker is a viewer who watches the stream or downloads the VOD.

| Has | Does not have |
|---|---|
| The sound that went out on the stream (after filters and compression) | The original microphone sound |
| Public VODs | The exact time each key was pressed |
| Chat and search terms visible on screen | Any access to the streamer's PC or room |

For a password to leak, all of the following must hold. We measured 2–5 by experiment. Items 1 and 6 cannot be measured here.

1. The password is typed by hand while the mic is on.
2. The key sounds survive noise suppression and the gate.
3. They are not buried under speech or background sound.
4. Sounds typed in sequence can be separated into single keys.
5. Each key is guessed accurately enough.
6. The guess lands within the login attempt limit, and there is no two-factor authentication.

## 2. Prior work

| Study | Conditions | Result | Compared with a stream |
|---|---|---|---|
| Harrison et al. 2023 [1] | One MacBook, 25 presses per key, one recording split for testing | 95% from a phone recording, 93% over Zoom | The source of the often-quoted 95%. Zoom noise removal was at its lowest level |
| Przybytniowska et al. 2026 [2] | Built-in MacBook mic, quiet room and noise | 8.4% when trained on quiet sound and tested in noise, 72% when trained in noise (36 keys) | Does not cover speech or OBS filters |
| Transforming Keystroke Noise to Text [3] | 4 laptops, attacker without labels, English sentences | 0.941 on average at 150 keystrokes (edit-distance score) | Measured with the meeting software's noise removal turned off. Random passwords not covered |
| Zhuang et al. 2009 [4] | A little over 10 minutes of English, starting without labels | More than 90% of characters recovered | Much of this comes from the language model. Random 8-character passwords also reached 77% within 20 tries |
| DECKER 2026 [5] | Keyboards never seen before | 49.6% with existing methods, 81.3% with the new one | Attacks trained on other keyboards can work, depending on the method |
| Vranješ et al. 2026 [6] | Uses text on a lecture screen as labels | About 85% with 13 samples per key | Learning from on-screen text is the same idea as our E2. Not yet peer reviewed |

We did not find a study that measured how accurately keys can be guessed from stream audio that has passed through OBS filters. We do not claim that none exists. That is the part this report measures.

## 3. Recordings

The experiment had five stages. The letters below also appear in the figures. Stage D was done last.

| Stage | What we did |
|---|---|
| A | Typed keys one at a time in a quiet room. The most favorable condition for the attacker |
| B | Applied stream filters and compression to the stage A recordings |
| C | Typed while talking as if streaming |
| E | Trained on continuous chat-style typing, then guessed passwords that were really typed |
| D | Imitated an attacker who has barely heard the stream |

- Keyboard: ABKO CK01TKL. In stage D only, we also used a low-noise keyboard, the ABKO KM400K.
- Microphone: JTCM-300 condenser mic, 12 cm to the right of the keyboard. This imitates a common setup with a mic arm. It is not based on a survey of where streamers actually place their mics.
- One typist, one room. The typist is not a streamer.
- Target keys: 26 lowercase letters and 10 digits, 36 keys in all. Random guessing gives 2.8%.

| Recording | Content | Length | Key sounds | Start (KST) |
|---|---|---|---|---|
| A1 | Each key 25 times in a row | 23.2 min | 900 | Dec 20, 01:23 |
| A2 | One at a time in random order | 30.4 min | 900 | Dec 20, 02:20 |
| C1 | No talking, for reference | 6.0 min | 180 | Dec 20, 16:34 |
| C2 | Talking as if streaming | 29.7 min | 900 | Dec 20, 16:44 |
| E_chat1 | 60 sentences typed like chat | 7.3 min | 1,979 | Dec 21, 00:20 |
| E_chat2 | Same, 60 other sentences | 6.7 min | 1,986 | Dec 21, 21:32 |
| E_chat3 | Same, 60 other sentences | 6.6 min | 2,043 | Dec 21, 21:46 |
| E_pw | 40 dummy 8-character passwords, 3 times each | 9.5 min | 1,017 | Dec 21, 21:57 |
| D_kb | 108 dummy passwords on another keyboard | 9.3 min | 892 | Dec 22, 16:01 |
| Total | | about 129 min | 10,797 | |

The 1,017 presses in E_pw include keys used to fix typos. The test used only the 8 characters left after corrections, 120 times (960 keys).

## 4. Methods

### Guessing a single key

We cut about 0.33 seconds of each key sound, turned it into a mel spectrogram (64×64), and had a small convolutional neural network (CNN) choose one of 36 keys. Loudness was normalized per clip. We used the final model and did not pick the checkpoint with the best test score. When trained on shuffled labels, the model scored 2.6%, the level of random guessing, as it should.

### Password probability

For each key sound, the model outputs a probability for each of the 36 keys. We multiplied the probabilities of the eight keys to rank 8-character candidates, and counted where the correct one landed. Within the 10th place counts as a hit. For stages A–C we combined clips of single key presses and estimated over 3,000 combinations. For stages D–E we used 120 attempts of passwords that were really typed in sequence. Each password was typed 3 times, so the 120 attempts are not independent of each other.

### Three attackers

| Name | What it knows while learning | Meaning |
|---|---|---|
| E1 | Sound, keys typed, exact press times | A best case that is impossible in practice |
| **E2** | Sound, chat text shown on screen | A viewer of a stream that shows the chat. **The core of this study** |
| E3a | Sound and key positions, but not which key | A viewer of a stream that hides the text, simplified in the attacker's favor |

E2 works out by itself which sound is which letter. It takes every sudden rise in loudness as a key candidate, converts the on-screen text into key order on the standard Korean keyboard layout, where each Korean letter is one key, and uses that as the label. It then aligns the two with CTC, a method used in speech recognition. The clips found this way train the same CNN as E1. Keys that were deleted and retyped, and the Enter key, exist in the sound but not in the text. We left that mismatch in.

### Training settings

There are two models. Neither starts from a model pretrained on other data. Both were trained from scratch on the sounds of this experiment.

| | Key classifier (all stages) | Text aligner (first step of E2) |
|---|---|---|
| Task | Decide which key a sound clip is | Find the key sounds in the chat audio that match the on-screen text |
| Input | 0.33 s starting 20 ms before the press, 64×64 log-mel (FFT 1,024, hop 225 samples) | From 20 ms before to 30 ms after a candidate point, 48 log-mel bands (FFT 256, hop 32 samples) |
| Structure | 4 blocks of two 3×3 convolutions and max pooling (24, 48, 96, 192 channels), 1 linear layer | 3 blocks of the same kind (32, 64, 128 channels), average pooling, 1 linear layer |
| Parameters | About 770,000 | About 350,000 |
| Output classes | 36 keys | 36 keys, space, and "not a key" |
| Loss | Cross-entropy (label smoothing 0.1) | CTC |
| Training length | 100 epochs | 80 epochs |
| Batch | 64 clips | 4 sentences |
| Dropout | 0.4 | 0.3 |
| Augmentation | Shift by up to 10% either way, mask up to 10% of time and frequency in two places each | Masking only |

- Both used AdamW (weight decay 0.02) and a OneCycle learning rate (maximum 0.002). Each block has batch normalization and SiLU. Repeated runs of the same condition use random seeds 0, 1 and 2.
- **Steps of E2:** find a generous set of candidate points where the sound rises, about 4 times the number of letters → learn only the order of letters with CTC → use the trained model to pick one candidate per letter (forced alignment) → train the key classifier on the chosen clips (5,667 from 20 minutes).
- **Steps of E3a:** reduce the 23 ms of sound at the moment of the press to 40 dimensions (PCA) and split it into 80 clusters (k-means) → name the clusters using key-neighbor probabilities built from Korean documents and a hidden Markov model → train the key classifier on those names and correct them, repeated 3 times.
- **"Practice" in stage D:** the text aligner was first trained for 80 epochs on the other keyboard's sounds and then for 80 more epochs on the chat. For the second part, the maximum learning rate was lowered to 0.0005. The final key classifier learned from clips of both keyboards together.
- We ran everything with PyTorch 2.11 and librosa 1.1 on one RTX 3060.

### Stream processing

We did not imitate the filters. We loaded the filter files of an installed copy of OBS 32.1.2 and ran the sound through them at default settings. In this report and its figures, "noise suppression" and "RNNoise" mean the same thing (OBS noise suppression with the RNNoise method). Speex is named separately where it was used. The noise gate's open threshold is the default, -26 dB. Compression was imitated as an AAC 160k stream → AAC 128k VOD.

Training and testing used sound that had gone through the same processing. A model trained on the original sound is bound to be weak on processed sound, but a real attacker can learn from the VOD.

### Repeats and verdicts

Values tested on separate recordings, and values from stages C, D and E, are averages of 3 training runs per condition. The same-recording values in stages A and B, and "RNNoise then gate" in stage C, come from one round of 5-fold testing. The criteria (10%, 1%) are not an established standard. We chose them, at a point when we had not seen a single password result. Even with the same settings, a rerun can move the password rate by about 10 percentage points. For the main numbers we also give a 95% interval obtained by resampling the 40 passwords at random. That interval captures only the variation in which passwords happened to be drawn, not differences between people or keyboards.

## 5. Results

### A. Typing one key at a time in a quiet room

![Stage A summary: about 99% within one recording, 76–82% on a separate recording](images/en/a_summary.png)

| Trained on → tested on | Single key | Password within 10 tries (estimated by combining) |
|---|---|---|
| One recording, split (A1) | 98.9% | |
| One recording, split (A2) | 98.8% | 97.5% |
| Separate recordings (A1 → A2) | 75.7% | 31.1% |
| Separate recordings (A2 → A1) | 81.8% | 48.7% |

When we split one recording for testing, as the paper did, we got numbers as high as the paper's (95%). But when the same person simply types on the same keyboard an hour later, accuracy falls to 76–82%. Numbers from splitting one recording cannot be applied directly to a stream on another day.

In A1, the background sound just before each press was enough to guess 24.3%. When one key is recorded many times in a row, the time of recording becomes a hint. So from A2 on we shuffled the order, and the same check on A2 gave 8.7% (random guessing gives 2.8%). A2 still reaches 98.8% within one recording, so the high score is not only due to the timing hint.

### B. After stream processing (no talking)

![How the same F key sound changes through processing. It almost disappears after noise suppression and is silent once a gate is added](images/en/b_sound.png)

Share of single keys guessed:

| Processing | Same recording (A2) | Separate (A1 → A2) | Separate (A2 → A1) |
|---|---|---|---|
| None | 98.8% | 75.7% | 81.8% |
| Compression only | 98.6% | 72.1% | 80.5% |
| Speex | 98.8% | 69.8% | 73.4% |
| Gate only | 94.4% | 59.2% | 48.4% |
| RNNoise | 95.2% | 57.4% | 67.1% |
| RNNoise + compression | 95.4% | 52.9% | 66.4% |
| RNNoise, then gate + compression | Silent | Silent | Silent |

Share of passwords guessed within 10 tries (estimated by combining):

| Processing | Same recording (A2) | Separate (A1 → A2) | Separate (A2 → A1) |
|---|---|---|---|
| None | 97.5% | 31.1% | 48.7% |
| Compression only | 97.1% | 24.1% | 45.2% |
| Speex | 95.9% | 18.8% | 26.0% |
| Gate only | 81.0% | 5.2% | 1.1% |
| RNNoise | 91.7% | 5.2% | 14.1% |
| RNNoise + compression | 90.2% | 3.1% | 13.0% |
| RNNoise, then gate + compression | Silent | Silent | Silent |

The same numbers are also available as a [bar chart](images/en/b_summary.png).

- Compression does almost nothing to stop the attack.
- RNNoise reduces key sounds by 50–55 dB (based on the loudest 10 ms of each clip), but the faint remainder is still enough to guess from. A model trained only on the original sound falls to 18.0% and 20.5%, while one trained on sound that went through RNNoise gets 57–67%.
- With a gate after RNNoise, all 1,800 clips become completely silent.

We also ran simulations that mixed speech and music in by computer.

- **Gate threshold.** With a gate after RNNoise at the default (-26 dB), almost nothing leaks. Lowered to -56 dB, sound remained in up to 9% of clips, and at -66 dB in up to 49% (with mic volume unchanged).
- **Background music.** Without a filter, music has to be as loud as about -20 dB to block the attack. With RNNoise on, even barely audible music at -60 dB buried the remaining key sounds, and the password rate was 0%.
- **Number of samples.** Just 5 samples per key gave 91.9% within the same recording. You cannot count on data being hard to collect.

### C. Typing while actually talking

![Results for typing while actually talking. Pausing speech and noise suppression decide the result](images/en/c_voice.png)

We typed 900 keys while talking as if streaming. If there was speech just before a press, it counted as "talking" (493 presses), otherwise as "paused" (407 presses). The values below come from splitting one recording for testing (very favorable to the attacker), all after compression.

| Filter | Talking (key / password) | Paused (key / password) |
|---|---|---|
| None | 63.1% / **8.5%** | 81.0% / **46.6%** |
| RNNoise | 38.5% / **0.2%** | 57.2% / **4.4%** |
| Gate, then RNNoise | 35.8% / **0.2%** | 53.6% / **2.6%** |
| RNNoise, then gate | 9.1% / **0%** | 3.7% / **0%** |

- Training on sound typed without talking 14–15 hours earlier gives much lower values. With no filter it is 0.1–13.3% when paused, and under 0.1% while talking.
- While you talk, the gate is open, so key sounds go out with your voice. Even with RNNoise then gate, 90% of the keys typed while talking were not silent. But they were buried in speech, and the password rate was 0%. Raising the mic input by 6 dB still gave 0%.
- The real recording was harder for the attacker than our simulation with synthetic speech ([comparison chart](images/en/c_compare.png)).

### E. Learning from chat, then guessing passwords that were really typed

![Accuracy by amount of chat heard. It rises with longer listening](images/en/e_amount.png)

Trained on 180 chat sentences (6,008 keys, 19.6 minutes of typing) and tested on 120 attempts of really typed 8-character dummy passwords. The sound has no compression and no filter.

| Chat heard | E1 key / password | E2 key / password |
|---|---|---|
| About 5 min | 53.9% / 5.0% | 30.3% / 0.8% |
| About 10 min | 65.8% / 10.6% | 54.0% / 5.6% |
| About 15 min | 79.0% / 38.6% | 74.1% / 25.6% |
| About 20 min | 81.5% / **49.2%** | 76.4% / **34.7%** |

- **On-screen text alone was enough for the model to find and learn the key sounds by itself.** Of the clips found by E2 after 20 minutes, 82.0% had both the right position and the right key. Its key accuracy is 5 percentage points below E1, which knows every press time.
- By the rule we set in advance, both are "still rising". An attacker who listens longer could do better.
- **It is weak on digits.** Digits are rare in chat (50 of 6,008 keys), so E2 got 91.6% on letter keys and 38.5% on digit keys ([times heard and accuracy per key](images/en/e_rare.png)).
- As the amount of chat grew, so did the share recorded on the same evening as the passwords. The gain mixes "heard more" with "recorded closer in time".
- E2's alignment sometimes fails. At 10 minutes, in 1 of 3 runs only 25% of the clips it found were correct.
- **E3a, which knows only sound, got 10.3% on keys and 0% on passwords.** Its method was simple and its language data small. A study using the same approach recovered more than 90% of English characters and 77% of random 8-character passwords within 20 tries [4], so we do not say that hiding the chat makes you safe.

### Stage E with stream processing (typed without talking, 20 min)

![Results with stream filters on](images/en/e_filter.png)

| Processing | E1 key / password | E2 key / password (each of 3 runs) | Verdict for E2 |
|---|---|---|---|
| Compression only | 76.2% / 31.9% | 71.7% / **21.9%** (26.7, 20.8, 18.3) | Worth worrying |
| RNNoise | 62.9% / 9.7% | 36.4% / **2.8%** (0, 4.2, 4.2) | Depends |
| Gate, then RNNoise | 57.4% / 6.1% | 32.6% / **1.9%** (0, 3.3, 2.5) | Depends |
| RNNoise, then gate | 1.9% / 0% | No sound, so nothing to learn | Overblown |

- The 95% intervals for E2 are 13.9–30.8% for compression only, 0.3–6.7% for RNNoise, and 0–5.6% for gate then RNNoise. For compression only, the whole interval is above 10%, which supports "worth worrying". The two setups with RNNoise cannot be told apart. For E1 with RNNoise the interval is 3.3–17.5%, so it could exceed 10%.
- In the two setups with RNNoise, E2's training failed in 1 of 3 runs. An attacker can see this from the training loss and simply run it again, so it is safer to think of the real risk as close to 4.2% and 2.9%, the values without the failed runs. The verdict is the same.
- E1, which even knows the press times, still gets 9.7% with RNNoise on, right at the 10% line. RNNoise alone is not enough to feel safe.
- Sound that has passed through RNNoise is very quiet, so we amplified it by a fixed amount per setup to keep the calculations from breaking down. E1 without amplification gave nearly the same results.

### Learning from a stream that shows chat to read another stream

![A model trained on recordings with visible chat can read much of the chat in another recording](images/en/e_transfer.png)

We trained on two of the three chat recordings and gave only the sound of the remaining one. This is the original sound with no filter.

| Trained with | Single chat key, when key positions are known |
|---|---|
| True keys (E1) | 93.8% |
| On-screen text (E2) | **91.7%** |
| Sound only (E3a) | 36.1% |

When transcribing everything without knowing the positions, the error rate was 24.1%. Looking only at the recording made about a day apart, key accuracy was 90.9% and the error rate 26.0%. Even if you hide the chat window, a viewer can learn from any remaining stream that showed chat typed on the same keyboard. Chat keys are easier than password keys because common letters come up often, so do not apply these numbers to passwords.

### D. An attacker who has barely heard the stream

![Results for an attacker trained only on another keyboard and one who heard only 5 minutes of chat](images/en/d_summary.png)

| Attacker | Single key | Password within 10 tries |
|---|---|---|
| Trained only on another keyboard | 3.6% | 0% |
| Only about 5 min of this stream's chat | 30.3% | 0.8% |
| Practice on another keyboard, then about 5 min of chat | 45.3% | 0.8% (2.2% without keys that overlap construction noise) |
| Same, with streaming compression (overlapping keys removed) | 44.2% | **0.6%** |
| Same, with RNNoise + compression (overlapping keys removed) | 7.3% | **0%** |

- **What was learned on another keyboard barely carried over.** Comparing only 24 common letters, training on the original keyboard recorded about a day apart gave 79.8%, while training on the other keyboard recorded about a day apart gave 4.2%. The two recordings differ in amount and content, so we do not claim the whole gap comes from the keyboard.
- **Practice makes the aligner better.** The share of correct clips it found in the chat rose from 49% to 75%, and key accuracy rose by 15.0 percentage points. But it got almost no digits right (6.2%), so the password rate did not change.
- Before compression the values split into 0.8% and 2.2%, so following our rule set in advance we took the higher one: "depends". After stream processing it is "overblown". These values come from 2–8 hits out of 360, so differences around 1% cannot be told apart from chance. The 95% interval for the 0.6% with streaming compression is also 0–1.7%.
- For 1 min 46 s of the recording, hammering from next door overlapped 78 of the 892 presses. That is why we list values both with and without those keys.

### For reference: typing live

In this test we typed in front of the mic and read the answer on screen, without a recording file. The model was trained on stage A sound, was told the press times, and used no filter. The first two rows were written down from the score shown on screen, so there is no raw record and they cannot be recomputed. Use them only as a rough aid.

| How it was typed | Presses | First guess correct | Within top 3 |
|---|---|---|---|
| One at a time, quiet room | 31 | 87% | 100% |
| One at a time, with a stream with music playing on speakers | 57 | 67% | 74% |
| Fast and continuous, quiet room | 528 | 50% | 75% |

Fast typing makes sounds overlap, which makes them harder to guess. When the next key came within 0.1 s, accuracy was 25% (85 presses). With a gap of more than 0.45 s it was 77% (22 presses).

## 6. Overall verdict

Share of 8-character dummy passwords guessed within 10 tries. All values are after streaming compression.

| Filter | Typed while talking (C) | Typed in a pause (C) | Typed continuously without talking, learned from on-screen text (E2) |
|---|---|---|---|
| None | 8.5% Depends | 46.6% **Worth worrying** | 21.9% **Worth worrying** |
| RNNoise only | 0.2% Overblown | 4.4% Depends | 2.8% Depends |
| Gate, then RNNoise | 0.2% Overblown | 2.6% Depends | 1.9% Depends |
| RNNoise, then gate | 0% Overblown | 0% Overblown | Silent, overblown |

The first two columns and the last one come from different experimental conditions, so do not compare them across. In C, the attacker knows the true keys and press times from the same stream, which is a very favorable condition, and the keys were typed slowly one at a time.

**By these results, "if keyboard sounds are in your stream, your password is as good as cracked" is an exaggeration.** It becomes worth worrying about when you type the password by hand, with no filter, without talking, with the mic on, and a viewer has collected enough of your chat. **"There is no problem at all" is also wrong.** When all those conditions held, a model that learned only from on-screen chat guessed the password about one time in five, and more listening could push that higher.

Saying the worry is overblown is not the same as saying there is no need to be careful. Muting your mic while you type a password costs almost nothing.

Everything on one page: [images/en/summary.png](images/en/summary.png)

## 7. Limitations

**What cannot be generalized**

- One typist, one main keyboard, one room, one microphone in one position. We did not test headset mics.
- We tested only one other keyboard, a low-noise one, typed on by the same person. We did not test attackers who pick a similar keyboard or train on several. One study reached 81.3% on keyboards it had never seen [5], so do not read this as "training on another keyboard is harmless".
- All dummy passwords are random. Passwords with words or dates in them may be easier.

**What we did not measure**

- VODs uploaded to a real platform. Compression was imitated with ffmpeg.
- An attacker who collected several hours. The rate was still rising at 20 minutes.
- Learning from on-screen text alone when the chat was typed while talking.
- Game audio, NVIDIA noise removal, noise removal built into mic software, and non-default filter settings (we checked some gate thresholds).

**Which way the numbers lean**

- In the attacker's favor: a quiet room, chat recorded on the same evening, cutting sentence starts and ends using the key logs, and checking against press-time records when choosing methods.
- Against the attacker: we tried only one or two attack methods. Better models, repeated training, or a language model could raise the numbers. Our model failing does not make the attack impossible.

### Two attacks we did not measure but should consider

We measured neither of these. The numbers below come from other studies under different conditions, so they cannot be compared directly with ours.

**Correcting mistakes with an LLM.** Text transcribed from sound has errors here and there, but if it is a sentence, an LLM can fix them from context. In a test that mixed moderate noise into English sentences, overlap with the original text (BLEU, where 1 is a perfect score) rose from about 0.07 to 0.90 [10]. This means that text made of sentences, such as chat, could be read more fully than the numbers in this report suggest. For passwords it depends on the type. In one master's thesis, the share of passwords guessed in full rose by 8–12 percentage points for passwords a person might make up, but by only 2–3 points or less for random ones [11]. Random characters have no context to guess from. We also tried a language model running on our own PC, but it failed ([8. What we fixed and what we did not do](#8-what-we-fixed-and-what-we-did-not-do)), so we could not measure the effect. We did not find a study that corrected Korean chat this way.

**Buying the same keyboard to learn from.** If a streamer has published their gear or the keyboard is visible on screen, an attacker can buy the same model and collect as much labeled sound as they like. But even units of the same model sound different. Training on another unit of the same model is reported to drop first-guess accuracy to around 25% [4], and in an experiment where the same people typed on two laptops of the same model, it was 14–19% (60–83% on the laptop used for training, about 4% by random guessing) [12]. Guessing all eight characters of a password from a purchased keyboard alone looks difficult. The case to watch is an attacker who practices on the purchased keyboard and then finishes training on the stream. In our own experiment, practice on a completely different low-noise keyboard was enough to raise key accuracy from 30.3% to 45.3% for an attacker who heard 5 minutes of chat. The same model could raise it further, but we did not measure that.

The defense is the same. Both attacks need the sound of the password being typed to go out on the stream. Muting the mic or using autofill blocks both, and a random password also reduces how much an LLM can help.

## 8. What we fixed and what we did not do

**Fixed**

- We found and fixed an error that could mismeasure the clock difference between the recording and the PC. A2, which had been cut earlier, has slightly shifted positions in 12 of its 900 clips (1.3%). That is too small to change the conclusions, so we did not recompute it.
- We found a probability calculation bug in E3a, fixed it, and ran it again. The run with the bug is not used as a result.
- We first wrote that RNNoise cut the rate to "about 1/10", comparing it with the original sound without compression. We corrected this to "about 1/8" (21.9% → 2.8%), comparing it with a value that went through the same compression.

**Changed from the plan**

- We planned to extend the chat to 30 minutes, but it ended up at about 20 minutes.
- Stage D was meant to use another person's recording, but we replaced it with the same person typing on another keyboard. The new rules were written down before we saw the password results.
- We did not do the stage of running a private stream and checking its VOD.

**Not used as results**

- We tried to correct sentences transcribed from sound with a language model running on a PC, but the model ignored the candidates and made sentences up. We see this as a limit of that model and input format, and do not use it as evidence that recovery from context is impossible.

## 9. Ethics and what is published

- The typist is the researcher, and all passwords are fakes generated by a program for this experiment. We did not use anyone else's stream or sound.
- Published: this report, the key press logs, the model outputs (36 probabilities per key), and a program that recomputes the numbers in the tables. All of it is in the [data](data/README.en.md) folder.
- Not published: the original recordings, sound clips cut from them, the trained models, and the programs that train them. The key sounds could be used directly as training data for this attack, and the models and programs could serve as attack tools. How we trained the models is described in [Training settings](#training-settings).
- We do not single out any streamer.
- A person made the recordings. Claude Code helped with experiment design, code, analysis, and writing.

## 10. References

1. Harrison et al., 2023. [arXiv 2308.01074](https://arxiv.org/abs/2308.01074)
2. Przybytniowska et al., IJCNN 2026. [PDF](https://pages.mini.pw.edu.pl/~zychowskia/Publications/ASCA_IJCNN2026.pdf)
3. Transforming Keystroke Noise to Text, 2026 (v3). [arXiv 2607.22094](https://arxiv.org/abs/2607.22094)
4. Zhuang et al., Keyboard Acoustic Emanations Revisited, ACM TISSEC 13(1), 2009. [PDF](https://people.eecs.berkeley.edu/~tygar/papers/Keyboard_Acoustic_Emanations_Revisited/TISSEC.pdf)
5. DECKER, 2026. [arXiv 2605.03384](https://arxiv.org/abs/2605.03384)
6. Vranješ et al., 2026, not yet peer reviewed. [preprints 202606.1478](https://www.preprints.org/manuscript/202606.1478)
7. Official OBS documentation for the noise suppression filter. [obsproject.com](https://obsproject.com/kb/noise-suppression-filter)
8. Guides saying that OBS applies filters in order from the top of the list. [OBS audio filter guide](https://dinir.github.io/obs-audio-filter-guide/guide-en.html), [OBS forum](https://obsproject.com/forum/threads/obs-correct-order.182424/). Both were written by users. We did not find this statement in the official OBS documentation.
9. Background on how the worry about keyboard sounds spread. [Gameple article](https://www.gameple.co.kr/news/articleView.html?idxno=217295), [Gigglehd post](https://gigglehd.com/gg/soft/19481884) (December 18, 2026, in Korean)
10. Ayati et al., Making Acoustic Side-Channel Attacks on Noisy Keyboards Viable with LLM-Assisted Spectrograms' "Typo" Correction, USENIX WOOT 2025. [arXiv 2504.11622](https://arxiv.org/abs/2504.11622)
11. Maurya, Domain-Invariant and Language-Model-Assisted Acoustic Side-Channel Attacks on Keyboards, master's thesis, IIIT-Delhi, 2026. [arXiv 2611.13922](https://arxiv.org/abs/2611.13922)
12. Compagno et al., Don't Skype & Type!, ASIACCS 2017. [arXiv 1609.09359](https://arxiv.org/abs/1609.09359)
