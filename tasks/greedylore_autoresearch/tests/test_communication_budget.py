"""Root-relative budgets count complete trajectories, not the last resume."""
# ruff: noqa: S101
import copy
import json

import pytest
from greedylore_autoresearch_grader.communication import budget_report, collect_measurement


def records(directory, start, end, value=100, ranks=4):
    directory.mkdir(parents=True, exist_ok=True)
    for rank in range(ranks):
        with (directory / f'rank-{rank}.jsonl').open('a') as stream:
            stream.write(json.dumps(dict(accounting_version='collective-ring-bytes-v1',
                measurement_id='hash:task', rank=rank, world_size=4, phase='quality',
                start_step=start, end_step=end, sent_bytes=value, valid=True)) + '\n')


def collect(directories, end=100):
    return collect_measurement(directories, contract_hash='hash', workload='task',
        phase='quality', start_step=0, end_step=end, world_size=4)


def test_resume_counts_prefix_once_and_ignores_work_after_checkpoint(tmp_path):
    first, resumed = tmp_path/'first', tmp_path/'resumed'
    records(first, 0, 50)
    records(first, 50, 75, 999)  # discarded when resuming step 50
    records(resumed, 50, 100, 200)
    measurement = collect([first, resumed])
    assert measurement['modeled_bytes'] == 1200
    assert collect([first, resumed, resumed]) == measurement


@pytest.mark.parametrize('fault', ['missing_rank', 'gap', 'identity', 'negative', 'invalid'])
def test_incomplete_or_invalid_accounting_fails_closed(tmp_path, fault):
    records(tmp_path, 0 if fault != 'gap' else 10, 100, ranks=3 if fault == 'missing_rank' else 4)
    path = tmp_path/'rank-0.jsonl'
    row = json.loads(path.read_text())
    if fault == 'identity':
        row['measurement_id'] = 'another:task'
    if fault == 'negative':
        row['sent_bytes'] = -1
    if fault == 'invalid':
        row['valid'] = False
    path.write_text(json.dumps(row)+'\n')
    with pytest.raises(ValueError):
        collect([tmp_path])


def measurement(value=100):
    return dict(accounting='collective-ring-bytes-v1', contract_hash='hash', workload='task',
                phase='quality', start_step=0, end_step=100, world_size=4, modeled_bytes=value)


def report(candidate, root):
    return budget_report({'max_root_ratio':1.05, 'accounting':'collective-ring-bytes-v1'},
                         candidate, root, expected={'quality':['task']})


def test_budget_is_per_workload_root_relative_and_inclusive():
    root = {'quality':{'task':measurement()}}
    for value, passed in [(0, True), (50, True), (105, True), (105.001, False)]:
        result = report({'quality':{'task':measurement(value)}}, root)
        assert result['passed'] is passed
    assert not report({'quality':{}}, root)['passed']
    assert not report(root, None)['passed']
    changed = copy.deepcopy(root)
    changed['quality']['task']['end_step'] = 200
    assert not report(changed, root)['passed']


def test_timing_checks_every_repetition_and_requires_same_window():
    def timing(value=100):
        return {**measurement(value), 'phase':'timing'}
    root = {'timing':{'task':[timing(), timing()]}}
    candidate = {'timing':{'task':[timing(50), timing(106)]}}
    result = budget_report({'max_root_ratio':1.05, 'accounting':'collective-ring-bytes-v1'},
                           candidate, root, expected={'timing':['task']})
    assert not result['passed']


def test_checkpoint_ancestry_excludes_discarded_work_and_survives_cache_replay(tmp_path):
    from types import SimpleNamespace

    from autoresearch.staged_execution import Execution
    execution = Execution.__new__(Execution)
    execution.host = SimpleNamespace(node_id='N001')
    execution.artifacts = SimpleNamespace(node_root=lambda _:tmp_path)
    profile = dict(name='task', contract_hash='hash', gpu_count=4)
    first, second, cached = [tmp_path / 'runs' / name for name in ('first', 'second', 'cached')]
    for work in (first, second, cached):
        work.mkdir(parents=True)
    (first / 'communication-resume.json').write_text(json.dumps({'checkpoint':None}))
    records(first / 'quality/task/communication', 0, 50)
    records(first / 'quality/task/communication', 50, 100, 9999)
    checkpoint = first / 'checkpoints/task/step-00000050'
    checkpoint.mkdir(parents=True)
    (checkpoint / 'manifest.json').write_text(json.dumps({'status':'complete', 'update_step':50}))
    (second / 'communication-resume.json').write_text(json.dumps({'checkpoint':str(checkpoint)}))
    records(second / 'quality/task/communication', 50, 100, 200)
    expected = execution._quality_communication(second, profile, 100)
    assert expected['modeled_bytes'] == 1200
    (cached / 'communication-source.json').write_text(json.dumps({'work':str(second)}))
    assert execution._quality_communication(cached, profile, 100) == expected
    assert execution._quality_communication(cached, profile, 100) == expected
    (second / 'communication-source.json').write_text(json.dumps({'work':str(cached)}))
    with pytest.raises(ValueError, match='cyclic'):
        execution._quality_communication(cached, profile, 100)


@pytest.mark.parametrize('tail', ['invalid_counter', 'truncated_json'])
def test_completed_checkpoint_prefix_survives_discarded_tail(tmp_path, tail):
    records(tmp_path, 0, 25)
    records(tmp_path, 25, 50, 200)
    for rank in range(4):
        path = tmp_path / f'rank-{rank}.jsonl'
        if tail == 'invalid_counter':
            row = json.loads(path.read_text().splitlines()[-1])
            suffix = json.dumps({**row, 'start_step': 50, 'end_step': 100, 'valid': False})
        else:
            suffix = '{"metadata":'
        with path.open('a') as stream:
            stream.write(suffix)
    assert collect([tmp_path], end=50)['modeled_bytes'] == 1200
    with pytest.raises(ValueError):
        collect([tmp_path], end=100)


@pytest.mark.parametrize('prefix', ['{"metadata":', 'null', '{"metadata":42}'])
def test_malformed_required_prefix_is_not_ignored(tmp_path, prefix):
    records(tmp_path, 0, 50)
    path = tmp_path / 'rank-0.jsonl'
    path.write_text(prefix + '\n' + path.read_text())
    with pytest.raises(ValueError, match='malformed communication evidence'):
        collect([tmp_path], end=50)


def test_endpoint_and_discarded_tail_do_not_hide_a_prefix_gap(tmp_path):
    records(tmp_path, 25, 50)
    for path in tmp_path.glob('rank-*.jsonl'):
        with path.open('a') as stream:
            stream.write('{"metadata":')
    with pytest.raises(ValueError, match='incomplete communication evidence'):
        collect([tmp_path], end=50)
