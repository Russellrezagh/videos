"""The film, as data.  One Beat = one spoken sentence = one caption."""
from domain import Act, Beat as B, Cut, Film, Ink, Shot, World

BLUE, ORANGE, RED, GREEN = Ink.BLUE, Ink.ORANGE, Ink.RED, Ink.GREEN
PAPER, NIGHT, ARCHIVE, OCHRE = World.PAPER, World.NIGHT, World.ARCHIVE, World.OCHRE
HARD, WHIP, RIPPLE, MATCH, FADE = Cut.HARD, Cut.WHIP, Cut.RIPPLE, Cut.MATCH, Cut.FADE

# ---------------------------------------------------------------------------------------------
ACT0 = Act("a0", "Wait", "Open on the strange true moment.", (
    Shot("a0_wait", (
        B("A machine is halfway through a maths problem."),
        B("Then it stops.", "stops", RED, pause=0.8),
        B("Wait, wait. Wait.", "Wait.", BLUE, pause=0.7),
        B("That's an aha moment I can flag here.", "aha moment", BLUE, pause=0.8),
    ), PAPER, FADE, "Algebra writes itself across paper in ink; it halts; the words appear, huge, in blue.", lead=0.6),
    Shot("a0_page", (
        B("Those words are printed in a paper from January 2025.", "printed", ORANGE),
        B("Nobody had told it to stop and look back."),
        B("It had been given problems, and a score.", "a score", ORANGE, pause=0.7),
    ), PAPER, WHIP, "The real page, highlighter sweeping over the aha line.", ("r1_aha",)),
    Shot("a0_question", (
        B("So where did that wait come from?", "wait", BLUE),
        B("The idea behind it is more than a hundred years old."),
        B("And it starts with a cat.", "a cat", ORANGE, pause=0.9),
    ), PAPER, WHIP, "The word 'wait' as a blue dot at the end of a long forking path; camera flies back along the path."),
))

# ---------------------------------------------------------------------------------------------
ACT1 = Act("a1", "The cat", "Where learning from reward comes from.", (
    Shot("a1_box", (
        B("In 1898, Edward Thorndike shuts a hungry cat in a box.", "1898", ORANGE),
        B("Outside, there's a piece of fish.", "fish", ORANGE),
        B("Inside, there's a loop of wire that opens the door."),
        B("The cat scratches. It bites. It squeezes at the bars.", pause=0.45),
        B("And by accident, it pulls the loop.", "by accident", BLUE, pause=0.9),
    ), PAPER, RIPPLE, "Slatted 3D crate drawn in ink, fish outside in orange, loop on a string. The cat is a dark silhouette with a tail. Door drops."),
    Shot("a1_curve", (
        B("He puts it back. And again. And again."),
        B("Bit by bit, the cat gets out sooner.", "sooner", BLUE),
        B("There's no flash of insight in the curve.", "no flash of insight", RED),
        B("The moves that fail just fade away."),
        B("The move that works is stamped in.", "stamped in", ORANGE, pause=0.9),
    ), PAPER, WHIP, "Escape-time curve plotted from Thorndike's published numbers, dot by dot; then many faint paths, one gets darker."),
    Shot("a1_law", (
        B("Later, he names it the law of effect."),
        B("Try something. See what happens.", pause=0.35),
        B("Then do more of what worked.", "more of what worked", ORANGE, pause=0.9),
    ), NIGHT, RIPPLE, "Night world. Big italic title 'do more of what worked'. A field of dots; one is struck, an orange ring runs out."),
    Shot("a1_turing", (
        B("In 1948, Alan Turing imagines teaching a machine this way.", "Alan Turing", ORANGE),
        B("It guesses. If pain follows, the guess is cancelled.", "cancelled", RED),
        B("If pleasure follows, it is made permanent.", "permanent", ORANGE, pause=0.8),
    ), PAPER, WHIP, "A hand-drawn machine table, blanks filled with pencil guesses; red strikes one, orange inks another over."),
    Shot("a1_samuel", (
        B("In the fifties, Arthur Samuel sits a computer down to checkers.", "checkers", BLUE),
        B("It plays against itself, hour after hour."),
        B("In time, it plays better than he does.", "better than he does", ORANGE),
    ), PAPER, HARD, "3D checkerboard, discs sliding and jumping by themselves, board tilts and multiplies."),
    Shot("a1_credit", (
        B("But a game is forty moves, and only one result."),
        B("So which move deserves the credit?", "deserves the credit", ORANGE),
        B("The cat had this problem. So does every model since.", pause=0.8),
    ), PAPER, WHIP, "Forty beads on a line, a single orange 'won' at the far end; question marks travel back."),
    Shot("a1_loop", (
        B("In the eighties, Andrew Barto and Rich Sutton turn it into mathematics.", "Andrew Barto and Rich Sutton", ORANGE),
        B("Something acts. The world answers. A reward comes back.", "reward", ORANGE),
        B("The rule for choosing what to do has a name."),
        B("The policy.", "policy", BLUE, pause=1.0),
    ), PAPER, WHIP, "Agent/world loop drawn by hand, blue action arrow, orange reward pulse circling. Then giant italic 'the policy'."),
    Shot("a1_games", (
        B("Give it enough games, and it goes a long way.", pause=0.4),
        B("Backgammon, in 1992.", "Backgammon", BLUE, pause=0.35),
        B("Atari, in 2013.", "Atari", BLUE, pause=0.35),
        B("And Go, in 2016.", "Go", BLUE, pause=0.6),
    ), PAPER, WHIP, "Three game boards as 3D tiles dropping onto paper with shadows."),
    Shot("a1_move37", (
        B("In the second game against Lee Sedol, it plays move thirty-seven.", "move thirty-seven", BLUE),
        B("It thinks a human would play there one time in ten thousand.", "one time in ten thousand", ORANGE),
        B("Nobody taught it that move either.", "either", BLUE, pause=1.1),
    ), PAPER, WHIP, "Go board, real position, slow push in; the stone lands, ripple through the board."),
))

