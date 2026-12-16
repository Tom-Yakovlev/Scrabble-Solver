
from src.core.dictionary import Dictionary
from src.core.solver import ScrabbleSolver
from src.gui.search_worker import SearchWorker


def create_worker(tmp_path, words, sort_by="length", batch_size=2):
    """Create a search worker with a temporary dictionary."""

    dictionary_file = tmp_path / "test_dictionary.txt"
    dictionary_file.write_text("\n".join(words))

    dictionary = Dictionary(dictionary_file)
    solver = ScrabbleSolver(dictionary)

    search_arguments = {
        "letters": "CATE",
    }

    return SearchWorker(
        solver=solver,
        search_arguments=search_arguments,
        sort_by=sort_by,
        batch_size=batch_size,
    )


def test_worker_emits_completed_results(qtbot, tmp_path):
    worker = create_worker(
        tmp_path,
        ["AT", "TA", "ATE", "EAT", "TEA", "CAT"],
    )

    with qtbot.waitSignal(worker.search_completed, timeout=5000) as blocker:
        worker.start()

    assert blocker.args[0] == [
        "ATE", "CAT", "EAT", "TEA", "AT", "TA"
    ]


def test_worker_emits_results_in_batches(qtbot, tmp_path):
    worker = create_worker(
        tmp_path,
        ["AT", "TA", "ATE", "EAT", "TEA", "CAT"],
        batch_size=2,
    )

    batches = []
    worker.batch_ready.connect(batches.append)

    with qtbot.waitSignal(worker.search_completed, timeout=5000):
        worker.start()

    assert batches == [
        ["AT", "TA"],
        ["ATE", "CAT"],
        ["EAT", "TEA"],
    ]


def test_worker_respects_score_sorting(qtbot, tmp_path):
    worker = create_worker(
        tmp_path,
        ["AT", "TA", "ATE", "EAT", "TEA", "CAT"],
        sort_by="score",
    )

    with qtbot.waitSignal(worker.search_completed, timeout=5000) as blocker:
        worker.start()

    assert blocker.args[0] == [
        "CAT", "ATE", "EAT", "TEA", "AT", "TA"
    ]


def test_worker_emits_cancelled_signal(qtbot, tmp_path):
    worker = create_worker(
        tmp_path,
        ["AT", "TA", "ATE", "EAT", "TEA", "CAT"],
    )

    worker.cancel()

    with qtbot.waitSignal(worker.search_cancelled, timeout=5000):
        worker.start()

    assert not worker.isRunning()
