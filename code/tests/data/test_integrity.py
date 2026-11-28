import hashlib


# -------------------------------------------------------- integrity / cache ids
def test_manifest_rejects_paths_outside_the_subject(tmp_path):
    from mteval.data_loader.integrity import verify_manifest
    subj = tmp_path / "s"
    subj.mkdir()
    (subj / "a.txt").write_text("x")
    (tmp_path / "secret.txt").write_text("secret")
    h = hashlib.sha256(b"x").hexdigest().upper()
    (subj / "MANIFEST.sha256").write_text(f"{h} *a.txt\n{'0' * 64}  ../secret.txt\n")
    ok, errors = verify_manifest(subj)
    assert not ok and list(errors) == ["../secret.txt"] and "escapes" in errors["../secret.txt"]
