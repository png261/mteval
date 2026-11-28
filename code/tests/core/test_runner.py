


def test_runner_checks_the_relation_when_given_an_oracle(tmp_path):
    from mteval.core.runner import PairRunner
    prog = tmp_path / "echo.sh"
    prog.write_text("#!/bin/sh\necho $1\n")
    prog.chmod(0o755)
    r = PairRunner()
    ok, info = r.run_pair(prog, "a", "b")
    assert ok and info["relation_checked"] is False
    ok, info = r.run_pair(prog, "a", "b", oracle=lambda s, f: s == f)
    assert not ok and info["relation_holds"] is False
    assert r.run_pair(prog, "a", "a", oracle=lambda s, f: s == f)[0]
