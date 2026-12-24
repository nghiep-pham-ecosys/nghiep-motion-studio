<!-- Talk file of the narrated explainer for true-peak.md (next to this file): ledger entry nms-aac-pns-true-peak. -->
<!-- Build: MOTION_STUDIO_REF_WAV_EN=/path/to/own-voice.wav just explainer samples/explainer-2026-12-31/true-peak.md --talk samples/explainer-2026-12-31/true-peak.talk.md -->
<!-- Thumbnail: "Filter says -2.0" / "File says +0.9" -->
Title: FFmpeg Loudnorm True Peak: Why AAC Goes Over the Limit
Job: en-2026-12-31-true-peak-explainer
Lang: en
Narrator: Nghiep | @host
Hook: loudnorm reported a true peak of -2.0 dBTP for my narration. The finished AAC file measured +0.9, over my limit of -1.
  The report can hide a rise, and the encoder and one default option can each add to it. So measure the file you ship.
Bullets:
- What a true peak is, and why it can hide between two samples
- Noise substitution in ffmpeg's AAC encoder, and the option that turns it off
- A Python toy that measures the peak after every step
- What pull request 107 changed, and the fix that went to the wrong stage
- A short loop that measures the encoded file and corrects it
SummaryVI: Bộ lọc loudnorm báo đỉnh thật -2,0 dBTP, nhưng file AAC hoàn chỉnh đo được +0,9, vượt giới hạn -1. Video lần theo
  từng bước để xem đỉnh tăng ở đâu, từ báo cáo của bộ lọc, tuỳ chọn noise substitution bật sẵn, cho tới chính bước mã hoá.
  Cuối video có vòng lặp Python ngắn, đo file đã mã hoá rồi hạ mục tiêu khi cần. Tôi chưa kiểm tra tai có nghe ra nhiễu không.
Links:
- The merged work: https://github.com/nghiep-pham-ecosys/nghiep-motion-studio/pull/107
- The issue: https://github.com/nghiep-pham-ecosys/nghiep-motion-studio/issues/103
Sources:
- ffmpeg manual, AAC encoder options: https://ffmpeg.org/ffmpeg-codecs.html
- ffmpeg manual, loudnorm: https://ffmpeg.org/ffmpeg-filters.html#loudnorm
- ITU-R BS.1770, loudness and true peak: https://www.itu.int/rec/R-REC-BS.1770

## Two readings of one sound
Short: The filter said -2.0, the file said +0.9 | One narration, measured before and after the AAC encode, and only one number counts. | Cùng một giọng đọc, đo trước và sau khi mã hoá AAC, và chỉ một con số có giá trị.
[points One narration, two readings | loudnorm reports: -2.0 dBTP | The finished file: +0.9 dBTP | The limit of my gate: -1 dBTP | source issue 103 and pull request 107]
Host: The loudness filter said minus 2.0. The finished file said plus 0.9.
Host: Same narration, and my limit is minus 1.
Host: So where did almost 3 decibels come from?
Host: The short answer: not from one place.
Host: The report can hide a rise. The encoder and one default option can add to it.
Host: So measure the file that you ship. Not the sound before it.
[flow The way of the sound | narration -> loudnorm -> AAC encode -> the finished file -> the gate]
Host: The file is one of my lesson videos.
Host: A quality gate checks each video before it goes out. This one was refused.
Host: Let's walk along this line, and question every box.

## A peak between two samples
[points True peak | The highest point of the wave itself | It can lie between two samples | Estimated at 4 times the sample rate | The unit: dBTP, and 0 is full scale | source ITU-R BS.1770-5]
Host: First, what is a true peak?
Host: Digital sound is a row of samples. The real wave runs through them.
Host: And the highest point of the wave can lie between two samples.
Host: So a meter that only reads samples can miss it.
Host: The standard is called BS.1770. It raises the sample rate 4 times.
Host: Then it looks for the highest value. The result is in dBTP.
Host: That's still an estimate. But it's much closer to the real wave.
Host: Zero is full scale. Above that, the wave can clip when it's played.
[points The standard warns about this | "peak signal levels may increase" | "filtering or bit-rate reduction" | An AAC encode is a bit-rate reduction | source ITU-R BS.1770-5, page 1]
Host: And look what the same document says. Peak levels may increase.
Host: From filtering, or from bit-rate reduction.
Host: An AAC encode is exactly that. It throws away detail to save space.
Host: So a small rise is normal. That's why I aimed at minus 2, not at minus 1.
Host: One decibel of room. It was not enough.
Host: So who used up that room? I have three suspects.

