import importlib.util
import os
import runpy
from unittest import mock

from django.core.exceptions import ImproperlyConfigured
from django.test import SimpleTestCase

SETTINGS_PATH = importlib.util.find_spec("shift_table.settings").origin
ENV_NAMES = ("DJANGO_DEBUG", "DJANGO_SECRET_KEY", "DJANGO_ALLOWED_HOSTS")


def load_settings(**env):
    # 読み込み済みの設定を書き換えないよう、別の名前空間で実行する
    with mock.patch.dict(os.environ):
        for name in ENV_NAMES:
            os.environ.pop(name, None)
        os.environ.update(env)
        return runpy.run_path(SETTINGS_PATH)


class SettingsFromEnvTest(SimpleTestCase):
    def test_stops_without_secret_key_when_debug_is_off(self):
        with self.assertRaises(ImproperlyConfigured):
            load_settings()

    def test_stops_with_empty_secret_key_when_debug_is_off(self):
        with self.assertRaises(ImproperlyConfigured):
            load_settings(DJANGO_SECRET_KEY="")

    def test_generates_secret_key_when_debug_is_on(self):
        settings = load_settings(DJANGO_DEBUG="1")

        self.assertTrue(settings["DEBUG"])
        self.assertTrue(settings["SECRET_KEY"])

    def test_reads_secret_key_from_env(self):
        settings = load_settings(DJANGO_SECRET_KEY="secret-from-env")

        self.assertFalse(settings["DEBUG"])
        self.assertEqual(settings["SECRET_KEY"], "secret-from-env")

    def test_debug_accepts_true_case_insensitively(self):
        settings = load_settings(DJANGO_DEBUG="True")

        self.assertTrue(settings["DEBUG"])

    def test_debug_stays_off_for_false_string(self):
        settings = load_settings(
            DJANGO_DEBUG="False", DJANGO_SECRET_KEY="secret-from-env"
        )

        self.assertFalse(settings["DEBUG"])

    def test_allowed_hosts_are_split_by_comma(self):
        settings = load_settings(
            DJANGO_SECRET_KEY="secret-from-env",
            DJANGO_ALLOWED_HOSTS="shift.example.com, www.shift.example.com,",
        )

        self.assertEqual(
            settings["ALLOWED_HOSTS"], ["shift.example.com", "www.shift.example.com"]
        )

    def test_allowed_hosts_are_empty_when_unset(self):
        settings = load_settings(DJANGO_SECRET_KEY="secret-from-env")

        self.assertEqual(settings["ALLOWED_HOSTS"], [])