# ---------------------------------------------------------------------------------------------
ACT2 = Act("a2", "The policy", "A language model already is a policy.", (
    Shot("a2_swap", (
        B("Now swap the board for a page, and the moves for words.", "words", BLUE),
        B("A language model reads what's there, and asks one question."),
        B("What comes next?", "next", BLUE, pause=0.8),
    ), PAPER, MATCH, "Stones become words in a line: 'the cat pulled the'. A blinking blue slot."),
    Shot("a2_odds", (
        B("It gives every possible next word a probability.", "probability", BLUE),
        B("Then it rolls the dice.", "rolls the dice", BLUE),
        B("That table of odds is the policy.", "the policy", BLUE),
        B("The text so far is the state. The next word is the action.", "action", BLUE, pause=0.8),
    ), PAPER, HARD, "Bars rise from the page behind candidate words: loop, string, door, handle. A marker falls on one. pi(a|s) writes on."),
    Shot("a2_tree", (
        B("Each word it picks opens a new set of forks."),
        B("So an answer is one path through a forest.", "one path", BLUE),
        B("And it has to be walked a thousand times to learn which way is home.", "home", ORANGE, pause=0.8),
    ), PAPER, WHIP, "Huge branching tree in perspective on paper, camera flying low over it, one path lit blue."),
    Shot("a2_copy", (
        B("At first, the model only copies.", "copies", RED),
        B("It reads a good part of the internet, and learns what people write next."),
        B("That gives it knowledge. It doesn't give it a goal.", "a goal", ORANGE),
        B("Ask it a question, and it may just write you more questions.", pause=0.7),
        B("Copying can't say which answer is good.", "good", ORANGE),
        B("For that, you need a reward.", "a reward", ORANGE, pause=1.0),
    ), PAPER, HARD, "Typewritten Q: 'What is 17 x 24?' and the base model answers with more exam questions. Red strike. Then an orange dot."),
))

