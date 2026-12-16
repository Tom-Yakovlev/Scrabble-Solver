
from PySide6.QtCore import QThread, Signal
from threading import Event

from src.core.solver import ScrabbleSolver
from src.core.scoring import calculate_score


class SearchWorker(QThread):
    """Runs a Scrabble search in a separate thread."""

    batch_ready = Signal(list)
    search_completed = Signal(list)
    search_cancelled = Signal()
    search_failed = Signal(str)

    def __init__(
        self,
        solver: ScrabbleSolver,
        search_arguments: dict,
        sort_by: str,
        batch_size: int = 100,
    ):
        super().__init__()

        self._solver = solver
        self._search_arguments = search_arguments
        self._sort_by = sort_by
        self._batch_size = batch_size
        self._cancel_event = Event()

    def cancel(self):
        """Request that the current search stop."""

        self._cancel_event.set()

    def run(self):
        """Execute the search and emit matching words in batches."""

        try:
            results = []
            batch = []

            for word in self._solver.iter_matching_words(
                **self._search_arguments,
                should_cancel=self._cancel_event.is_set,
            ):
                if self._cancel_event.is_set():
                    self.search_cancelled.emit()
                    return

                results.append(word)
                batch.append(word)

                if len(batch) >= self._batch_size:
                    self.batch_ready.emit(batch)
                    batch = []

            if self._cancel_event.is_set():
                self.search_cancelled.emit()
                return

            if batch:
                self.batch_ready.emit(batch)

            if self._sort_by == "length":
                results.sort(
                    key=lambda word: (-len(word), word)
                )

            elif self._sort_by == "score":
                results.sort(
                    key=lambda word: (
                        -calculate_score(word),
                        -len(word),
                        word,
                    )
                )

            self.search_completed.emit(results)

        except Exception as error:
            self.search_failed.emit(str(error))
