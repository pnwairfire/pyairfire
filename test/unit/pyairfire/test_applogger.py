"""Tests for repeated application logger setup."""

import logging

import pytest

from pyairfire.applogging import applogger


@pytest.fixture
def logger(monkeypatch):
    monkeypatch.setattr(applogger, '_logger', None)
    logger = logging.Logger('application')
    yield logger
    for handler in logger.handlers[:]:
        logger.removeHandler(handler)
        handler.close()


def test_repeated_setup_logs_once(logger, capsys):
    applogger.setup_logger(logger=logger)
    applogger.setup_logger(logger=logger)

    logger.warning('one message')
    assert capsys.readouterr().out.count('one message') == 1


def test_setup_replaces_file_handler_and_keeps_caller_handler(logger, tmp_path, capsys):
    caller_handler = logging.NullHandler()
    logger.addHandler(caller_handler)
    path = tmp_path / 'application.log'
    applogger.setup_logger(logger=logger, log_file=str(path))
    file_handler = logger.handlers[-1]
    logger.warning('before')

    applogger.setup_logger(logger=logger)
    logger.warning('after')

    assert 'before' in path.read_text()
    assert 'after' not in path.read_text()
    assert 'after' in capsys.readouterr().out
    assert file_handler.stream is None
    assert caller_handler in logger.handlers
