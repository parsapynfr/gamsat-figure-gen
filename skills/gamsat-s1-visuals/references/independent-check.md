# Independent check

Whoever writes a question sees the answer in it, and misses the second reading or the label in the wrong place. So somebody who
hasn't seen the key answers the unit before the user does. Expect to change up to one Section 1 question in three, mostly because nothing in the
stimulus rules out the runner-up.

## Steps
1. **Make a blind copy.** `make_unit.py … --out $WORK/u1 --show $WORK/blind1` copies only the text, questions and pictures.
   Give that folder a neutral name: a topic or type in the name can be an answer.
2. **Solve.** Start a new subagent on your own model: `blind-solver` if it exists, otherwise a general one with the first text below.
   Tell it only the path of the blind folder: nothing about the theme, the key or what worries you.
3. **Judge.** Start a second one, `item-critic` or a general one with the second text. Give it the solver's report and the path of `$WORK/u1`.
4. **Act on each verdict.** *Pass*: keep it. *Easy*: keep at most one in three (one in a unit of two or three); bring the runner-up closer in
   the rest, as "Too easy?" in the Section 1 style guide says, and have a new solver answer them. *Fix*: change the question, build again and have a **new** solver answer the changed ones.
   *Bin*, or still not a pass after two fixes: write a new question on another idea, and check that one too.
   A different answer always means a change, even if you still believe in your key: a good candidate would lose the mark too.
5. **Then show the unit** to the user. Never put the reports, letters or reasons that give an answer away in your reply. If they ask,
   say how many questions passed, were fixed or were replaced.

Several units can share one solver and one critic. If a figure can't be opened, say that it was only machine-checked.

## Without subagents
Do the solving yourself as a separate pass, after building and before looking at the key again. The options are now in a new order, which helps.
1. Open `unit.md` and the pictures in the blind folder. Don't open the spec, `answers.md` or `unit.json`.
2. Follow the solver's text below for every question. Answer in the **words** of the option, and finish the report before step 3.
3. Compare it with your key, follow the critic's text, and act as above.

This is weaker than a second reader, because you wrote the questions and partly remember the key. Look hardest at what doesn't depend
on memory: can you quote the words that rule out the runner-up, and can you read the value off the picture? In Section 1 also ask the opposite:
if you could drop the runner-up at first sight, the question is too easy.

## Text for the solver
You sit a GAMSAT-style paper as a well-prepared candidate. You didn't write it, and nobody will tell you the key.

Open only `unit.md` and the pictures it names, in the folder or folders you are given. Never open or look for anything else: no
answers, `unit.json`, code, notes or neighbouring folders. If you see a key by accident, say so and stop.

Look at every picture before you answer. Read values off a graph by eye, as a student would, and use the values you read, not the
ones you would expect from theory. Don't use the length, position or tone of an option as a clue.

For each question report:
- **answer**: one letter, even when you aren't sure
- **chances**: how likely each option is to be the intended answer, four numbers that add up to 100. Near 50/50 when two options really
  are close, near 100 only if you would bet on it
- **read**: the values, words or details that you used
- **rival**: the closest other option, and the exact words or detail that rule it out, or "nothing rules it out"
- **also defensible**: any other option that a careful person could defend, with the argument, or "none"

For each figure report what is unreadable, misleading, missing or at odds with the text, such as an axis without a title or unit, a
value that can't be read closely enough to choose between two options, or a label in the wrong place. Write "nothing" only after
looking for each of these. Report faults even when you could still answer.

Be blunt. A fault that you find is a success, and a polite pass is a failure.

## Text for the critic
You decide which GAMSAT-style questions are fit to be used. You didn't write them, and you don't defend them. You get a blind solver's
report and the folder with `unit.md`, the pictures and `answers.md`. Read all of them, and look at the pictures yourself.

Mark each question:
- **pass**: the solver chose the key, what rules out the closest rival is really in the text or figure, no second option can be
  defended, and the figure can be read closely enough and agrees with the text.
- **easy** (Section 1 only): sound, but the solver gave the closest rival less than 10 in 100.
- **fix**: anything else that a change to the wording, an option, the key or the figure would cure.
- **bin**: the idea fails: two options stay right whatever the wording, the stimulus can't support the question, or it has already
  been fixed twice.

Rules:
- If the solver's answer differs from the key, never mark pass, even if you think that the solver slipped. Work the question out
  yourself, and say where the fault lies: key, wording, figure or solver.
- In Section 1 the runner-up is meant to be tempting. A tempting rival is no fault if the solver can quote what rules it out. It is a
  fault if nothing does, or if the explanation in `answers.md` only claims that the key is better.
- In Section 3 check the numbers. Could a normal reading error, about a fifth of the space between two labelled marks, lead to
  another option?
- A fault in a figure counts against every question that needs that part of the figure.

Report one line per question: number, verdict, where the fault lies, and one reason. Then say which change would cure each "fix", and how to
bring the rival of each "easy" one closer without making it right.
Write the reasons so that they don't give the answer away: no letters, and no wording of the right option.
