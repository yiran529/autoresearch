import pytest
from coral.grader.analysis_artifacts import publish_analysis, load_analysis, analysis_sidecars


def test_canonical_single_json_replay_and_conflict(tmp_path):
    path = tmp_path / 'N001/analysis.json'
    document = dict(node_id='N001', mode='research', research_sha='a'*40, version=1,
                    assessment={}, findings=[], open_questions=[])
    publish_analysis(path, document)
    publish_analysis(path, document)
    assert load_analysis(path) == document
    assert list(path.parent.iterdir()) == [path]
    assert analysis_sidecars(path) == ()
    with pytest.raises(ValueError, match='immutable'):
        publish_analysis(path, {**document, 'findings': ['changed']})


def test_revision_retains_private_history(tmp_path):
    path = tmp_path / 'public/N001/analysis.json'
    history = tmp_path / 'private/N001'
    document = dict(node_id='N001', mode='research', research_sha='a'*40, version=1,
                    assessment={}, findings=[], open_questions=[])
    publish_analysis(path, document, history_root=history)
    revised = {**document, 'version': 2, 'findings': ['new']}
    publish_analysis(path, revised, history_root=history)
    assert load_analysis(history / 'research_v1.json') == document
    assert load_analysis(path) == revised
    assert list(path.parent.iterdir()) == [path]