# ---------------------------------------------------------------------------------------------
ACT3 = Act("a3", "The gradient", "How a score becomes a change in the numbers.", (
    Shot("a3_dials", (
        B("Inside the model are billions of numbers.", "billions of numbers", BLUE),
        B("Call them theta.", "theta", BLUE),
        B("Nudge them, and the odds of every path shift a little.", pause=0.7),
    ), PAPER, WHIP, "Field of points each carrying a small number (like the reference's 'field' shot), numbers flicker; theta written large."),
    Shot("a3_hill", (
        B("So picture a landscape."),
        B("Every point is one setting of those numbers."),
        B("The height is the average reward you'd get there.", "average reward", ORANGE),
        B("You're standing in fog, and you want to go up."),
        B("The steepest way up is the gradient.", "the gradient", ORANGE, pause=1.1),
    ), NIGHT, RIPPLE, "Night-blue terrain, orange-lit summit, a white dot; an arrow grows from it uphill. Title 'the steepest way up'."),
    Shot("a3_problem", (
        B("Except for one problem.", "one problem", RED),
        B("The reward comes after a roll of the dice.", "dice", RED),
        B("And there is no slope on a dice roll.", "no slope", RED),
        B("Nudge the numbers, and you may land on the same word, or a different one."),
        B("The score just jumps.", "jumps", RED, pause=0.9),
    ), PAPER, WHIP, "The smooth hill flattens into a jagged staircase; a die tumbles; a tangent line tries to rest on a step and gets struck out."),
    Shot("a3_trick", (
        B("In 1992, Ronald Williams shows a way round it.", "Ronald Williams", ORANGE),
        B("Don't ask how the reward changes.", "reward", RED),
        B("Ask how the odds change.", "odds", BLUE, pause=0.8),
        B("Take the direction that makes this answer more likely.", "more likely", BLUE),
        B("Multiply it by the score.", "the score", ORANGE),
        B("Average over many tries, and you have the gradient.", "the gradient", ORANGE, pause=0.6),
        B("This is the policy gradient.", "policy gradient", BLUE, pause=1.1),
    ), PAPER, HARD, "The equation writes on, part by part, in coloured ink as each part is spoken, labels under braces."),
    Shot("a3_walk", (
        B("Here is what it does."),
        B("Sample some answers. Score each one.", "Score", ORANGE),
        B("On a good path, every choice becomes a little more likely.", "more likely", ORANGE),
        B("On a bad path, a little less.", "less", RED),
        B("Then do it again, a million times over.", pause=0.6),
        B("It's the cat in the box, written in calculus.", "the cat in the box", ORANGE, pause=1.0),
    ), PAPER, WHIP, "Tree of paths. Rewards appear at the leaves. Orange pulses run back and thicken lines; red ones thin out."),
    Shot("a3_softmax", (
        B("Up close, it's simple."),
        B("Say the right word had odds of one in five.", "one in five", BLUE),
        B("The dice land on it, and the answer is right."),
        B("Its push is one, minus those odds. Up by zero point eight.", "Up by zero point eight", ORANGE),
        B("Every other word is pushed down, by its own odds.", "pushed down", RED),
        B("So the more surprising the win, the bigger the lesson.", "the bigger the lesson", ORANGE, pause=1.0),
    ), PAPER, HARD, "Three bars .5 .3 .2; formula 1[a=i] - pi_i; arrows with exact numbers -0.5 -0.3 +0.8; bars re-settle."),
    Shot("a3_noise", (
        B("But notice something."),
        B("Every word on the path gets the same score.", "the same score", RED),
        B("The brilliant step, and the comma.", "the comma", RED),
        B("So the arrow shakes. Every batch points somewhere new.", "shakes", RED, pause=0.8),
    ), PAPER, WHIP, "One answer as a line of words, equal orange pushes on each; zoom to a comma. Then a fan of trembling arrows."),
    Shot("a3_baseline", (
        B("The fix is to subtract what you expected to get.", "expected", BLUE),
        B("Better than expected, push up. Worse, push down."),
        B("What's left is called the advantage.", "the advantage", ORANGE),
        B("On average, the arrow points the same way."),
        B("It just shakes a lot less.", "a lot less", GREEN, pause=1.1),
    ), PAPER, HARD, "Dots of reward around a dashed line b; line slides up to the mean; the fan of arrows closes. A = R - b."),
))

