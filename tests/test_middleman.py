import middleman


def test_hash_is_stable_regardless_of_key_order():
    a = {"compressor_sr_no": "C1", "customer_name": "X", "rpm": "1500"}
    b = {"rpm": "1500", "customer_name": "X", "compressor_sr_no": "C1"}
    assert middleman.get_hash(a) == middleman.get_hash(b)


def test_hash_changes_when_any_field_changes():
    a = {"compressor_sr_no": "C1", "customer_name": "X"}
    b = {"compressor_sr_no": "C1", "customer_name": "Y"}
    assert middleman.get_hash(a) != middleman.get_hash(b)


def test_state_roundtrip(tmp_path, monkeypatch):
    monkeypatch.setattr(middleman, "STATE_FILE", str(tmp_path / "state.json"))
    assert middleman.load_state() == {}
    middleman.save_state({"C1": "abc"})
    assert middleman.load_state() == {"C1": "abc"}
