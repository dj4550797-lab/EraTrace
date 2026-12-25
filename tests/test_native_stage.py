import json
from pathlib import Path

import pytest

from eratrace.native_stage import template_spec, validate_native_stage, stage_fingerprint
from eratrace.director import validate_project


def test_native_spec_validation():
    spec, duration = template_spec('ca:graph', {'values': [2, 3, 5], 'label': 'New data'})
    assert spec['label'] == 'New data' and duration == 4
    for bad in ({'values': []}, {'values': [0, 0]}, {'values': [1, float('nan')]}, {'values': [1, 2], 'bogus': 3}):
        with pytest.raises(ValueError):
            template_spec('ca:graph', bad)
    with pytest.raises(ValueError):
        validate_native_stage({'entry_id': 'lo:living-screencast', 'html': 'native/a.html'})
    with pytest.raises(ValueError):
        validate_native_stage({'entry_id': 'ev:3d-globe-network', 'html': 'native/../secret.html'})


def test_native_authored_source_changes_resume_hash(tmp_path):
    (tmp_path / 'native').mkdir()
    html = tmp_path / 'native' / 'test.html'
    html.write_text('first')
    stage = {'entry_id': 'ev:3d-globe-network', 'html': 'native/test.html'}
    a = stage_fingerprint(stage, tmp_path)
    html.write_text('another original stage')
    assert a != stage_fingerprint(stage, tmp_path)


def test_project_rejects_unimplemented_native_spec():
    project = {'title': 'Native', 'mode': 'PLAN_ONLY', 'scenes': [{'id': 'test', 'duration_s': 4, 'native_stage': {'entry_id': 'svd:T01', 'spec': {}}}]}
    assert not validate_project(project)['ok']
