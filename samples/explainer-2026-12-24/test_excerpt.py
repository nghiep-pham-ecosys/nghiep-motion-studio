"""An excerpt of tests/test_wait_until.py in lab-to-prod at 3d9cafd, lines 19-34, unchanged. Not meant to run alone."""

def test_delayed_early_run_waits_until_target():
    # cron 17:30Z (00:30 local) started 4.5 h late: 22:00Z = 05:00 local -> wait 3 h 15 min
    go, seconds, _ = wu.decide(utc(2026, 11, 17, 22, 0), AT, TZ, MAX)
    assert go and seconds == 3 * 3600 + 15 * 60


def test_run_after_target_goes_at_once():
    # the 01:15Z cron started 8 h late, as on 2026-11-17
    go, seconds, _ = wu.decide(utc(2026, 11, 17, 9, 9), AT, TZ, MAX)
    assert go and seconds == 0


def test_on_time_early_run_skips_when_wait_exceeds_job_limit():
    # cron 17:30Z on time = 00:30 local -> 7 h 45 min to wait, more than 5.5 h
    go, seconds, reason = wu.decide(utc(2026, 11, 17, 17, 30), AT, TZ, MAX)
    assert not go and seconds == 0 and "skip" in reason
