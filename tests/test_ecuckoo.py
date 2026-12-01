import os
import random
import sys

import pytest

PKG = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
sys.path.insert(0, os.path.join(PKG, "src"))
sys.path.insert(0, os.path.join(PKG, "scripts"))
import ecuckoo  # noqa: E402


def stored(table):
    return sorted(x for w in table.ways for x in w.slots if x is not None)


def test_regular_insert_keeps_every_key_below_threshold():
    rng = random.Random(1)
    t = ecuckoo.CuckooTable(3, 256, rng)
    keys = [rng.getrandbits(64) for _ in range(300)]
    for x in keys:
        _, failed = ecuckoo.insert_regular(t, x, rng, 32)
        assert not failed
    assert stored(t) == sorted(keys)
    assert t.count == 300


def test_elastic_resize_preserves_keys_and_grows():
    rng = random.Random(2)
    t = ecuckoo.ElasticTable(3, 128, rng, 0.6, 4, 64)
    keys = []
    for _ in range(700):
        x = rng.getrandbits(64)
        keys.append(x)
        assert not t.insert(x)[1]
        assert not t.step()[1]
    assert not t.resizing
    assert t.current.size == 512
    assert stored(t.current) == sorted(keys)


def resize_length(adaptive):
    rng = random.Random(3)
    t = ecuckoo.ElasticTable(2, 512, rng, 0.6, 4, 64, adaptive=adaptive)
    n = 0
    for _ in range(1800):
        t.insert(rng.getrandbits(64))
        t.step()
        n += t.resizing
    assert not t.resizing and t.current.size == 2048
    return n


def test_adaptive_rule_finishes_resize_sooner():
    assert resize_length(True) < resize_length(False)


def test_runner_refuses_without_valid_seal(tmp_path, monkeypatch):
    import run_extension
    monkeypatch.setattr(run_extension.integrity, "check_seal", lambda pkg: ["changed: x"])
    with pytest.raises(SystemExit):
        run_extension.main(str(tmp_path / "ext"))
    assert not (tmp_path / "ext").exists()


def test_runner_refuses_to_overwrite(tmp_path, monkeypatch):
    import run_extension
    monkeypatch.setattr(run_extension.integrity, "check_seal", lambda pkg: [])
    monkeypatch.setattr(run_extension, "SEEDS", range(0, 1))
    monkeypatch.setattr(run_extension, "SIZE", 64)
    run_extension.main(str(tmp_path / "ext"))
    assert (tmp_path / "ext" / "rows.jsonl").read_text().count("\n") == 2
    with pytest.raises(FileExistsError):
        run_extension.main(str(tmp_path / "ext"))
