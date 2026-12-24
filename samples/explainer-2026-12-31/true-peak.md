# Lesson 2026-12-31: The filter said -2.0, the file said +0.9: true peak after an AAC encode

The merged work behind this lesson: `nms-aac-pns-true-peak` in the lab-to-prod work ledger, pull request 107 of
nghiep-motion-studio, merged 2026-12-15. https://github.com/nghiep-pham-ecosys/nghiep-motion-studio/pull/107

The lab-to-prod post of 2026-12-25 ("Measure the file you ship", AI Engineering part 12) used the same work. This lesson
adds a second toy, `peak_steps.py`, written for this video on 2026-12-24. The toy of the post shows the noise between the
channels, but not the jump of the peak. The new one shows a jump, step by step.

The links were opened on 2026-12-24.

## Concept

- **True peak:** the highest point of the wave itself, which can lie between two samples. ITU-R BS.1770-5 (2023) says that
  it "may be higher than the largest sample value in the 48 kHz time-sampled domain", and estimates it by raising the
  sample rate 4 times, to 192 kHz. The unit is dBTP; 0 dBTP is full scale. https://www.itu.int/rec/R-REC-BS.1770
- The same document warns "that peak signal levels may increase due to commonly applied processes such as filtering or
  bit-rate reduction". An AAC encode is a bit-rate reduction.
- **loudnorm** is the loudness filter of ffmpeg. It takes a loudness target and a true peak target. It scales the sound by
  one gain when that is possible, and otherwise uses its dynamic mode. https://ffmpeg.org/ffmpeg-filters.html#loudnorm
- **Perceptual noise substitution (PNS)** is an option of the AAC encoder of ffmpeg. The manual: it is used "to replace low
  entropy high frequency bands with imperceptible white noise during the decoding process", and "By default, it's enabled".
  https://ffmpeg.org/ffmpeg-codecs.html

## Worked example

1. The symptom (issue 103, 15 December). A quiet narration, -26.4 LUFS, went through loudnorm with a target of -14 LUFS and -2
   dBTP. The filter reported a true peak of -2.0 dBTP. The finished mp4 measured +0.9 dBTP. The limit of the quality
   gate is -1 dBTP, so the gate refused the file. The difference is 2.9 dB.
2. The first fix went to the wrong stage. It cost one full render, and that file came out too quiet, at -16.5 LUFS (lesson
   log of the public ecosys repository, S34: https://github.com/nghiep-pham-ecosys/ecosys/blob/main/skills/lessons/lessons.md). Then the sound was compared at three stages: the source mix, the normalised mix and the decoded AAC.
   The source mix was mono and clean. The encoded file had a burst of 0.5 ms at 12 kHz, in one channel only.
3. Suspect one, noise substitution. In a mono narration, left and right are the same, so left minus right should be silent.
   In the lesson its peak was -18.7 dB, and -38.8 dB with `-aac_pns 0`. `pns_side.py`, the toy of the post, encodes a steady
   made-up tone at 192 kb/s: -91.0 dB in the source, -31.4 dB with PNS, -66.2 dB without. But the true peak of that toy hardly
   moves: -16.1 in the source, -15.7 with PNS, -16.2 without. So the toy shows the noise, not the jump.
4. Suspect two, sharp clicks. `peak_steps.py` uses the same kind of tone, with a burst of 4 ms every 2 seconds, for 16
   seconds. It measures after every step:

   | Step | True peak | Left minus right |
   |---|---|---|
   | loudnorm reports | -2.00 | |
   | the WAV, measured | -1.57 | -91.0 dB |
   | AAC, noise substitution off | -0.43 | -40.4 dB |
   | AAC, noise substitution on | +1.54 | -4.6 dB |

5. So in this toy there are three rises: 0.43 dB between the report and the real WAV, 1.14 dB from the encode, and 1.97 dB more
   from noise substitution. Together 3.54 dB. With PNS off the file is still above the limit of -1.
6. The report of the filter is a suspect too. The lesson log of the same day has a real case: loudnorm reported -2.0 dBTP for a mix that measured
   -0.98 dBTP as a WAV.
7. Pull request 107 changed three things. Every AAC encode has `-aac_pns 0`. Isolated clicks are limited before loudnorm:
   a click is a 50 ms window more than 3 dB above the ordinary loud ones. And the encoded file is measured the way the gate
   does it. Above -1.2 dBTP, loudnorm runs again with a lower target, at most 2 times.
8. The result: the lesson, rendered again, measured -14.3 LUFS and -1.5 dBTP, and passed 8 of 8 gate checks. It did not need the
   loop: the first two changes were enough.
9. The loop was needed for the test of the pull request, a made-up burst. loudnorm reported -2.0, the encoded file measured
   +0.14, and one pass with the target -3.64 brought it to -1.49 dBTP.
10. The same loop in `peak_steps.py`: pass 0 with the target -2.00 gives -0.43 dBTP. That is 1.07 dB above the aim of -1.5, so
    the next target is -3.07. Pass 1 gives -1.85 dBTP, and the loudness stays at -14.1 LUFS.

## Edge cases

- Whether the noise can be heard was not checked. The manual of ffmpeg calls it imperceptible. The gate measures peaks, not
  how a voice sounds.
- There is no record of how much each step added in the real lesson. Issue 103 gives a first estimate, about 2.5 dB for the encode,
  written before the fix. The split into three rises is from the toy.
- The encoder used is the one inside ffmpeg, version 6.1.1. Other AAC encoders and other versions can behave differently.
- The limits (-14 LUFS, -1 dBTP) are the rules of this project's gate, not a law. Check the rules of your platform.
- A lower target costs something: the loudest moments are pressed down more.
- After 2 passes the render stops. If the file is still over the limit, it prints a warning, and the gate refuses the file. A loop without an end could hide a real problem.

## Quiz

1. loudnorm reports -2.0 dBTP. Which file do you still have to measure?
   Answer: the encoded one, the file that you ship.
2. Left and right are the same before the encode. After it, left minus right is not silent. What do you suspect?
   Answer: noise substitution, which fills high bands with noise that is not the same in both channels.
3. The encoded file is at -0.5 dBTP and the aim is -1.5. The last target was -2. What is the next target?
   Answer: -3. The file is 1 dB too high, so the target goes down by 1 dB.
