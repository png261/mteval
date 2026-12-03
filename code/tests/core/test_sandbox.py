import time


# --------------------------------------------------------------- sandbox/runner
def test_sandbox_timeout_kills_process_group_and_reports_124():
    from mteval.core.sandbox import ExecutionSandbox, TIMEOUT_RETURNCODE, NOT_FOUND_RETURNCODE
    sb = ExecutionSandbox(timeout_sec=1)
    t0 = time.time()
    code, _, err = sb.run_command(["sh", "-c", "sleep 30 & wait"])
    assert code == TIMEOUT_RETURNCODE == 124 and time.time() - t0 < 10 and "timed out" in err
    assert sb.run_command(["definitely-not-a-program"])[0] == NOT_FOUND_RETURNCODE
    assert sb.run_command(["sh", "-c", "echo hi; exit 3"])[:2] == (3, "hi\n")
    assert sb.run_command(["sh", "-c", "kill -SEGV $$"])[0] == -11
