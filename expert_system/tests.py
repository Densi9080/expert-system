# tests.py
import json
from unittest.mock import patch, MagicMock

import clips as clips_module

from django.test import TestCase, Client
from django.contrib.auth.models import User
from django.urls import reverse

from .models import DiagnosticSession, DiagnosticStep


class ModelTests(TestCase):
    def setUp(self):
        self.user = User.objects.create_user("alice", password="secret")

    def test_session_belongs_to_user(self):
        s = DiagnosticSession.objects.create(user=self.user)
        self.assertEqual(s.user, self.user)
        self.assertFalse(s.finished)

    def test_step_parent_child_relation(self):
        s = DiagnosticSession.objects.create(user=self.user)
        root = DiagnosticStep.objects.create(
            session=s, parent=None, question_id="ping-fails",
            question_text="Пингуется ли BMC?", answer="yes",
            facts_snapshot=["symptom ping-fails"],
        )
        child = DiagnosticStep.objects.create(
            session=s, parent=root, question_id="host-os-running",
            question_text="Хост работает?", answer="no",
            facts_snapshot=["symptom ping-fails", "not-symptom host-os-running"],
        )
        self.assertEqual(child.parent, root)
        self.assertIn(child, root.children.all())

    def test_facts_snapshot_is_json_list(self):
        s = DiagnosticSession.objects.create(user=self.user)
        step = DiagnosticStep.objects.create(
            session=s, question_id="certificate-error",
            question_text="Ошибка сертификата?", answer="yes",
            facts_snapshot=["symptom certificate-error"],
        )
        step.refresh_from_db()
        self.assertIsInstance(step.facts_snapshot, list)


class AuthTests(TestCase):
    def setUp(self):
        self.user = User.objects.create_user("bob", password="secret")
        self.client = Client()

    def test_anonymous_redirected_to_login(self):
        s = DiagnosticSession.objects.create(user=self.user)
        resp = self.client.get(reverse("diagnose", args=[s.id]))
        self.assertEqual(resp.status_code, 302)
        self.assertIn("/login/", resp["Location"])

    def test_other_users_session_forbidden(self):
        other = User.objects.create_user("eve", password="secret")
        s = DiagnosticSession.objects.create(user=other)
        self.client.login(username="bob", password="secret")
        resp = self.client.get(reverse("diagnose", args=[s.id]))
        self.assertEqual(resp.status_code, 404)

    def test_start_session_requires_login(self):
        resp = self.client.get(reverse("start_session"))
        self.assertEqual(resp.status_code, 302)


@patch("expert_system.views.load_rules")
class ViewTests(TestCase):
    """Тесты view с замоканным CLIPS, чтобы проверять только логику сохранения."""

    def setUp(self):
        self.user = User.objects.create_user("carol", password="secret")
        self.client.login(username="carol", password="secret")
        self.session = DiagnosticSession.objects.create(user=self.user)

    def _fake_env(self, diagnoses=None, asks=None):
        env = MagicMock()
        # Явно отключаем "магию" assert_* в этом моке:
        env.configure_mock(**{"assert_string": MagicMock()})
        facts = []
        for d in (diagnoses or []):
            f = MagicMock()
            f.template.name = "diagnosis"
            f.__getitem__.return_value = d
            facts.append(f)
        for a in (asks or []):
            f = MagicMock()
            f.template.name = "ask"
            f.__getitem__.return_value = a
            facts.append(f)
        env.facts.return_value = facts
        return env

    def test_post_yes_saves_symptom_fact(self, mock_load):
        env = self._fake_env(asks=["host-os-running"])
        with patch("expert_system.views.clips.Environment", return_value=env):
            resp = self.client.post(
                reverse("diagnose", args=[self.session.id]),
                {"qid": "ping-fails", "answer": "yes",
                 "facts": "[]", "parent_step": ""},
            )
        self.assertEqual(resp.status_code, 200)
        step = DiagnosticStep.objects.get(session=self.session)
        self.assertEqual(step.answer, "yes")
        self.assertIn("symptom ping-fails", step.facts_snapshot)

    def test_post_no_saves_negative_fact(self, mock_load):
        env = self._fake_env(asks=["host-os-running"])
        with patch("expert_system.views.clips.Environment", return_value=env):
            self.client.post(
                reverse("diagnose", args=[self.session.id]),
                {"qid": "ping-fails", "answer": "no",
                 "facts": "[]", "parent_step": ""},
            )
        step = DiagnosticStep.objects.get(session=self.session)
        self.assertIn("not-symptom ping-fails", step.facts_snapshot)

    def test_post_diagnosis_finishes_session(self, mock_load):
        env = self._fake_env(diagnoses=["Сертификат истёк"])
        with patch("expert_system.views.clips.Environment", return_value=env):
            resp = self.client.post(
                reverse("diagnose", args=[self.session.id]),
                {"qid": "certificate-expired", "answer": "yes",
                 "facts": "[\"symptom certificate-error\"]", "parent_step": ""},
            )
        self.session.refresh_from_db()
        self.assertTrue(self.session.finished)
        self.assertIn("Сертификат истёк", self.session.final_diagnosis)
        self.assertContains(resp, "Сертификат истёк")

    def test_post_requires_csrf(self, mock_load):
        client = Client(enforce_csrf_checks=True)
        client.login(username="carol", password="secret")
        resp = client.post(
            reverse("diagnose", args=[self.session.id]),
            {"qid": "ping-fails", "answer": "yes", "facts": "[]"},
        )
        self.assertEqual(resp.status_code, 403)


