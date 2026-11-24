import json
import pytest
from autoresearch.artifacts import validate_artifact


def test_simple_analysis_routes_to_one_json_and_checks_target_identity():
    body = {'node_id': 'N001', 'mode': 'research', 'research_sha': 'a'*40, 'version': 1}
    context = {'node_id': 'N001', 'mode': 'research', 'version': 1}
    result = validate_artifact('analysis', json.dumps(body), context)
    assert result == {'relative_path': 'nodes/N001/analysis.json', 'format': 'analysis-json'}
    with pytest.raises(ValueError):
        validate_artifact('analysis', json.dumps({**body, 'node_id': 'N002'}), context)
