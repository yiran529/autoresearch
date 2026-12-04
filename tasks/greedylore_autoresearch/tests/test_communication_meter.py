"""Exercise the real preload boundary using an ABI-compatible CPU-only backend."""
# ruff: noqa: S101
import json
import os
import subprocess
import sys

import pytest
from greedylore_autoresearch_grader.communication_meter import prepare_environment


@pytest.fixture
def meter(tmp_path):
    env = prepare_environment(tmp_path / 'records', 'contract:workload', 4,
                              build_directory=tmp_path / 'build')
    source = tmp_path / 'fake.c'
    source.write_text('''
#include <stdlib.h>
int ncclCommCount(void *p,int *n) {
    const char *size = getenv("FAKE_COMM_SIZE");
    *n = atoi(size ? size : getenv("CORAL_COMMUNICATION_WORLD_SIZE"));
    return 0;
}
int ncclCommUserRank(void *p,int *n) { *n=atoi(getenv("RANK"));return 0; }
int cudaStreamIsCapturing(void *p,int *n) { *n=getenv("FAKE_CAPTURE")?1:0;return 0; }
int ncclAllReduce(){return 0;} int ncclAllGather(){return 0;}
int ncclReduceScatter(){return 0;} int ncclBroadcast(){return 0;}
int ncclReduce(){return 0;} int ncclSend(){return 0;} int ncclRecv(){return 0;}
''')
    backend = tmp_path / 'fake.so'
    subprocess.run(['cc', '-shared', '-fPIC', str(source), '-Wl,-soname,libnccl.so.2', '-o', str(backend)], check=True)
    env['LD_PRELOAD'] += ':' + str(backend)
    return tmp_path, {**os.environ, **env, 'WORLD_SIZE': '4'}


def run(meter, body, rank=0, extra=None):
    path, env = meter
    script = '''
import ctypes
from greedylore_autoresearch_grader.communication_meter import begin,end,checkpoint
lib=ctypes.CDLL(None)
p=ctypes.c_void_p()
n=ctypes.c_size_t(10)
begin('quality',0)
''' + body
    result = subprocess.run([sys.executable, '-c', script],
                            env={**env, 'RANK': str(rank), **(extra or {})}, capture_output=True, text=True)
    records = path / 'records' / f'rank-{rank}.jsonl'
    return result, [json.loads(line) for line in records.read_text().splitlines()] if records.exists() else []


def test_actual_collectives_operation_aware_and_rank_summed(meter):
    # ten float32 elements = 40 bytes. AR60 + AG120 + RS120 + Send40;
    # broadcast root120 and Reduce nonroot40. Recv contributes zero.
    sums = []
    for rank in range(4):
        result, records = run(meter, '''
lib.ncclAllReduce(p,p,n,7,0,p,p)
lib.ncclAllGather(p,p,n,7,p,p)
lib.ncclReduceScatter(p,p,n,7,0,p,p)
lib.ncclBroadcast(p,p,n,7,0,p,p)
lib.ncclReduce(p,p,n,7,0,0,p,p)
lib.ncclSend(p,n,7,1,p,p)
lib.ncclRecv(p,n,7,1,p,p)
end(10)
''', rank)
        assert result.returncode == 0, result.stderr
        assert records[0]['valid']
        assert records[0]['collective_calls'] == 7
        assert records[0]['sent_bytes'] == (460 if rank == 0 else 380)
        assert records[0]['metadata']['measurement_id'] == 'contract:workload'
        sums.append(records[0]['sent_bytes'])
    assert sum(sums) == 1600


def test_checkpoint_segments_do_not_double_count(meter):
    result, rows = run(meter, '''
lib.ncclAllReduce(p,p,n,7,0,p,p)
checkpoint(5)
lib.ncclAllGather(p,p,n,7,p,p)
end(10)
''')
    assert result.returncode == 0, result.stderr
    assert [row['sent_bytes'] for row in rows] == [60, 120]
    assert [(row['metadata']['start_step'], row['metadata']['end_step']) for row in rows] == [(0, 5), (5, 10)]


@pytest.mark.parametrize('body,extra', [
    ('lib.ncclAllReduce(p,p,n,99,0,p,p)\nend(1)', {}),
    ('lib.ncclAllReduce(p,p,n,7,0,p,p)\nend(1)', {'FAKE_CAPTURE': '1'}),
    ('lib.ncclAllToAll(p,p,n,7,p,p)\nend(1)', {}),
])
def test_unsupported_measurement_fails_closed(meter, body, extra):
    result, records = run(meter, body, extra=extra)
    assert result.returncode != 0
    assert records and records[-1]['valid'] is False


def test_missing_preload_fails_closed(meter):
    path, env = meter
    result = subprocess.run([sys.executable, '-c',
        "from greedylore_autoresearch_grader.communication_meter import begin; begin('quality')"],
        env={**env, 'LD_PRELOAD': '', 'RANK': '0'}, capture_output=True, text=True)
    assert result.returncode != 0
    assert 'not preloaded' in result.stderr