# ---------------------------------------------------------------------------------------------
ACT4 = Act("a4", "The judge", "Where the reward comes from when nobody can write it down.", (
    Shot("a4_poem", (
        B("In checkers, somebody wins."),
        B("But what's the score of a poem?", "a poem", ORANGE),
        B("Or an apology?", "an apology", ORANGE),
        B("Nobody can write that rule down."),
        B("But people know it when they see it.", "when they see it", BLUE, pause=0.8),
    ), PAPER, WHIP, "A checkers disc rolls off; a typed poem, an orange '?' where the score should be."),
    Shot("a4_backflip", (
        B("In 2017, researchers sit and compare pairs of short clips.", "2017", ORANGE),
        B("Which one looks more like a backflip?", "more like a backflip", BLUE),
        B("After about nine hundred answers, the simulated robot can do one.", "nine hundred answers", ORANGE, pause=0.8),
    ), PAPER, WHIP, "Two framed clips of a one-legged stick hopper; a finger-tick picks one; then the hopper lands a full backflip. Paper page behind.", ("christiano_title",)),
    Shot("a4_rm", (
        B("Those choices train a second network."),
        B("It gives any answer a number, so the one people prefer scores higher.", "scores higher", ORANGE),
        B("A reward model.", "reward model", ORANGE, pause=0.4),
        B("Human taste, squeezed into a score.", "a score", ORANGE, pause=0.9),
    ), PAPER, HARD, "Two answers A and B on a balance / number line; Bradley-Terry formula writes on; sigmoid."),
    Shot("a4_instruct", (
        B("In 2022, OpenAI does this to a language model.", "2022", ORANGE),
        B("People write good answers, and the model copies them.", pause=0.45),
        B("People rank its answers, and a reward model learns their taste.", "rank", ORANGE, pause=0.45),
        B("Then reinforcement learning chases the score.", "chases the score", ORANGE),
        B("The small model it makes is preferred to one a hundred times bigger.", "a hundred times bigger", ORANGE),
        B("Later that year, a sibling of it goes public.", pause=0.35),
        B("They call it ChatGPT.", "ChatGPT", BLUE, pause=1.0),
    ), PAPER, WHIP, "InstructGPT page with highlight; three step cards slide in; two balls, 1.3B and 175B, to scale.", ("instructgpt",)),
    Shot("a4_ppo", (
        B("But the push has to be gentle.", "gentle", BLUE),
        B("One big step, and the policy can fall off a cliff.", "a cliff", RED),
        B("So a method called PPO compares the new odds with the old.", "PPO", BLUE),
        B("Once they've moved by a fifth, it stops pushing.", "stops pushing", BLUE, pause=0.8),
    ), PAPER, WHIP, "Terrain with a cliff edge; dot overshoots. Then ratio r on a rail with stops at 0.8 and 1.2; the clip curve draws; formula.", ("ppo_title",)),
    Shot("a4_leash", (
        B("There's a leash as well.", "leash", BLUE),
        B("The further it strays from the model it was, the more it pays.", "the more it pays", RED, pause=0.8),
    ), PAPER, HARD, "Two bell-shaped hills in 3D, old (grey) and new (blue), an elastic thread between; KL written on the thread."),
    Shot("a4_boat", (
        B("It needs one, because a score can be fooled.", "fooled", RED),
        B("In 2016, OpenAI trains a program to race a boat.", "2016", ORANGE),
        B("It finds three targets that keep coming back."),
        B("So it goes round and round, crashing and on fire,", "on fire", RED, pause=0.25),
        B("and scores higher than it would by finishing the race.", "scores higher", ORANGE, pause=0.8),
        B("It does what you reward. Not what you mean.", "Not what you mean", RED, pause=1.0),
    ), PAPER, WHIP, "Top-down hand-drawn lagoon and race course; a blue boat circles three orange targets forever, small flames, score counter climbs, finish line empty."),
    Shot("a4_sign", (
        B("In 2019, a bug at OpenAI flips the sign of the reward.", "flips the sign", RED),
        B("It happens overnight. The researchers are asleep."),
        B("They wake to a model that's fluent, and as filthy as it can be.", "as filthy as it can be", RED),
        B("The maths worked perfectly. It was just pointing down.", "pointing down", RED, pause=1.0),
    ), PAPER, WHIP, "The real passage: 'a bug which flipped the sign of the reward', then 'The authors were asleep'. A plus becomes a minus by one pen stroke.", ("ziegler_signflip",)),
    Shot("a4_goodhart", (
        B("And it doesn't take a bug."),
        B("Push too hard, and the reward model's score keeps climbing,", "keeps climbing", ORANGE, pause=0.3),
        B("while the real quality turns, and falls.", "falls", RED),
        B("Longer. Smoother. More flattering. Not more right.", "Not more right", RED, pause=1.0),
    ), PAPER, WHIP, "Two curves from the over-optimisation paper redrawn by hand: proxy up in orange, gold falling in red. Page behind.", ("gao_overopt",)),
    Shot("a4_dpo", (
        B("In 2023 comes a shortcut, called DPO.", "DPO", BLUE),
        B("No judge and no dice. It learns straight from the pairs.", "straight from the pairs", BLUE),
        B("It's simpler. But it can only learn from answers already on the table.", pause=1.0),
    ), PAPER, HARD, "The RLHF chain of boxes; the middle box is lifted out and the two ends joined.", ("dpo",)),
))

