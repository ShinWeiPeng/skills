# Log and events

A log and an event have different readers. Never use one to replace the other.

| | Log | Event |
|---|---|---|
| Reader | a person | another system or program |
| Needed | always, for every feature this change adds or edits | only when the product already has an event mechanism; never add one for testing |
| Content | text only, no codes | a fixed code with parameters |

Features this change does not touch keep the log they have. When this change edits a feature, its failures get a log line too, also those that today end in a crash or in silence.

## Levels

Both use the same three levels. Keep any extra level the project already has, such as Debug.

- **Info**: something normal happened; nothing to do.
- **Warning**: something abnormal happened, but the product continues or recovers by itself, such as a rejected command; needs attention.
- **Error**: a function failed; needs handling.

When one thing is both logged and sent as an event, both have the same level.

## The log module

The log is one module of its own (for example `log.c` and `log.h`). It owns the level, line format, time and output. Other code only calls it and never writes to the output directly. When the project already has a log module, use it and never add a second one. It counts whatever its name and wherever it sends the lines, such as Ethernet, a serial port or a file. When the project has none, create it in the first change that adds or edits a feature.

A project that only calls `printf` or `print` has no log module, so create one. The new module writes to the same place as before, so there is no output to choose. The lines this change adds or edits go through the module; lines of features this change does not touch stay as they are.

Results the program shows its user are not log, such as the answer a command prints. A feature that only reads the log writes no log line of its own. A log failure never stops the product.

Discuss the module in the change's SPEC when the project gets its first one, and again only when its interface, line format or output changes. First look up the project's facts: Flash, RAM and CPU left, and every output it has. The output depends on the project. It can be a serial port, a debug port, Flash, a file or anything else, and it can be shared with another feature. Then make one complete proposal, with at least three options for the output only, and none when the project already writes its log somewhere:

- the functions other code calls, and how a test receives the lines;
- one example line, with its format and language;
- where the time comes from;
- the output, and the estimated Flash and RAM use;
- what happens when the log is full, when power is lost and when it cannot be written;
- when the output is shared: how the log and the existing data are told apart, and whether the existing communication is affected. A test proves the existing communication still works.

When there is no output, when using it would break something, or when there is not enough room, tell the user and let the user decide. Never skip the log on your own.

## An existing log module

Keep its functions, output and line format.

- Use its own level names, and map Info, Warning and Error as defined above to the nearest ones, also when the old line had another level: a rejected command is a Warning. Before you choose a level, look up which levels are filtered out for this part of the code, and which levels stop or restart the product. A new line that is filtered out does not count as a log. An old line this change does not edit stays as it is, filtered or not.
- When the output does not show the level, do not add it. In a test, take the level from the call to the log module.
- When its lines are a function name with values, a new or edited line keeps the same function and the same order of text, field names and values. Write the text so that a person understands it, and replace an error code with its cause. Check the module's length limit first, so that no text is cut off.

Before: `MOT_Move[err,axis,pos] 23 3 120000`

After: `Motor stopped, over upper limit; move it back by hand [motor,position,limit] 3 120000 100000`

## Log lines

- One line says one thing: what happened, the key values with units, and the result.
- A failure says the cause, the effect and what to do. Name the action: `close the program that has the file open`, not `check the file`.
- When a result could look wrong to the reader, the line says why, such as a heater that stays off after the sensor is back.
- A condition that repeats is logged when it starts, in a periodic summary, and when it ends.
- When a condition switches back and forth quickly, such as a loose cable, treat it as one ongoing condition: log the first time, then a periodic summary with the count, and the end only after it has been stable for a set time. This covers every line that repeats with the condition, such as a heater switching on and off. Write both times in the SPEC.
- A command or an input is not a repeating condition: each one gets its line. When one run can produce very many lines, list the first ones and end with the total.
- Follow the project's existing language and format. Lines written with `printf` or `print` count as existing. A project with no log yet uses the language the user chooses in the proposal.
- Never write to the output inside an interrupt or a high-rate loop.

Good: `Warning: Save rejected, needs MANUAL mode; old settings kept`

Bad: `ERR 0x15`, `save fail`, `here 3`

The change's SPEC lists every log line it adds or edits: when it is written, its level and its exact text, with `<...>` for values that change. The user confirms the list together with the SPEC. The list is also what the tests expect.

## Events

Each event has a code that is never reused for another meaning, a level, a meaning, parameters with units, and when it is sent. Keep them all in the project's one event definition table and update it in the same change.

## Evidence in tests

Swap the log module's output for a recorder to receive the log in a test. When the log is stored and read later, read it back the way the user does, and still record each line as a log line. When an event carries no level, take it from the event definition table.

- The project has events: check the events by code, level, parameters and order, and also check the new and edited log lines.
- The project has no events: check the log by whole line (level, text and values), order and number of lines. One line too many or too few is a failure.
- A feature this change does not touch, with neither: check the reply or a value read back.

Compare the time only in tests about time. Compare a measured value that changes every run against an allowed range, also inside a line. When this change edits a log text on purpose, change the test's expected line first.
