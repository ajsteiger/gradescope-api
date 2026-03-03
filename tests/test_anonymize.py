"""Unit tests for the anonymize option added to Member, Extension, GSConnection, and Account."""

import datetime

import pytest

from gradescopeapi.classes.extensions import Extension
from gradescopeapi.classes.member import Member


# ---------------------------------------------------------------------------
# Helper factories
# ---------------------------------------------------------------------------


def make_member(**overrides) -> Member:
    defaults = dict(
        full_name="Jane Doe",
        first_name="Jane",
        last_name="Doe",
        sid="N12345678",
        email="jd1234@university.edu",
        role="Student",
        user_id="9876543",
        num_submissions=3,
        sections="Section 001",
        course_id="753413",
    )
    defaults.update(overrides)
    return Member(**defaults)


def make_extension(**overrides) -> Extension:
    now = datetime.datetime(2024, 4, 15, tzinfo=datetime.timezone.utc)
    defaults = dict(
        name="Jane Doe",
        release_date=now,
        due_date=now + datetime.timedelta(days=1),
        late_due_date=now + datetime.timedelta(days=2),
        delete_path="/courses/753413/assignments/4330410/extensions/9876543",
    )
    defaults.update(overrides)
    return Extension(**defaults)


# ---------------------------------------------------------------------------
# Member.anonymized()
# ---------------------------------------------------------------------------


class TestMemberAnonymized:
    def test_pii_fields_cleared(self):
        member = make_member()
        anon = member.anonymized()
        assert anon.full_name == ""
        assert anon.first_name == ""
        assert anon.last_name == ""
        assert anon.sid == ""
        assert anon.email == ""

    def test_non_pii_fields_preserved(self):
        member = make_member()
        anon = member.anonymized()
        assert anon.role == member.role
        assert anon.user_id == member.user_id
        assert anon.num_submissions == member.num_submissions
        assert anon.sections == member.sections
        assert anon.course_id == member.course_id

    def test_returns_new_object(self):
        member = make_member()
        anon = member.anonymized()
        assert anon is not member

    def test_original_unchanged(self):
        member = make_member()
        member.anonymized()
        assert member.full_name == "Jane Doe"
        assert member.email == "jd1234@university.edu"

    def test_idempotent(self):
        member = make_member()
        anon1 = member.anonymized()
        anon2 = anon1.anonymized()
        assert anon1 == anon2

    def test_member_with_none_user_id(self):
        member = make_member(user_id=None)
        anon = member.anonymized()
        assert anon.user_id is None
        assert anon.full_name == ""

    def test_already_empty_pii(self):
        member = make_member(full_name="", first_name="", last_name="", sid="", email="")
        anon = member.anonymized()
        assert anon.full_name == ""
        assert anon.email == ""


# ---------------------------------------------------------------------------
# Extension.anonymized()
# ---------------------------------------------------------------------------


class TestExtensionAnonymized:
    def test_name_cleared(self):
        ext = make_extension()
        anon = ext.anonymized()
        assert anon.name == ""

    def test_dates_preserved(self):
        ext = make_extension()
        anon = ext.anonymized()
        assert anon.release_date == ext.release_date
        assert anon.due_date == ext.due_date
        assert anon.late_due_date == ext.late_due_date

    def test_delete_path_preserved(self):
        ext = make_extension()
        anon = ext.anonymized()
        assert anon.delete_path == ext.delete_path

    def test_returns_new_object(self):
        ext = make_extension()
        anon = ext.anonymized()
        assert anon is not ext

    def test_original_unchanged(self):
        ext = make_extension()
        ext.anonymized()
        assert ext.name == "Jane Doe"

    def test_idempotent(self):
        ext = make_extension()
        anon1 = ext.anonymized()
        anon2 = anon1.anonymized()
        assert anon1 == anon2

    def test_none_dates_preserved(self):
        ext = make_extension(release_date=None, late_due_date=None)
        anon = ext.anonymized()
        assert anon.release_date is None
        assert anon.late_due_date is None
        assert anon.name == ""


# ---------------------------------------------------------------------------
# GSConnection anonymize parameter
# ---------------------------------------------------------------------------


class TestGSConnectionAnonymize:
    def test_default_anonymize_is_true(self):
        from gradescopeapi.classes.connection import GSConnection

        conn = GSConnection()
        assert conn.anonymize is True

    def test_anonymize_false(self):
        from gradescopeapi.classes.connection import GSConnection

        conn = GSConnection(anonymize=False)
        assert conn.anonymize is False

    def test_anonymize_true_explicit(self):
        from gradescopeapi.classes.connection import GSConnection

        conn = GSConnection(anonymize=True)
        assert conn.anonymize is True


# ---------------------------------------------------------------------------
# Account anonymize parameter
# ---------------------------------------------------------------------------


class TestAccountAnonymize:
    def _make_account(self, anonymize=True):
        import requests

        from gradescopeapi.classes.account import Account

        return Account(session=requests.Session(), anonymize=anonymize)

    def test_default_anonymize_is_true(self):
        from gradescopeapi.classes.account import Account
        import requests

        account = Account(session=requests.Session())
        assert account.anonymize is True

    def test_anonymize_stored_false(self):
        account = self._make_account(anonymize=False)
        assert account.anonymize is False

    def test_anonymize_stored_true(self):
        account = self._make_account(anonymize=True)
        assert account.anonymize is True
