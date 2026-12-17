import pytest

from app_model import session


class FakeStreamlit:
    def __init__(self, logged_in=False):
        self.session_state = {"logged_in": logged_in}
        self.messages = []

    def warning(self, message, **kwargs):
        self.messages.append(message)

    def page_link(self, *args, **kwargs):
        pass

    def stop(self):
        raise RuntimeError("page stopped")


def test_log_in_and_log_out_manage_session_state(monkeypatch):
    fake = FakeStreamlit()
    monkeypatch.setattr(session, "st", fake)
    session.init_session()
    session.log_in("DemoUser", "user")
    assert fake.session_state["logged_in"] is True
    assert fake.session_state["username"] == "DemoUser"
    session.log_out()
    assert fake.session_state["logged_in"] is False
    assert fake.session_state["username"] == ""


def test_require_login_stops_logged_out_user(monkeypatch):
    fake = FakeStreamlit(logged_in=False)
    monkeypatch.setattr(session, "st", fake)
    with pytest.raises(RuntimeError, match="page stopped"):
        session.require_login()
    assert fake.messages == ["Please sign in to continue."]