@pytest.mark.parametrize('world_size,dtype,width', [(1, 6, 2), (2, 0, 1), (3, 8, 8), (8, 9, 2)])
def test_world_sizes_dtypes_and_fractional_per_rank_volume(meter, world_size, dtype, width):
    result, records = run(meter, f"lib.ncclAllReduce(p,p,n,{dtype},0,p,p)\nend(1)",
        extra={'WORLD_SIZE': str(world_size), 'CORAL_COMMUNICATION_WORLD_SIZE': str(world_size)})
    assert result.returncode == 0, result.stderr
    assert records[0]['sent_bytes'] == pytest.approx(2 * (world_size - 1) / world_size * 10 * width)


def test_locally_loaded_backend_symbols_are_resolved(meter):
    path, env = meter
    cuda = path / 'cuda.so'
    subprocess.run(['cc', '-shared', '-fPIC', str(path / 'fake.c'),
                    '-Wl,-soname,libcudart.so.12', '-o', str(cuda)], check=True)
    body = f"""
nccl=ctypes.CDLL({str(path / 'fake.so')!r}, mode=ctypes.RTLD_LOCAL)
cuda=ctypes.CDLL({str(cuda)!r}, mode=ctypes.RTLD_LOCAL)
lib.ncclAllReduce(p,p,n,7,0,p,p)
end(1)
"""
    result, records = run(meter, body, extra={'LD_PRELOAD': env['CORAL_COMMUNICATION_LIBRARY']})
    assert result.returncode == 0, result.stderr
    assert records[0]['sent_bytes'] == 60


def test_cached_local_symbols_survive_release_of_original_handles(meter):
    path, env = meter
    cuda = path / 'cuda.so'
    subprocess.run(['cc', '-shared', '-fPIC', str(path / 'fake.c'),
                    '-Wl,-soname,libcudart.so.12', '-o', str(cuda)], check=True)
    body = f"""
from _ctypes import dlclose
from concurrent.futures import ThreadPoolExecutor

nccl = ctypes.CDLL({str(path / 'fake.so')!r}, mode=ctypes.RTLD_LOCAL)
cuda = ctypes.CDLL({str(cuda)!r}, mode=ctypes.RTLD_LOCAL)

def all_reduce(_):
    return lib.ncclAllReduce(p, p, n, 7, 0, p, p)

with ThreadPoolExecutor(max_workers=8) as workers:
    assert list(workers.map(all_reduce, range(32))) == [0] * 32
dlclose(nccl._handle)
dlclose(cuda._handle)
assert all_reduce(None) == 0
end(1)
"""
    result, records = run(meter, body, extra={'LD_PRELOAD': env['CORAL_COMMUNICATION_LIBRARY']})
    assert result.returncode == 0, result.stderr
    assert records[0]['collective_calls'] == 33
    assert records[0]['sent_bytes'] == 1980


def test_cached_capture_query_still_detects_capture_on_later_call(meter):
    result, records = run(meter, """
import os
lib.ncclAllReduce(p,p,n,7,0,p,p)
os.environ['FAKE_CAPTURE'] = '1'
lib.ncclAllReduce(p,p,n,7,0,p,p)
end(1)
""")
    assert result.returncode != 0
    assert records[0]['valid'] is False
    assert records[0]['collective_calls'] == 1


def test_cached_comm_queries_still_validate_size_on_later_call(meter):
    result, records = run(meter, """
import os
lib.ncclAllReduce(p,p,n,7,0,p,p)
os.environ['FAKE_COMM_SIZE'] = '5'
lib.ncclAllReduce(p,p,n,7,0,p,p)
end(1)
""")
    assert result.returncode != 0
    assert records[0]['valid'] is False
    assert records[0]['collective_calls'] == 1


def test_missing_backend_symbol_cannot_pass_as_zero(meter):
    _, env = meter
    result, records = run(meter, 'lib.ncclAllReduce(p,p,n,7,0,p,p)\nend(1)',
                          extra={'LD_PRELOAD': env['CORAL_COMMUNICATION_LIBRARY']})
    assert result.returncode != 0
    assert records[0]['valid'] is False


def test_first_hit_excludes_validation_collectives_with_native_preload(meter):
    from greedylore_autoresearch_grader.communication import collect_first_hit

    path, _ = meter
    for rank in range(4):
        result, _ = run(meter, '''
from greedylore_autoresearch_grader.communication_meter import record_validation
lib.ncclAllReduce(p,p,n,7,0,p,p)
end(1)
lib.ncclAllGather(p,p,n,7,p,p)
record_validation(1, 4.0)
begin('quality',1)
lib.ncclAllReduce(p,p,n,7,0,p,p)
lib.ncclAllReduce(p,p,n,7,0,p,p)
end(4)
lib.ncclAllGather(p,p,n,7,p,p)
record_validation(4, 3.0)
''', rank=rank, extra={'CORAL_COMMUNICATION_POLICY_HASH': 'policy'})
        assert result.returncode == 0, result.stderr
    result = collect_first_hit(path / 'records', contract_hash='contract', workload='workload',
        start_step=0, end_step=4, world_size=4, policy_hash='policy', target_loss=3.5,
        validation_steps=[1, 4])
    assert result['first_hit'] == {'step': 4, 'loss': 3.0, 'modeled_bytes': 720}
    assert result['end_validation_loss'] == 3.0
