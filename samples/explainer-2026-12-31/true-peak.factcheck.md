# Fact check: FFmpeg Loudnorm True Peak: Why AAC Goes Over the Limit

Reviewed-by: Nghiep Pham (approved 2026-12-24 as one batch of nine, the opinion lines included; a second agent checked each script against its sources the same day, and the errors it found were fixed first)
Date: 2026-12-31
Narration: afd47c670d65
Re-checked: 2026-12-24 a second Claude Code agent, not the writer (every claim and the whole narration, against the sources opened the same day; examples rerun)

Draft of 2026-12-24. A ticked line was compared with its source on 2026-12-24. The opinions, and the
lines without a source that says them as written, were ticked the same day, after the approval of Nghiep.

Source: the study lesson true-peak.md, built from the merged work `nms-aac-pns-true-peak` (nghiep-motion-studio pull
request 107, merged 2026-12-15). The lab-to-prod post of 2026-12-25 ("Measure the file you ship") used the same work.

Read on 2026-12-24: the text and the diff of pull request 107, issue 103, `docs/spec.md` ("Loudness"), the lesson log of
the public ecosys repository, the two ffmpeg manual pages and the PDF of ITU-R BS.1770-5. Runs on the same day with
ffmpeg 6.1.1: `peak_steps.py` twice and `pns_side.py` once; each output equals its .expected file.

Read these first:

- "-2.0" is what loudnorm REPORTED. It is not a measurement of the WAV. The post says "left loudnorm at -2.0 dBTP". The video
  says "reported", because the lesson log has a mix that was reported at -2.0 and measured -0.98 dBTP as a WAV. The log does not
  say whether that mix is the failed lesson, so the video calls it "a real case" from that day and no more.
- `peak_steps.py` is new (2026-12-24). It is in no post and no pull request. It uses the tone of the test in pull request 107 plus a
  burst that was chosen because it shows a jump; other bursts that were tried gave smaller jumps. It shows what can happen,
  not how often.
- The split 0.43 + 1.14 + 1.97 dB belongs to the toy only. The video says so. The order matters: noise substitution was
  measured on top of the encode.
- "For the real lesson, I don't have this split": issue 103 gives a first estimate, about 2.5 dB of overshoot from the encode,
  written before the fix. No measured split into three parts is recorded.
- The loop did not run on the real lesson: after the first two changes it measured -1.47 dBTP, under the trigger of -1.2. The video
  says that the first two layers were enough.
- `pns_side.py` and its output are copied unchanged from the lab-to-prod post folder of 2026-12-25.
- "I" and "my" cover work that was done with a coding agent.
- Not checked, and said in the video: whether anybody can hear the noise.
- The loop in `peak_steps.py` follows the rule of `fit_encoded_peak` in render.py, but it is shorter: it does not limit clicks
  and has no lowest target.

