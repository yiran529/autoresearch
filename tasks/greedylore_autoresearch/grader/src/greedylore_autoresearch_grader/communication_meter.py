"""Host-owned NCCL accounting injection and explicit training phase boundaries.

Supported: ordinary NCCL 2.20 calls, including C++ DDP and auxiliary collectives.
Not a physical-link meter or a security boundary against hostile native code.
CUDA graph capture is rejected; other transports are outside this meter's scope.
"""
from __future__ import annotations

import ctypes
import hashlib
import json
import math
import os
import subprocess
import tempfile
from pathlib import Path

ACCOUNTING_VERSION = 'collective-ring-bytes-v1'
_current: tuple[str, int] | None = None
_last_completed: tuple[str, int] | None = None


def prepare_environment(directory, measurement_id, world_size, *, build_directory=None, policy_hash=None):
    """Compile the small interposer once and return environment additions."""
    if not isinstance(measurement_id, str) or not measurement_id:
        raise ValueError('communication measurement requires an identity')
    if type(world_size) is not int or world_size < 1:
        raise ValueError('invalid communication world size')
    if policy_hash is not None and (not isinstance(policy_hash, str) or not policy_hash):
        raise ValueError('invalid communication policy identity')
    source = Path(__file__).with_suffix('.c')
    digest = hashlib.sha256(source.read_bytes()).hexdigest()[:20]
    cache = Path(build_directory or Path(tempfile.gettempdir()) / f'coral-communication-{os.getuid()}')
    cache.mkdir(parents=True, exist_ok=True, mode=0o700)
    library = cache / f'meter-{digest}.so'
    if not library.exists():
        fd, temporary = tempfile.mkstemp(suffix='.so', dir=cache)
        os.close(fd)
        try:
            subprocess.run(['cc', '-shared', '-fPIC', '-O2', '-pthread', str(source), '-ldl', '-o', temporary],
                           check=True, capture_output=True, text=True)
            os.replace(temporary, library)
        finally:
            Path(temporary).unlink(missing_ok=True)
    target = Path(directory).resolve()
    target.mkdir(parents=True, exist_ok=True)
    return {
        'CORAL_COMMUNICATION_DIR': str(target),
        'CORAL_COMMUNICATION_ID': measurement_id,
        'CORAL_COMMUNICATION_WORLD_SIZE': str(world_size),
        'CORAL_COMMUNICATION_LIBRARY': str(library),
        **({'CORAL_COMMUNICATION_POLICY_HASH': policy_hash} if policy_hash is not None else {}),
        'LD_PRELOAD': ':'.join(filter(None, (str(library), os.environ.get('LD_PRELOAD')))),
        'PYTHONPATH': os.pathsep.join(filter(None, (str(source.parents[1]), os.environ.get('PYTHONPATH')))),
    }


def _library():
    # Use already preloaded symbols, rather than loading a second, ineffective meter.
    library = ctypes.CDLL(None)
    try:
        library.coral_comm_begin.restype = ctypes.c_int
        library.coral_comm_end.argtypes = [ctypes.c_char_p, ctypes.c_char_p]
        library.coral_comm_end.restype = ctypes.c_int
    except AttributeError as exc:
        raise RuntimeError('communication interposer was not preloaded') from exc
    return library


def begin(phase, start_step=0):
    global _current
    if not os.environ.get('CORAL_COMMUNICATION_DIR'):
        return
    if _current is not None or not isinstance(phase, str) or not phase or type(start_step) is not int or start_step < 0:
        raise ValueError('invalid communication phase start')
    if _library().coral_comm_begin():
        raise RuntimeError('communication accounting is invalid')
    _current = (phase, start_step)


def end(end_step):
    global _current, _last_completed
    if not os.environ.get('CORAL_COMMUNICATION_DIR'):
        return
    if _current is None or type(end_step) is not int or end_step < _current[1]:
        raise ValueError('invalid communication phase end')
    rank = int(os.environ['RANK'])
    world_size = int(os.environ['CORAL_COMMUNICATION_WORLD_SIZE'])
    if not 0 <= rank < world_size or int(os.environ['WORLD_SIZE']) != world_size:
        raise ValueError('communication rank/world size mismatch')
    phase, start = _current
    metadata = {'accounting_version': ACCOUNTING_VERSION,
                'measurement_id': os.environ['CORAL_COMMUNICATION_ID'],
                'rank': rank, 'world_size': world_size, 'phase': phase,
                'start_step': start, 'end_step': end_step}
    policy_hash = os.environ.get('CORAL_COMMUNICATION_POLICY_HASH')
    if policy_hash:
        metadata['policy_hash'] = policy_hash
    path = Path(os.environ['CORAL_COMMUNICATION_DIR']) / f'rank-{rank}.jsonl'
    result = _library().coral_comm_end(os.fsencode(path), json.dumps(metadata).encode())
    _current = None
    if result:
        raise RuntimeError('communication accounting is invalid')
    _last_completed = (phase, end_step)


def record_validation(step, loss):
    """Record the globally reduced loss after closing this training interval."""
    policy_hash = os.environ.get('CORAL_COMMUNICATION_POLICY_HASH')
    if not policy_hash or os.environ.get('RANK') != '0':
        return
    if _current is not None or _last_completed != ('quality', step):
        raise ValueError('quality communication must end at the validation step')
    if type(loss) not in (int, float) or not math.isfinite(loss) or loss <= 0:
        raise ValueError('invalid validation loss for communication evidence')
    directory = Path(os.environ['CORAL_COMMUNICATION_DIR']) / 'validation'
    directory.mkdir(exist_ok=True)
    fd, temporary = tempfile.mkstemp(dir=directory)
    try:
        with os.fdopen(fd, 'w') as stream:
            json.dump({'accounting_version': ACCOUNTING_VERSION,
                       'measurement_id': os.environ['CORAL_COMMUNICATION_ID'],
                       'policy_hash': policy_hash, 'rank': 0, 'phase': 'quality',
                       'world_size': int(os.environ['CORAL_COMMUNICATION_WORLD_SIZE']),
                       'step': step, 'loss': loss}, stream)
        os.replace(temporary, directory / f'step-{step:08d}.json')
    finally:
        Path(temporary).unlink(missing_ok=True)


def checkpoint(end_step):
    """Flush a segment before checkpoint publication, then continue counting."""
    if not os.environ.get('CORAL_COMMUNICATION_DIR'):
        return
    if _current is None:
        raise ValueError('communication phase was not started')
    phase = _current[0]
    end(end_step)
    begin(phase, end_step)
