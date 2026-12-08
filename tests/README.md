# Tests

From the project folder, with `godot` pointing at the Godot console executable:

```
godot --headless --import
godot --headless --script res://tests/run_tests.gd
```

Add `-- test_farm test_town` to run only those files.

The exit code is 0 when everything passes. A test fails on a failed check or on any engine or script error.

Add a `test_*.gd` file that extends `res://tests/test_case.gd`; every `test_*` method in it runs.
