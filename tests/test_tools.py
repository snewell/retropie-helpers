class _NoCleanupExecution(RuntimeError):
    pass


def execute_in_place(test, exec_fn, *args, **kwargs):
    def _execute(args, *, needs_cleanup):
        if not needs_cleanup:
            raise _NoCleanupExecution

    with test.assertRaises(_NoCleanupExecution):
        exec_fn(*args, **kwargs, execute_fn=_execute)