## Suspect one: made-up noise
Short: ffmpeg adds noise to your AAC by default | One option replaces high bands with noise, and left and right no longer match. | Một tuỳ chọn bật sẵn thay dải cao bằng nhiễu, nên hai kênh trái và phải không còn giống nhau.
[points Perceptual noise substitution (PNS) | Some high bands are not stored | The decoder fills them with noise | In ffmpeg's AAC encoder: on by default | Turn it off: -aac_pns 0 | source ffmpeg manual, AAC encoder]
Host: The first suspect has a long name. Perceptual noise substitution.
Host: Some high bands sound like noise anyway. So the encoder doesn't store them.
Host: It leaves a note, and the decoder fills in fresh noise.
Host: In ffmpeg's own AAC encoder, this is on by default.
Host: How do you see it? My narration is mono. Left and right are the same.
Host: So left minus right should be silence.
[output pns_side.expected 1-3 | pns_side.py: a steady made-up tone]
Host: Here is a toy, a steady tone that moves a bit like speech.
Host: In the source, left minus right is at minus 91. That is silence.
Host: After the encode, it's at minus 31.4. There is something between the channels.
Host: With the option off, it's at minus 66.2. Far quieter.
Host: It's not perfect silence, but an AAC encode is never an exact copy.
Host: In the real lesson, it went from minus 18.7 to minus 38.8.
Host: So, case closed? No. Look at the true peak in the same lines.
Host: Minus 16.1 in the source, and minus 15.7 after the encode.
Host: The noise is there, but the peak hardly moves.
Host: This toy shows the noise. It does not show my jump.
Host: I could stop here, and tell you a nice simple story.
Host: One option, one fix. But the numbers don't support it.

## Suspect two: the sharp clicks
[code peak_steps.py 40-47 | peak_steps.py: encode, then measure the finished file]
Host: So I need a harder sound. The second toy adds a sharp burst.
Host: It's 4 milliseconds long, every 2 seconds. A click, more or less.
Host: The sound is made up, and it's the same in left and right.
Host: One function encodes, with noise substitution on or off.
Host: The other one measures a finished file, with the loudnorm filter as a meter.
[output peak_steps.expected 1-5 hl 5-5 | peak_steps.py: the peak after every step]
Host: And now it happens. Look at the last line first.
Host: The filter reports minus 2. The file is at plus 1.54.
Host: That's the same kind of jump as in my lesson.
Host: And left minus right is at minus 4.6. That's a lot of noise.
Host: On the steady tone, the noise was harmless. On a sharp click, it isn't.
[output peak_steps.expected 1-5 hl 4-4 | The same encode, noise substitution off]
Host: So turn it off, one line higher. Minus 0.43.
Host: Much better. And still over my limit of minus 1.
Host: So the default option was guilty. But it wasn't alone.

## Suspect three: the report
Short: Three small rises make one big one | In this toy, the report hides a little, the encode adds some, and the noise adds the most. | Trong ví dụ này, báo cáo giấu một chút, bước mã hoá cộng thêm, và nhiễu cộng nhiều nhất.
[output peak_steps.expected 1-5 hl 2-3 | The report, and the WAV]
Host: Now read the first two lines. There is no encoder here yet.
Host: loudnorm says that its output is at minus 2.
Host: But if you measure that WAV, you get minus 1.57.
Host: The filter's own report was a bit too kind.
Host: That is not only a toy problem. My notes from that day have a real case.
Host: The report said minus 2. The WAV measured minus 0.98.
Host: So that report is a number to check, not a number to trust.
[chart What each step added, in dB | max 2 | The report was too low = 0.43 (0.43) | The encode itself = 1.14 (1.14) | Noise substitution = 1.97 (1.97) | source peak_steps.py, a made-up sound]
Host: Put the three together. The report hides 0.43 decibels.
Host: The encode itself adds 1.14. And the noise adds 1.97 more.
Host: That's a rise of 3.54 decibels. And I had left room for one.
Host: Be careful with this chart. It is one made-up sound.
Host: For the real lesson, I don't have this split.

## What pull request 107 changed
[points The first fix was wrong | It tried to push the peak down | One full render | Too quiet: -16.5 LUFS, the target is -14 | source lesson log, 15 December]
Host: I'd like to say that the fix was quick. It wasn't.
Host: The first one just pushed the peak down, at the wrong stage.
Host: It cost a full render, and the video came out too quiet.
Host: What helped was to compare the sound, stage by stage.
Host: The source mix was clean. The encoded file had a burst, in one channel.
Host: It was half a millisecond long. You can't find that by guessing.
[points Three changes | 1. Noise substitution off in every AAC encode | 2. Isolated clicks limited before loudnorm | 3. The encoded file measured, and corrected if needed | source pull request 107]
Host: So the pull request has three layers.
Host: One: noise substitution is off, in every encode.
Host: Two: isolated clicks are limited before the loudness filter.
Host: A click is a short window, more than 3 decibels above the ordinary loud ones.
Host: And three: the render measures the encoded file, the way the gate does.
[points The lesson, rendered again | Loudness: -14.3 LUFS | True peak: -1.5 dBTP | The gate: 8 of 8 checks | source pull request 107]
Host: The lesson was rendered again. Minus 14.3 LUFS, and a true peak of minus 1.5.
Host: The gate passed it, 8 of 8.
Host: To be fair, the first two layers were enough here.
Host: The third one is a safety net. Let's look at it.

## Measure, lower, encode again
Short: Fix the true peak on the finished file | Encode, measure, lower the target by the excess, and stop after two more tries. | Mã hoá, đo, hạ mục tiêu đúng bằng phần vượt, và dừng sau hai lần thử thêm.
[code peak_steps.py 56-67 hl 61-66 | peak_steps.py: the loop]
Host: This is the loop in the toy. It follows the same rule as my renderer.
Host: Normalise once, with a target of minus 2.
Host: Then encode, and measure the encoded file. Not the WAV.
Host: If the peak is low enough, stop.
Host: If not, see how far it is above the aim, and lower the target by that much.
Host: Then normalise again, and encode again.
Host: Notice that it goes back to the loudness filter.
Host: If you only turn the volume down, the peak is fine, but the voice is too quiet.
[output peak_steps.expected 7-8 | The loop on the toy sound]
Host: Here it runs. The first file is at minus 0.43. Too high.
Host: The aim is minus 1.5. So the file is 1.07 decibels above it.
Host: The new target is minus 3.07. And the next file is at minus 1.85.
Host: The loudness didn't move. Minus 14.1, both times.
[points The limits of the loop | It starts above -1.2 dBTP | It aims at -1.5 dBTP | At most 2 more passes | Still over the limit: a warning, and the gate refuses the file | source pull request 107]
Host: And it gives up after 2 more passes. That's on purpose.
Host: If two corrections don't help, something else is wrong.
Host: Then I want a warning, not a loop that hides it.
Host: The test in the pull request needs this net.
Host: A made-up burst went up to plus 0.14, and one pass brought it to minus 1.49.

## My rule, and what I did not check
[points My view | Measure the file you ship | Measure it the way your gate does | Not the mix before the encoder | source my lab-to-prod post of 25 December]
Host: So here is my rule. Measure the file you ship.
Host: And measure it the same way as the check at the end.
Host: The number from an earlier step is a forecast. The file is the result.
Host: That goes for more than sound. An image, a build, a report.
Host: If a step comes after your check, your check is too early.
[points What I did not check | Can anybody hear the noise? | How much did each step add in the real lesson? | Other AAC encoders, other ffmpeg versions]
Host: Now the honest part. I did not check if anybody can hear this noise.
Host: The ffmpeg manual calls it imperceptible. I only measured it.
Host: And this is one encoder, in one version of ffmpeg, 6.1.1.
Host: Minus 14 and minus 1 are the limits of my own gate. Yours may differ.
[code check_file.sh 2 | One line to measure a finished file]
Host: You can try it with one line. Give it a finished file.
Host: At the end, read input_i, the loudness, and input_tp, the true peak.
Host: Then compare them with what your filter told you.
Host: The scripts and the fact check are linked in the description.
Host: Where do you measure: before the encoder, or after it?