class HistoryApiTests(TestCase):
    def setUp(self):
        self.user = User.objects.create_user("dave", password="secret")
        self.client.login(username="dave", password="secret")
        self.session = DiagnosticSession.objects.create(user=self.user)
        self.root = DiagnosticStep.objects.create(
            session=self.session, parent=None, question_id="certificate-error",
            question_text="Ошибка сертификата?", answer="yes",
            facts_snapshot=["symptom certificate-error"],
        )
        self.child = DiagnosticStep.objects.create(
            session=self.session, parent=self.root, question_id="certificate-expired",
            question_text="Сертификат истёк?", answer="yes",
            facts_snapshot=["symptom certificate-error", "symptom certificate-expired"],
        )

    def test_history_returns_json_with_tree(self):
        resp = self.client.get(reverse("session_history_api", args=[self.session.id]))
        self.assertEqual(resp.status_code, 200)
        data = resp.json()
        self.assertEqual(data["session"]["id"], self.session.id)
        self.assertEqual(len(data["steps"]), 2)
        child = next(s for s in data["steps"] if s["parent"] == self.root.id)
        self.assertEqual(child["question_id"], "certificate-expired")
        self.assertEqual(child["facts_snapshot"][-1], "symptom certificate-expired")

    def test_history_only_own_sessions(self):
        other = User.objects.create_user("mallory", password="secret")
        foreign = DiagnosticSession.objects.create(user=other)
        resp = self.client.get(reverse("session_history_api", args=[foreign.id]))
        self.assertEqual(resp.status_code, 404)

    def test_history_pagination(self):
        for i in range(30):
            DiagnosticStep.objects.create(
                session=self.session, parent=self.root, question_id=f"q{i}",
                question_text=f"Q{i}", answer="no", facts_snapshot=[],
            )
        resp = self.client.get(
            reverse("session_history_api", args=[self.session.id]) + "?page=2&size=10"
        )
        data = resp.json()
        self.assertEqual(len(data["steps"]), 10)
        self.assertEqual(data["page"], 2)


class IntegrationTests(TestCase):
    """Один тест с настоящими правилами CLIPS, без моков."""

    def setUp(self):
        self.user = User.objects.create_user("erin", password="secret")
        self.client.login(username="erin", password="secret")
        self.session = DiagnosticSession.objects.create(user=self.user)

    def test_certificate_path_reaches_diagnosis(self):
        # Шаг 1: ошибка сертификата — да
        self.client.post(reverse("diagnose", args=[self.session.id]),
                         {"qid": "certificate-error", "answer": "yes",
                          "facts": "[]"})
        # Шаг 2: сертификат истёк — да
        resp = self.client.post(reverse("diagnose", args=[self.session.id]),
                                {"qid": "certificate-expired", "answer": "yes",
                                 "facts": json.dumps(["symptom certificate-error"])})
        self.session.refresh_from_db()
        self.assertTrue(self.session.finished)
        self.assertContains(resp, "сертификат")