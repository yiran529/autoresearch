"""Check seed measurement boundaries without importing GPU training dependencies."""
# ruff: noqa: S101
import ast
from pathlib import Path
from types import SimpleNamespace

import pytest

SEED = Path(__file__).resolve().parents[1] / 'seed'


def main_tree(path):
    tree = ast.parse((SEED / path).read_text())
    return next(node for node in tree.body if isinstance(node, ast.FunctionDef) and node.name == 'main')


def calls(tree, name):
    return sorted((node for node in ast.walk(tree) if isinstance(node, ast.Call)
                   and ast.unparse(node.func) == name), key=lambda node: node.lineno)


@pytest.mark.parametrize('path,checkpoint', [
    ('c4/run_llama_pretraining.py', 'save_staged_checkpoint'),
    ('pytorch-cifar/train_ddp.py', 'save_diagnostic'),
])
def test_quality_segments_resume_at_completed_steps_without_duplicate_flush(path, checkpoint):
    main = main_tree(path)
    finish = next(node for node in main.body if isinstance(node, ast.FunctionDef)
                  and node.name == 'finish_communication')
    start = next(node for node in ast.walk(main) if isinstance(node, ast.If)
                 and calls(node, 'communication.begin'))
    # Execute the seed's real boundary functions, leaving all model/data imports out.
    program = ast.parse('''
def exercise(communication):
    communication_active = False
    update_step = 200
''')
    body = program.body[0].body
    body.extend([finish, start])
    body.extend(ast.parse('''
update_step = 400
finish_communication()
finish_communication()
''').body)
    body.append(start)
    body.extend(ast.parse('''
update_step = 600
finish_communication()
''').body)
    events = []
    meter = SimpleNamespace(begin=lambda phase, start_step: events.append(('begin', phase, start_step)),
                            end=lambda end_step: events.append(('end', end_step)))
    namespace = {}
    exec(compile(ast.fix_missing_locations(program), '<seed-boundaries>', 'exec'), namespace)
    namespace['exercise'](meter)
    assert events == [('begin', 'quality', 200), ('end', 400),
                      ('begin', 'quality', 400), ('end', 600)]
    namespace['exercise'](None)  # Legacy execution does not require a host meter.
    checkpoint_function = next(node for node in main.body if isinstance(node, ast.FunctionDef)
                               and node.name == checkpoint)
    assert calls(checkpoint_function, 'finish_communication')[0].lineno < calls(
        checkpoint_function, 'save_final_checkpoint')[0].lineno
    begin = calls(start, 'communication.begin')[0]
    assert begin.lineno < calls(main, 'loss.backward' if 'cifar' in path else 'scaled_loss.backward')[0].lineno
    assert begin.lineno < calls(main, 'optimizer.step')[0].lineno


def test_language_measurement_ends_before_periodic_and_final_evaluation():
    main = main_tree('c4/run_llama_pretraining.py')
    loop = next(node for node in main.body if isinstance(node, ast.While))
    evaluation = next(node for node in loop.body if isinstance(node, ast.If)
                      and calls(node, 'evaluate_model'))
    assert calls(evaluation, 'finish_communication')[0].lineno < calls(evaluation, 'evaluate_model')[0].lineno
    outside_end = [node for node in main.body if isinstance(node, ast.Expr)
                   and calls(node, 'finish_communication')]
    assert outside_end[0].lineno > loop.end_lineno
    assert outside_end[0].lineno < calls(main, 'require_training_budget')[0].lineno


def test_vision_measurement_includes_training_stats_but_excludes_evaluation():
    main = main_tree('pytorch-cifar/train_ddp.py')
    epoch_loop = next(node for node in main.body if isinstance(node, ast.For)
                      and ast.unparse(node.target) == 'epoch')
    reductions = calls(epoch_loop, 'dist.all_reduce')
    end = calls(epoch_loop, 'finish_communication')[0]
    assert ast.unparse(reductions[0].args[0]) == 'stats'
    assert reductions[0].lineno < end.lineno < calls(epoch_loop, 'dist.broadcast')[0].lineno
    assert end.lineno < reductions[1].lineno


def test_timing_counts_only_complete_measured_window():
    main = main_tree('c4/table_v_timing.py')
    loop = next(node for node in main.body if isinstance(node, ast.For)
                and ast.unparse(node.target) == 'step')
    boundary = next(node for node in loop.body if isinstance(node, ast.If)
                    and calls(node, 'communication.begin'))
    begin = calls(boundary, 'communication.begin')[0]
    end = calls(main, 'communication.end')[0]
    assert calls(boundary, 'dist.barrier')[0].lineno < begin.lineno
    assert begin.lineno < calls(loop, 'loss.backward')[0].lineno < calls(loop, 'optimizer.step')[0].lineno
    assert end.lineno > loop.end_lineno
    assert end.lineno < calls(main, 'dist.all_gather_object')[0].lineno
    namespace = {'args': SimpleNamespace(warmup_iterations=400, measured_iterations=600)}
    def evaluate(value):
        return eval(compile(ast.Expression(value), '<window>', 'eval'), namespace)
    assert evaluate(begin.args[0]) == 'timing'
    assert evaluate(begin.keywords[0].value) == 400
    assert evaluate(end.args[0]) == 1000