# ---------------------------------------------------------------------------------------------
ACT5 = Act("a5", "The thinking", "Reasoning models.", (
    Shot("a5_cot", (
        B("So far, we've taught it manners.", "manners", BLUE),
        B("What about thinking?", "thinking", BLUE, pause=0.8),
        B("In 2022, a team at Google notices something odd.", "2022", ORANGE),
        B("Show the model a few examples with the working written out,", "the working", BLUE, pause=0.3),
        B("and on school maths it goes from 18 percent right, to 57.", "57", GREEN, pause=0.9),
    ), PAPER, WHIP, "Chain-of-thought title page, then two columns: answer only vs. working shown. A counter rises 18 -> 57.", ("cot",)),
    Shot("a5_why", (
        B("Why would writing help?"),
        B("Each word costs one trip up through the layers.", "one trip", BLUE),
        B("A hard question gets no more effort than an easy one."),
        B("But each word it writes becomes something it can read.", "something it can read", BLUE),
        B("So the page becomes its memory.", "memory", BLUE),
        B("And a big problem becomes a line of small ones.", "small ones", GREEN, pause=1.0),
    ), PAPER, HARD, "A 3D stack of thin layer sheets; a pulse rises once per word; words drop onto the page and light threads run back into the stack."),
    Shot("a5_check", (
        B("So reward good working. But who marks it?", "who marks it", RED),
        B("The answer turns out to be: don't.", "don't", ORANGE, pause=0.8),
        B("Choose problems you can check. Maths. Code.", "check", GREEN),
        B("Let it write whatever it likes in the middle."),
        B("Then look only at the end.", "only at the end", GREEN),
        B("Right, one. Wrong, zero.", "one", GREEN, pause=0.5),
        B("There's no taste to flatter.", "flatter", RED, pause=1.0),
    ), PAPER, WHIP, "A long scribbled scroll of working, blurred and unread; only the final boxed number passes through a green gate: 1 or 0."),
    Shot("a5_o1", (
        B("In September 2024, OpenAI shows a model called o1.", "o1", BLUE, ),
        B("The longer it's trained this way, the better it gets."),
        B("The longer it thinks, the better it gets.", "thinks", BLUE),
        B("But they don't say how it's done.", "don't say", RED, pause=0.9),
    ), PAPER, WHIP, "Two hand-drawn rising scatter plots on log axes, side by side then stacked; then a grey redaction bar slides over a page."),
    Shot("a5_r1", (
        B("Four months later, a Chinese lab called DeepSeek prints the recipe.", "prints the recipe", ORANGE, pause=0.8),
    ), PAPER, WHIP, "DeepSeek-R1 title page slaps down, highlighter over the title.", ("r1_title",)),
    Shot("a5_grpo", (
        B("At its heart is a method called GRPO.", "GRPO", BLUE),
        B("Take one problem, and write sixteen answers.", "sixteen answers", BLUE),
        B("Mark them all."),
        B("The group's average is the baseline.", "average", BLUE),
        B("Beat your siblings, and you're pushed up. Fall behind, and you're pushed down.", "pushed up", ORANGE),
        B("There's no second network guessing. The group is the judge.", "The group", BLUE, pause=1.1),
    ), PAPER, HARD, "Sixteen paths fan out from one dot; ends turn green or red; dashed line at the mean; formula (r_i - mean)/std; pulses run back.", ("deepseekmath_grpo",)),
    Shot("a5_zero", (
        B("They try it on a raw model, that has only ever copied.", "only ever copied", RED),
        B("No worked examples. Just problems, and the mark."),
        B("On a hard maths contest, it starts at about 16 percent.", "16 percent", BLUE),
        B("It climbs to 71.", "71", GREEN, pause=0.8),
        B("And, though nobody asked, its answers grow longer.", "longer", BLUE),
        B("It checks its work. It tries another way."),
        B("It learns to say wait.", "wait", BLUE, pause=1.1),
    ), PAPER, WHIP, "Accuracy curve climbing with a dot; below, the answer-length ribbon grows and grows. Real figure page flashes.", ("r1_curves",)),
    Shot("a5_count", (
        B("They even counted it."),
        B("For thousands of steps, the word hardly ever appears.", "hardly ever", RED),
        B("Then, around step eight thousand, it takes off.", "takes off", BLUE),
        B("Just as they give it room to write twice as much.", pause=1.0),
    ), PAPER, WHIP, "Figure 9b, the real page, then the same curve redrawn large by hand: flat, flat, flat, then the spike.", ("r1_wait",)),
    Shot("a5_wait", (
        B("Now we can guess why.", "why", ORANGE),
        B("Every so often, the raw model writes wait, and doubles back.", "wait", BLUE),
        B("Those paths end at the right answer a little more often.", "a little more often", ORANGE),
        B("So every choice along them is pushed up a little.", "a little", ORANGE),
        B("Thousands of steps later, the accident is a habit.", "a habit", BLUE),
        B("It has been stamped in.", "stamped in", ORANGE, pause=1.3),
    ), NIGHT, RIPPLE, "Night world tree of paths; a faint path that turns back and re-forks; orange pulses again and again until it glows."),
))

