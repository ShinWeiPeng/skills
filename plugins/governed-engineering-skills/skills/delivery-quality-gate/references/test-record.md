# Test record and delivery data

`scripts/make_test_report.py` makes the HTML test report from two files. Tests write the first one while they run. You write the second one at delivery. Both are UTF-8 and go in the project's report folder.

```bash
python scripts/make_test_report.py --record reports/record.jsonl --delivery reports/delivery.json --out reports/SPEC-0001
```

The program needs Python 3.11 or newer and nothing else. It writes `index.html` in the `--out` folder, plus detail pages for long records, and prints the short report for the chat reply. When a file is incomplete it says what is missing, makes no report, and removes the earlier report from that folder. It never replaces a page that it did not make.

## The test record

One JSON object per line, so tests in any language can write it.

```jsonl
{"type":"test","id":"low-water","feature":"Start pump","name":"START with an empty tank","purpose":"The pump must not run dry.","method":"Set the water level to 8 %, then send START 50.","change":true}
{"type":"step","test":"low-water","time_ms":100,"kind":"sent","text":"START 50"}
{"type":"step","test":"low-water","time_ms":110,"kind":"event","channel":"UART","text":"0003(reason=2)","level":"Warning","meaning":"Command rejected: water level below 10 %"}
{"type":"step","test":"low-water","time_ms":110,"kind":"log","text":"START 50 rejected, water level 8% is below 10%; refill the tank","level":"Warning"}
{"type":"step","test":"low-water","time_ms":112,"kind":"reply","text":"NG"}
{"type":"check","test":"low-water","item":"Reply","expected":"NG","actual":"NG"}
{"type":"check","test":"low-water","item":"Events","kind":"event","channel":"UART","expected":["Warning: 0003(reason=2)"]}
{"type":"check","test":"low-water","item":"Log","kind":"log","expected":["Warning: START 50 rejected, water level 8% is below 10%; refill the tank"]}
{"type":"test","id":"level","feature":"Read water level","name":"LEVEL? answers the level","purpose":"Record how the command works today.","method":"Set the water level to 40 %, then send LEVEL?.","change":false}
{"type":"step","test":"level","time_ms":100,"kind":"sent","text":"LEVEL?"}
{"type":"step","test":"level","time_ms":104,"kind":"reply","text":"LEVEL 40"}
{"type":"check","test":"level","item":"Reply","expected":"LEVEL 40","actual":"LEVEL 40"}
{"type":"step","test":"level","time_ms":104,"kind":"reply","text":"Answer time 4 ms"}
{"type":"check","test":"level","item":"Answer time","min":0,"max":20,"unit":"ms","actual":4}
{"type":"end"}
```

- **test**: one test. `change` is true when it tests a feature that this delivery adds or edits, also when the test itself existed before.
- **step**: one thing that happened, in order. `kind` is `sent`, `reply`, `event` or `log`. A value the test reads back, such as a hardware output, or measures itself, such as an answer time, is a `reply`; an input the test sets, such as a sensor reading, is `sent`. An event and a log line have a `level`; an event also has a `meaning`, taken from the project's event definition table. `channel` is optional and keeps two outputs apart. Leave a time that the log line prints itself, and spaces at the end, out of `text`. An old line that has no level gets the level `none`.
- **check**: one comparison. Each `item` name is used once per test. A log or event check covers every line of the whole test.
  - Events or log: give `kind` and the `expected` lines as `<level>: <text>`. The program takes the actual lines from the steps and compares every line, the order and the number of lines. `<20..25>` in an expected line stands for a number in that range, written without a thousands separator. `[]` means that nothing is expected. Use the same `channel` as the steps, and `[]` for a channel that must stay silent.
  - One value: give `expected` and `actual`, as text, a number, or true or false. The actual value must appear in a recorded reply, event or log line of the same test, so first record what the test read, for example `Exit code 0` or the content of a file. A number or true or false may stand anywhere in that text. A text must be the whole reply, or whole lines of it: for the reply `Heater output off`, `off` alone is not enough. So put a name such as `report.csv` in `item`, not in front of the content. Put spaces between the numbers of a list, because `100,200` is read as one number.
  - A measured value: give `min`, `max`, `actual` and `unit`.
- **end**: the last line, written after every test finished, also when some checks failed. Without it the run was interrupted.

The program decides what passed. A test passes when every check matches, every actual value was received, and no event or log line of the change is left without a check. In a test of another feature, a line needs a check only when its level is not Info, Debug or Notice. At least one test must have `change` set to true, or the report says that the delivery is not complete.

To show the change before and after, keep the record of the tests that you added before the change, and pass it with `--before`. A check that did not exist then is shown as such.

Write names, purposes and methods in the language the user reads. Keep each `text` short: for a large value, record its size or its first part. Record every log line as `log`, also when the test reads it from the real screen, a file or a command.

## The delivery data

```json
{
  "title": "Refuse START when the tank is empty",
  "version": "Pump controller, commit 1234567",
  "date": "2026-01-31",
  "spec": "SPEC-0001",
  "change_summary": "START is refused when the water level is below 10 %.",
  "scope": "key features",
  "tests_not_run": ["test_settings"],
  "answers": [["Existing warnings", "Clean only the changed files"], ["Hardware", "Not available now"]],
  "features": [
    {"name": "Start pump", "simulated": true},
    {"name": "Read water level", "simulated": true},
    {"name": "Firmware update", "status": "not checked", "note": "No test; the user chose not to add one."}
  ],
  "changed_tests": ["START at 9 %: accepted before, refused now"],
  "checks": [
    {"name": "Functional tests", "command": "make test", "result": "PASS"},
    {"name": "Lint", "command": "make lint", "result": "PASS"},
    {"name": "Typecheck", "command": "make typecheck", "result": "PASS"},
    {"name": "Format", "command": "make format", "result": "PASS"}
  ],
  "device": [
    {"id": "AC-008", "item": "START with a real tank below 10 %", "result": "not run"}
  ],
  "terms": [["NG", "The controller refused the command"]],
  "environment": [["Test computer", "Linux, gcc 13"], ["Simulated", "UART, water level, clock"]],
  "limits": ["The pump motor is simulated."],
  "rerun": ["make test"]
}
```

- `scope`: `all`, `key features` or `by dependency`, as written in the change's SPEC.
- `tests_not_run`: the names of the existing tests outside the scope; empty when the scope is `all`.
- `changed_tests`: every existing behaviour that this change alters on purpose, before and now.
- `answers`: the user's answers to the two delivery questions, or why a question was skipped.
- `features`: every feature of the project, also those outside the scope. One with no test in the record needs a `note` and a `status`: `not checked` (chosen, but the user added no test), `cannot be tested`, or `not selected` (outside the scope). One that is only partly tested has the `status` `partly tested`, and its `note` says which part has a test. `simulated` means that it was tested only with fake hardware or a fake service.
- `checks`: all four, and any others, each with its own name, the command that ran, `PASS`, `FAIL` or `BLOCKED`, and a `note` when it is not `PASS`.
- `rerun`: the commands that repeat the tests and the checks, run in the project folder. Say in `environment` which tools they need.
- `terms`: words and codes that a reader outside the project does not know.
- `device`: every acceptance row marked `實機`, with `PASS`, `FAIL`, `BLOCKED` or `not run`. Its `note` says what was seen on the device, including Warning and Error lines nobody expected, or why it could not run. While one is open, the report says that the delivery is not complete yet.
