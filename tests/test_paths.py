"""Pruebas de rutas para desarrollo y ejecutables empaquetados."""

from __future__ import annotations

import os
import tempfile
import unittest
from pathlib import Path
from unittest import mock

from core import config as config_module
from core import paths


class UserDataTests(unittest.TestCase):
    def test_home_override_is_used(self):
        with tempfile.TemporaryDirectory() as directory:
            with mock.patch.dict(
                os.environ, {paths.HOME_ENV: directory}
            ):
                result = paths.user_data_dir()

        self.assertEqual(result, Path(directory).resolve())

    def test_log_file_lives_in_user_data(self):
        with tempfile.TemporaryDirectory() as directory:
            with mock.patch.dict(
                os.environ, {paths.HOME_ENV: directory}
            ):
                result = paths.log_file()

        self.assertEqual(
            result, Path(directory).resolve() / "modo-democracia.log"
        )


class ConfigLocationTests(unittest.TestCase):
    def test_development_uses_project_config(self):
        with tempfile.TemporaryDirectory() as directory:
            root = Path(directory)
            (root / "config.toml").write_text("[general]\n", encoding="utf-8")

            with mock.patch.object(paths, "is_frozen", return_value=False), \
                    mock.patch.object(paths, "bundle_dir", return_value=root):
                result = paths.config_file()

        self.assertEqual(result, root / "config.toml")

    def test_frozen_copies_template_to_user_data(self):
        with tempfile.TemporaryDirectory() as directory:
            root = Path(directory)
            bundle = root / "bundle"
            bundle.mkdir()
            (bundle / "config.toml").write_text(
                '[general]\nlanguage = "es"\n', encoding="utf-8"
            )
            executable = root / "app"
            executable.mkdir()
            home = root / "home"

            with mock.patch.object(paths, "is_frozen", return_value=True), \
                    mock.patch.object(
                        paths, "bundle_dir", return_value=bundle
                    ), \
                    mock.patch.object(
                        paths, "executable_dir", return_value=executable
                    ), \
                    mock.patch.dict(
                        os.environ, {paths.HOME_ENV: str(home)}
                    ):
                result = paths.config_file()
                self.assertTrue(result.is_file())
                self.assertIn(
                    'language = "es"',
                    result.read_text(encoding="utf-8"),
                )

        self.assertEqual(result, home.resolve() / "config.toml")

    def test_portable_config_next_to_executable_wins(self):
        with tempfile.TemporaryDirectory() as directory:
            root = Path(directory)
            executable = root / "app"
            executable.mkdir()
            portable = executable / "config.toml"
            portable.write_text("[general]\n", encoding="utf-8")

            with mock.patch.object(paths, "is_frozen", return_value=True), \
                    mock.patch.object(
                        paths, "executable_dir", return_value=executable
                    ):
                result = paths.config_file()

        self.assertEqual(result, portable)

    def test_config_override_takes_precedence(self):
        with tempfile.TemporaryDirectory() as directory:
            custom = Path(directory) / "custom.toml"
            custom.write_text("[general]\n", encoding="utf-8")

            with mock.patch.dict(
                os.environ, {paths.CONFIG_ENV: str(custom)}
            ):
                result = paths.config_file()

        self.assertEqual(result, custom.resolve())

    def test_base_dirs_include_config_and_bundle(self):
        with tempfile.TemporaryDirectory() as directory:
            root = Path(directory)
            bundle = root / "bundle"
            config_dir = root / "config"
            bundle.mkdir()
            config_dir.mkdir()
            config = config_dir / "config.toml"
            config.write_text("[general]\n", encoding="utf-8")

            with mock.patch.object(paths, "is_frozen", return_value=False), \
                    mock.patch.object(
                        paths, "bundle_dir", return_value=bundle
                    ), \
                    mock.patch.object(
                        paths, "config_file", return_value=config
                    ):
                result = paths.config_base_dirs()

        self.assertEqual(result, [config_dir, bundle])


class MultiBaseResolutionTests(unittest.TestCase):
    def test_asset_falls_back_to_bundle(self):
        with tempfile.TemporaryDirectory() as directory:
            root = Path(directory)
            config_dir = root / "config"
            bundle = root / "bundle"
            (bundle / "Assets").mkdir(parents=True)
            config_dir.mkdir()
            image = bundle / "Assets" / "logo.png"
            image.write_bytes(b"logo")

            result = config_module.resolve_asset(
                {"logo": "Assets/logo.png"},
                "logo",
                [config_dir, bundle],
            )

        self.assertEqual(result, image.resolve())

    def test_asset_in_config_dir_takes_precedence(self):
        with tempfile.TemporaryDirectory() as directory:
            root = Path(directory)
            config_dir = root / "config"
            bundle = root / "bundle"
            (config_dir / "Assets").mkdir(parents=True)
            (bundle / "Assets").mkdir(parents=True)
            custom = config_dir / "Assets" / "logo.png"
            custom.write_bytes(b"custom")
            (bundle / "Assets" / "logo.png").write_bytes(b"bundle")

            result = config_module.resolve_asset(
                {"logo": "Assets/logo.png"},
                "logo",
                [config_dir, bundle],
            )

        self.assertEqual(result, custom.resolve())

    def test_voice_model_uses_first_existing_directory(self):
        with tempfile.TemporaryDirectory() as directory:
            root = Path(directory)
            config_dir = root / "config"
            bundle = root / "bundle"
            config_dir.mkdir()
            model = (
                bundle
                / config_module.DEFAULT_MODEL_PATH
            )
            model.mkdir(parents=True)

            result = config_module.voice_model_path(
                {}, [config_dir, bundle]
            )

        self.assertEqual(result, model)

    def test_voice_model_returns_first_candidate_when_missing(self):
        with tempfile.TemporaryDirectory() as directory:
            root = Path(directory)
            config_dir = root / "config"
            bundle = root / "bundle"
            config_dir.mkdir()
            bundle.mkdir()

            result = config_module.voice_model_path(
                {}, [config_dir, bundle]
            )

        self.assertEqual(
            result, config_dir / config_module.DEFAULT_MODEL_PATH
        )


if __name__ == "__main__":
    unittest.main()