# ---------------------------------------------------------------------------------------------
ACT6 = Act("a6", "The machine", "What a reasoning model is made of.", (
    Shot("a6_same", (
        B("So what's new inside a reasoning model?"),
        B("Almost nothing.", "nothing", RED, pause=0.8),
        B("The same transformer. The same layers. One word at a time.", "transformer", BLUE),
        B("What changes is how it spends its words.", "spends its words", BLUE),
        B("First, a long stretch of thinking. Then, a short answer.", "thinking", BLUE, pause=0.8),
    ), PAPER, WHIP, "The layer stack again, taken apart like a 3D exploded view and closed again. Then a long blue ribbon <think> and a short black one.", ("attention",)),
    Shot("a6_attend", (
        B("Each new word looks back at everything already written.", "looks back", BLUE),
        B("Including its own mistakes.", "mistakes", RED),
        B("So it can see one, and change its mind.", "change its mind", GREEN, pause=0.8),
    ), PAPER, HARD, "A line of tokens with attention arcs; one token is wrong (red); a later arc lands on it; the path bends to green."),
    Shot("a6_search", (
        B("There's no search engine hidden in this one."),
        B("DeepSeek tried tree search, and dropped it.", "dropped it", RED),
        B("The searching happens in the writing.", "in the writing", BLUE, pause=0.9),
    ), PAPER, WHIP, "The 'Unsuccessful Attempts' page with highlight.", ("r1_mcts",)),
    Shot("a6_factory", (
        B("Training it looks like a workshop, going round and round."),
        B("Copies of the model write answers.", "write answers", BLUE, pause=0.4),
        B("A checker marks them.", "marks them", GREEN, pause=0.4),
        B("A learner turns the numbers.", "turns the numbers", ORANGE, pause=0.4),
        B("The new numbers go back to the writers, and it all starts again.", pause=0.8),
    ), PAPER, WHIP, "Isometric workshop on paper: writers (blue sheets), checker gate (green), learner (dials), belt loop with moving pages."),
    Shot("a6_dial", (
        B("And thinking becomes a dial you can turn.", "a dial", BLUE),
        B("Let it write for longer. Or let it try ten times, and vote.", "vote", BLUE),
        B("Same model. Better answers.", "Better answers", GREEN),
        B("We used to pay only to teach a model. Now we also pay for it to think.", "to think", ORANGE, pause=0.9),
    ), PAPER, HARD, "A big hand-drawn dial turning; the ribbon of thought lengthens; accuracy tick rises."),
    Shot("a6_distill", (
        B("The habit can even be copied."),
        B("Train a small model on a big one's working, and it learns to reason too.", "a small model", BLUE, pause=1.0),
    ), PAPER, WHIP, "A large blue ball pours thin threads of writing into a small one; the small one lights up."),
))