- [x] loudnorm reported -2.0 dBTP; the finished mp4 measured +0.9 dBTP; the limit of the gate is -1 - source: https://github.com/nghiep-pham-ecosys/nghiep-motion-studio/issues/103 ("passed the render's own loudness report (-2.0 dBTP) but the gate measured +0.9 dBTP on the final mp4 (limit -1)")
- [x] By hand, "almost 3 decibels": 0.9 + 2.0 = 2.9 dB - source: the claim above
- [x] The file was a lesson video, and the gate refused it - source: https://github.com/nghiep-pham-ecosys/nghiep-motion-studio/issues/103
- [x] The narration was quiet (-26.4 LUFS); this number is only in true-peak.md, not in the video - source: https://github.com/nghiep-pham-ecosys/nghiep-motion-studio/issues/103 and docs/spec.md, "Loudness", step 5
- [x] A true peak is the highest value of the wave in continuous time and can be higher than the largest sample; it is estimated with 4 times over-sampling, 48 to 192 kHz; the unit is dB TP - source: https://www.itu.int/rec/R-REC-BS.1770 (BS.1770-5, 11/2023, in force; Annex 2: "this value may be higher than the largest sample value in the 48 kHz time-sampled domain")
- [x] By hand, above full scale the wave can clip when it is played - source: https://www.itu.int/rec/R-REC-BS.1770 (BS.1770-5, page 1: "digital media overloads abruptly, and thus even momentary overload should be avoided"; "headroom between the peak level of a digital audio signal and the clipping level")
- [x] The standard warns that peak levels may increase after filtering or bit-rate reduction - source: https://www.itu.int/rec/R-REC-BS.1770 (BS.1770-5, page 1: "that peak signal levels may increase due to commonly applied processes such as filtering or bit-rate reduction")
- [x] The target of -2 leaves 1 dB of room for the encode - source: https://github.com/nghiep-pham-ecosys/nghiep-motion-studio/blob/main/docs/spec.md ("the encode raises peaks, so `loudnorm` aims 1 dB lower")
- [x] PNS: high bands are replaced with noise when the file is decoded; on by default in ffmpeg's AAC encoder - source: https://ffmpeg.org/ffmpeg-codecs.html (aac_pns: "to replace low entropy high frequency bands with imperceptible white noise during the decoding process. By default, it's enabled")
- [x] -aac_pns 0 turns it off - source: https://ffmpeg.org/ffmpeg-codecs.html ("Equivalent to -profile:a aac_low -aac_pns 0"; the option text says "disable") and peak_steps.expected:4-5
- [x] My narration is mono, so left and right are the same - source: https://github.com/nghiep-pham-ecosys/nghiep-motion-studio/pull/107 ("on mono narration it adds random bursts between L and R")
- [x] Output card: pns_side.expected lines 1-3 equal a fresh run: left minus right -91.0, -31.4 and -66.2 dB; true peak -16.1, -15.7 and -16.2 dBTP - source: pns_side.expected:1-3
- [x] In the real lesson the side peak went from -18.7 to -38.8 dB - source: https://github.com/nghiep-pham-ecosys/nghiep-motion-studio/pull/107 ("side peak -18.7 dB, now -38.8 dB")
- [x] The burst of the second toy: 4 ms, every 2 seconds, the same in both channels - source: peak_steps.py:17 (`lt(mod(t,2),0.004)`) and line 73 (`-ac 2`)
- [x] Code cards: peak_steps.py lines 40-47 and 56-67, shown unchanged - source: peak_steps.py:40
- [x] Output cards: peak_steps.expected lines 1-5 and 7-8 equal a fresh run - source: peak_steps.expected:1
- [x] Toy: report -2.00, WAV -1.57, AAC without PNS -0.43, AAC with PNS +1.54 dBTP; left minus right -4.6 dB with PNS - source: peak_steps.expected:2-5
- [x] Chart, by hand: 2.00 - 1.57 = 0.43; 1.57 - 0.43 = 1.14; 0.43 + 1.54 = 1.97; together 3.54 dB - source: peak_steps.expected:2-5
- [x] A real case: loudnorm reported -2.0 for a mix that measured -0.98 dBTP as a WAV - source: https://github.com/nghiep-pham-ecosys/ecosys/blob/main/skills/lessons/lessons.md ("Measure the encoded file, not the loudness filter's report", S34, 2026-12-15)
- [x] The first fix went to the wrong stage, cost one full render and came out at -16.5 LUFS - source: https://github.com/nghiep-pham-ecosys/ecosys/blob/main/skills/lessons/lessons.md ("one full re-render was spent on the wrong stage and came out at -16.5 LUFS")
- [x] The source mix was mono and clean; the encoded file had a burst of 0.5 ms in one channel - source: https://github.com/nghiep-pham-ecosys/ecosys/blob/main/skills/lessons/lessons.md (the lesson above the previous one: "a 0.5 ms burst in one channel"; the way to find it: compare the source mix, the normalised mix and the decoded AAC)
- [x] Three changes: -aac_pns 0 in every AAC encode, clicks limited before loudnorm, the encoded file measured and normalised again when needed - source: https://github.com/nghiep-pham-ecosys/nghiep-motion-studio/pull/107
- [x] A click is a 50 ms window more than 3 dB above the reference peak - source: https://github.com/nghiep-pham-ecosys/nghiep-motion-studio/blob/main/docs/spec.md ("Loudness", step 2)
- [x] The lesson rendered again: -14.3 LUFS, -1.5 dBTP, gate 8 of 8 - source: https://github.com/nghiep-pham-ecosys/nghiep-motion-studio/pull/107 ("-14.3 LUFS, -1.5 dBTP, gate 8/8")
- [x] The first two layers were enough for it - source: https://github.com/nghiep-pham-ecosys/nghiep-motion-studio/blob/main/docs/spec.md ("the same lesson re-rendered with PNS off and step 2 measured -1.47 dBTP"; step 6 starts above -1.2)
- [x] The loop: trigger -1.2, aim -1.5, at most 2 passes; a file that is still over the limit gets a warning, and the gate refuses it - source: https://github.com/nghiep-pham-ecosys/nghiep-motion-studio/blob/main/docs/spec.md ("Loudness", step 6)
- [x] Toy loop: -0.43 is 1.07 above -1.5; the next target is -3.07; the file is then at -1.85 dBTP; -14.1 LUFS both times - source: peak_steps.expected:7-8
- [x] By hand, turning the volume down fixes the peak and lowers the loudness by the same amount - source: https://github.com/nghiep-pham-ecosys/ecosys/blob/main/skills/lessons/lessons.md ("a peak fix that ignores integrated loudness then cost about 2 LU")
- [x] The test of the pull request: +0.14 dBTP, then -1.49 after one pass - source: https://github.com/nghiep-pham-ecosys/nghiep-motion-studio/blob/main/docs/spec.md ("the synthetic burst test -2.0 to +0.14 dBTP, and after one step 6 pass (TP target -3.64) -3.64 to -1.49 dBTP")
- [x] The manual calls the noise imperceptible - source: https://ffmpeg.org/ffmpeg-codecs.html (aac_pns)
- [x] ffmpeg 6.1.1 was used for the toys - source: `ffmpeg -version` on 2026-12-24; the version of the render on 15 December is not recorded in the pull request
- [x] The one-line check prints input_i and input_tp - source: check_file.sh:2 (run on 2026-12-24) and `measure_audio_cmd` in src/motion_studio/render.py, which uses the same filter
- [x] Opinion of the author: measure the file you ship, the way your gate does, and not the mix before the encoder - source: the lab-to-prod post of 2026-12-25 (content/2026-W52/2026-12-25-ai-eng-p12/post.md, status approved). Approved by Nghiep on 2026-12-24
- [x] Opinion of the author: "The number from an earlier step is a forecast" and "If a step comes after your check, your check is too early", also for an image, a build or a report - source: the author; it widens the approved opinion above. Approved by Nghiep on 2026-12-24
- [x] Opinion of the author: the loop stops after 2 passes on purpose, "I want a warning, not a loop that hides it" - source: the limit is in docs/spec.md, step 6; the reason is new. Approved by Nghiep on 2026-12-24