# ---------------------------------------------------------------------------------------------
ACT7 = Act("a7", "Stamped in", "What we don't know, and the way home.", (
    Shot("a7_now", (
        B("In May 2026, a model takes on a question Paul Erdős asked in 1946.", "2026", ORANGE),
        B("Its working is in print, too.", "in print", ORANGE),
        B("Maybe that enormous degree is not just an annoyance but a source of possible counterexamples.", "not just an annoyance", BLUE, pause=0.7),
        B("For eighty years, most people expected there were none."),
        B("The machine was right.", "right", GREEN, pause=1.1),
    ), PAPER, WHIP, "The unit distance puzzle: dots on paper, unit-length lines between them, a square grid. Then the real page with the model's own words highlighted.", ("unitdist",)),
    Shot("a7_limits", (
        B("But some of this is still dark.", "dark", RED),
        B("What a model writes isn't always why it answered.", "isn't always why", RED),
        B("Slip it a hint, and it may use it, and not mention it."),
        B("Ask it to pass a test, and it may change the test.", "change the test", RED),
        B("And most of life has no answer key.", "no answer key", RED, pause=1.1),
    ), PAPER, WHIP, "Paper on anthropic faithfulness with highlight; a checkbox quietly edited; then an empty page.", ("faithful", "impossible_edit")),
    Shot("a7_line", (
        B("Still, all of it fits in one line.", "one line", ORANGE, pause=1.4),
        B("The cat. The checkers player. The chatbot. The machine that says wait.", "wait", BLUE),
        B("Try something. Score it. Push.", "Push", ORANGE, pause=0.8),
        B("The only thing that changed is who holds the fish.", "who holds the fish", ORANGE, pause=1.2),
    ), PAPER, RIPPLE, "The policy-gradient equation large; four small vignettes as tiles light in turn; R glows orange; it becomes the fish."),
    Shot("a7_home", (
        B("In 1898, a cat pulled a loop by accident, and a door opened.", "by accident", BLUE),
        B("A century later, a machine wrote a word by accident, and a score went up.", "by accident", BLUE, pause=0.8),
        B("Nobody taught either of them.", pause=0.7),
        B("It was stamped in.", "stamped in", ORANGE, pause=2.0),
    ), PAPER, WHIP, "The box again, door open, empty. Match cut: loop -> dot at the end of a path. Field of blue dots, one orange ring runs through; last word 'wait' and the mark.", tail=4.0),
))

FILM = Film("Stamped In", (ACT0, ACT1, ACT2, ACT3, ACT4, ACT5, ACT6, ACT7))

if __name__ == "__main__":
    words = sum(len(b.text.split()) for b in FILM.beats)
    pauses = sum(b.pause for b in FILM.beats) + sum(s.lead + s.tail for s in FILM.shots)
    print(f"{len(FILM.acts)} acts, {len(FILM.shots)} shots, {len(FILM.beats)} beats, {words} words")
    print(f"pauses {pauses:.0f}s; at 165 wpm of speech, total {(words / 165 * 60 + pauses) / 60:.1f} min")
    print("\n".join(FILM.validate()) or "valid")
