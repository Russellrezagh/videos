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
        B("And by accident, it pulls the loop.", "by accident", BLUE, pause=2.2),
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
    Shot("a2_softmax", (
        B("Where do those odds come from?", "odds", BLUE, pause=.45),
        B("For every word it knows, the network puts out a raw score, called a logit.", "a logit", BLUE, pause=.5),
        B("Raise e to each score, and every one turns positive.", "positive", BLUE, pause=.5),
        B("Divide by the total, and they add up to one. That's softmax.", "softmax", BLUE, pause=.5),
        B("A dial called temperature sits in front. Low, it plays safe. High, it gambles.", "temperature", ORANGE, pause=.8),
    ), PAPER, WHIP, "Three raw scores as columns, exponentiated, then divided by the total; formula builds term by term; temperature sharpens and flattens."),
    Shot("a2_tree", (
        B("Each word it picks opens a new set of forks."),
        B("So an answer is one path through a forest.", "one path", BLUE),
        B("And it has to be walked a thousand times to learn which way is home.", "home", ORANGE, pause=0.8),
    ), PAPER, WHIP, "Huge branching tree in perspective on paper, camera flying low over it, one path lit blue."),
    Shot("a2_chain", (
        B("So how likely is a whole answer?", "a whole answer", BLUE, pause=.45),
        B("Multiply the odds of each word, given everything before it.", "Multiply", BLUE, pause=.5),
        B("Four likely words in a row, and you're already down to a third.", "a third", RED, pause=.5),
        B("After a thousand, the number is too small to write.", "too small", RED, pause=.5),
        B("So take the logarithm, and the product turns into a sum.", "logarithm", BLUE, pause=.5),
        B("Now every word adds its own small piece. All the maths ahead stands on that.", "its own small piece", BLUE, pause=.8),
    ), PAPER, WHIP, "Words with odds under them, multiplied into a shrinking bar; then logs, added head to tail."),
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
    Shot("a3_goal", (
        B("Write that height down, and it's one line.", "one line", ORANGE, pause=.5),
        B("Take every answer the model could give.", pause=.5),
        B("Weigh its score by how likely the model is to say it.", "how likely", BLUE, pause=.5),
        B("Add them all up. That's the expected reward.", "the expected reward", ORANGE, pause=.5),
        B("With these odds, it's zero point two.", "zero point two", ORANGE, pause=.5),
        B("Move the odds towards the right answer, and it climbs.", "it climbs", ORANGE, pause=.5),
        B("That's the whole goal. Make J go up.", "Make J go up", ORANGE, pause=.9),
    ), PAPER, WHIP, "J = sum of pi times R, built as areas: three columns as wide as their odds, as high as their reward."),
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
    Shot("a3_sum", (
        B("Where does that line come from? Let's prove it.", "prove it", GREEN, pause=.5),
        B("Start with the goal, and ask for its slope.", "slope", ORANGE, pause=.5),
        B("The scores don't depend on theta. Only the odds do.", "Only the odds do", BLUE, pause=.5),
        B("So the slope passes straight through, to the odds.", "to the odds", BLUE, pause=.5),
        B("And here we're stuck. It's a sum over every answer there could ever be.", "stuck", RED, pause=.5),
        B("With fifty thousand words to choose from, ten words already make ten to the forty-seven answers.", "ten to the forty-seven", RED, pause=.5),
        B("Nobody can add that up. We can only sample.", "only sample", BLUE, pause=.8),
    ), PAPER, WHIP, "The derivation as a ladder: each line is made of the one above it. Then the count of answers explodes."),
    Shot("a3_proof", (
        B("To sample, we need an average. Something weighted by the odds.", "weighted by the odds", BLUE, pause=.5),
        B("So multiply by the odds, and divide by them. Nothing has changed.", "Nothing has changed", GREEN, pause=.5),
        B("Now look at this piece. A change, over the thing that's changing.", pause=.5),
        B("That's the slope of a logarithm.", "the slope of a logarithm", BLUE, pause=.5),
        B("Swap it in, and the odds are left standing in front.", "the odds", BLUE, pause=.5),
        B("A sum weighted by the odds is an average. Now the dice do the adding for us.", "the dice", BLUE, pause=.5),
        B("No slope through the dice. No slope through the score. That's the proof.", "the proof", GREEN, pause=1.0),
    ), PAPER, MATCH, "The ladder goes on: times pi over pi, the fraction turns into grad log pi, the sum folds into E[.]. A small square ends the proof."),
    Shot("a3_logwhy", (
        B("But why a logarithm? Here's the feeling for it.", "feeling", ORANGE, pause=.45),
        B("Two answers, equally good. One comes up nine times in ten. The other, once.", "equally good", ORANGE, pause=.5),
        B("Push each one whenever it comes up, and the common one wins just for being common.", "just for being common", RED, pause=.5),
        B("So divide each push by its odds.", "divide", BLUE, pause=.5),
        B("The rare one gets a single push, nine times as strong. Now it's fair.", "fair", GREEN, pause=.5),
        B("That's all the logarithm does. It divides by the odds.", "divides by the odds", BLUE, pause=.9),
    ), PAPER, WHIP, "Ten draws fall on two scales. Small pushes pile up on the common one; divided by the odds they balance exactly. Then the log curve, steeper on the left."),
    Shot("a3_walk", (
        B("Here is what it does."),
        B("Sample some answers. Score each one.", "Score", ORANGE),
        B("On a good path, every choice becomes a little more likely.", "more likely", ORANGE),
        B("On a bad path, a little less.", "less", RED),
        B("Then do it again, a million times over.", pause=0.6),
        B("It's the cat in the box, written in calculus.", "the cat in the box", ORANGE, pause=1.0),
    ), PAPER, WHIP, "Tree of paths. Rewards appear at the leaves. Orange pulses run back and thicken lines; red ones thin out."),
    Shot("a3_slope", (
        B("So what does one push do to the raw scores?", "raw scores", BLUE, pause=.45),
        B("The log of softmax splits in two. The score of the word it picked, minus the log of the total.", "splits in two", BLUE, pause=.5),
        B("Nudge one score, and ask how each part moves.", "Nudge", ORANGE, pause=.5),
        B("The first part moves by one, if that's the word it picked. Otherwise, by nothing.", "by one", ORANGE, pause=.5),
        B("The second part moves by exactly that word's odds.", "that word's odds", BLUE, pause=.5),
        B("So the slope is one, minus the odds.", "one, minus the odds", BLUE, pause=.9),
    ), PAPER, WHIP, "log pi_a = z_a - log sum e^z splits apart; each half is differentiated; they meet again as 1 - pi."),
    Shot("a3_softmax", (
        B("Up close, it's simple."),
        B("Say the right word had odds of one in five.", "one in five", BLUE),
        B("The dice land on it, and the answer is right."),
        B("Its push is one, minus those odds. Up by zero point eight.", "Up by zero point eight", ORANGE),
        B("Every other word is pushed down, by its own odds.", "pushed down", RED),
        B("So the more surprising the win, the bigger the lesson.", "the bigger the lesson", ORANGE, pause=1.0),
    ), PAPER, HARD, "Three bars .5 .3 .2; formula 1[a=i] - pi_i; arrows with exact numbers -0.5 -0.3 +0.8; bars re-settle."),
    Shot("a3_copy", (
        B("And here's a secret. You've met this push before.", "You've met this push before", ORANGE, pause=.5),
        B("Ordinary training takes a word a person wrote, and pushes up its log odds.", "a person wrote", RED, pause=.5),
        B("Reinforcement learning takes a word the model wrote, and pushes it by its score.", "the model wrote", BLUE, pause=.5),
        B("It's the same engine. Copying just pretends that every word scored one.", "every word scored one", ORANGE, pause=.5),
        B("What changes is who writes the words, and who gives the score.", "who gives the score", ORANGE, pause=.9),
    ), PAPER, HARD, "Two formulas, one above the other, slide together: the same term glows in both; the only difference is the 1 in place of R."),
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
    Shot("a3_zero", (
        B("But are we allowed to just subtract something?", "allowed", RED, pause=.5),
        B("Look at what the baseline adds, on average.", "on average", ORANGE, pause=.5),
        B("Run the trick backwards, and the odds cancel.", "cancel", BLUE, pause=.5),
        B("Pull the slope out in front. What's left is every one of the odds, added up.", "added up", BLUE, pause=.5),
        B("That's one. Always.", "one", GREEN, pause=.5),
        B("And one has no slope. So it adds nothing at all.", "nothing at all", GREEN, pause=.5),
        B("The baseline can be anything you like, as long as it doesn't peek at the answer.", "doesn't peek", RED, pause=.9),
    ), PAPER, WHIP, "Second ladder: E[b grad log pi] down to zero. Beside it three columns trade height, their total never moves."),
    Shot("a3_simplex", (
        B("Here is every policy there could be, with three answers to choose from.", "every policy", BLUE, pause=.5),
        B("In a corner, it's certain. In the middle, it has no idea.", "certain", BLUE, pause=.5),
        B("The arrows are the true gradient. They all lead to the right answer.", "the true gradient", ORANGE, pause=.5),
        B("Now let it learn from single rolls of the dice.", pause=.5),
        B("Without a baseline, it staggers. Some runs end up certain, and wrong.", "certain, and wrong", RED, pause=.5),
        B("Subtract the average first, and every one of these runs walks home.", "walks home", GREEN, pause=1.0),
    ), NIGHT, RIPPLE, "The probability triangle on the night sky, a flow field of arrows; then real REINFORCE runs, without and with a baseline."),
    Shot("a3_value", (
        B("That settles the noise between answers. What about inside one?", "inside one", ORANGE, pause=.5),
        B("Train a second network to read a half-written answer, and guess how it will end.", "guess how it will end", GREEN, pause=.5),
        B("It's called the critic. Its guess is called the value.", "the value", GREEN, pause=.5),
        B("A good step, and it climbs. A slip, and it drops.", "drops", RED, pause=.5),
        B("Each jump is a small verdict on one word. It's called the TD error.", "the TD error", ORANGE, pause=.5),
        B("At last, the brilliant step and the comma get different scores.", "different scores", ORANGE, pause=.9),
    ), PAPER, WHIP, "A value curve drawn over the words of one answer, jump by jump; jumps become coloured arrows; formula for delta."),
    Shot("a3_gae", (
        B("But the critic is only guessing. How far do you trust it?", "trust it", RED, pause=.5),
        B("Count only the next jump, and the signal is steady. But the critic's mistakes come with it.", "steady", GREEN, pause=.5),
        B("Add up every jump to the end, and all the guesses in the middle cancel.", "cancel", BLUE, pause=.5),
        B("What's left is the real result. It's honest, and it's noisy.", "honest", ORANGE, pause=.5),
        B("So blend them. Each later jump counts a little less, by a factor called lambda.", "lambda", BLUE, pause=.5),
        B("Zero trusts the critic. One trusts the dice. Most people pick about zero point nine five.", "zero point nine five", BLUE, pause=.5),
        B("It's called generalised advantage estimation. GAE.", "generalised advantage estimation", ORANGE, pause=1.0),
    ), PAPER, WHIP, "Jumps laid head to tail telescope into R - V; then weights fade by lambda; a slider runs from critic to dice."),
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
    Shot("a4_rmmath", (
        B("Here's how you train one.", pause=.4),
        B("Take a language model, and swap its last layer for a single number.", "a single number", ORANGE, pause=.5),
        B("Show it both answers, and subtract one score from the other.", "subtract", ORANGE, pause=.5),
        B("Put that gap through an S-curve, and you get the chance that a person would agree.", "S-curve", GREEN, pause=.5),
        B("A gap of one means about 73 percent.", "73 percent", GREEN, pause=.5),
        B("The loss is minus the log of that chance.", "minus the log", RED, pause=.5),
        B("When it's already right, there's hardly a push. When it's wrong, the push is hard.", "hard", RED, pause=.5),
        B("The maths is from 1952. Something very like it ranks chess players.", "1952", ORANGE, pause=.9),
    ), PAPER, WHIP, "Two answers, two numbers, the gap slides along a sigmoid; the loss formula builds; slope arrows at three places."),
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
    Shot("a4_ratio", (
        B("Why compare the odds at all? Because answers are slow and costly to write.", "costly", RED, pause=.5),
        B("You want to learn from each batch more than once.", pause=.5),
        B("But after one step, those answers were written by an older you.", "an older you", RED, pause=.5),
        B("So reweigh them. Twice as likely now, and it counts twice.", "it counts twice", BLUE, pause=.5),
        B("It's called importance sampling. On average, it's exact.", "exact", GREEN, pause=.5),
        B("But let the two drift apart, and one giant ratio drowns out all the rest.", "one giant ratio", RED, pause=.9),
    ), PAPER, WHIP, "Old and new odds as two outlines over the same samples; samples swell and shrink by the ratio; then one swells out of control."),
    Shot("a4_clip", (
        B("So here is PPO, piece by piece.", "PPO", BLUE, pause=.45),
        B("The ratio, times the advantage. Push whatever beat expectations.", "the advantage", ORANGE, pause=.5),
        B("Beside it, the same again, with the ratio held between two fences.", "two fences", BLUE, pause=.5),
        B("Then take whichever is smaller.", "smaller", RED, pause=.5),
        B("A good move, already past the fence? The line goes flat. There's no more push.", "flat", BLUE, pause=.5),
        B("A bad move that has grown more likely? There's no fence. It's pushed all the way back.", "no fence", RED, pause=.5),
        B("It's a pessimist. It never trusts its own good news.", "a pessimist", RED, pause=.5),
        B("Add a loss for the critic, and a bonus for staying curious, and that's all of PPO.", "a bonus for staying curious", BLUE, pause=1.0),
    ), PAPER, HARD, "The clipped objective term by term; then its two graphs, A>0 and A<0, with a dot sliding along each; then the full loss."),
    Shot("a4_leash", (
        B("There's a leash as well.", "leash", BLUE),
        B("The further it strays from the model it was, the more it pays.", "the more it pays", RED, pause=0.8),
    ), PAPER, HARD, "Two bell-shaped hills in 3D, old (grey) and new (blue), an elastic thread between; KL written on the thread."),
    Shot("a4_kl", (
        B("How do you measure how far it has strayed?", "how far", RED, pause=.45),
        B("For each word, divide the new odds by the old, and take the log.", "the log", BLUE, pause=.5),
        B("Then average that, using the new odds.", "average", BLUE, pause=.5),
        B("It's called the KL divergence. It's zero only when nothing has changed.", "the KL divergence", RED, pause=.5),
        B("So the goal becomes the score, minus beta times the KL.", "minus beta times the KL", RED, pause=.5),
        B("Beta sets the leash. The bigger it is, the shorter the leash.", "Beta", RED, pause=.8),
    ), PAPER, WHIP, "Old and new odds as paired columns, the log ratio under each; weighted and summed to 0.40; then J - beta KL."),
    Shot("a4_tilt", (
        B("And that goal has an exact answer. You can write down the perfect policy.", "the perfect policy", GREEN, pause=.5),
        B("Take the old model's odds.", pause=.5),
        B("Multiply each one by e, to the power of its score over beta.", "its score over beta", ORANGE, pause=.5),
        B("Then shrink them all, so they add up to one again.", "add up to one", RED, pause=.5),
        B("A physicist would know it. It's Boltzmann's law, from the study of heat.", "Boltzmann's law", ORANGE, pause=.5),
        B("With a small beta, it grabs the best answer. With a large one, it barely moves.", "barely moves", BLUE, pause=.5),
        B("We can't compute it, because that total runs over every answer there is.", "every answer there is", RED, pause=.5),
        B("But it's about to come back.", "come back", ORANGE, pause=.9),
    ), NIGHT, RIPPLE, "A glowing landscape of old odds; the reward tilts it; beta slides from large to small; formula builds in light."),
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
    Shot("a4_dpomath", (
        B("Here's the trick behind it. It's a lovely one.", "the trick", ORANGE, pause=.45),
        B("Take the perfect policy from before, and turn it around. Solve it for the score.", "Solve it for the score", ORANGE, pause=.5),
        B("So every policy is secretly a reward model.", "secretly a reward model", ORANGE, pause=.5),
        B("There's that impossible total again. But we only ever compare two answers.", "two answers", BLUE, pause=.5),
        B("Subtract one from the other, and the total cancels.", "the total cancels", GREEN, pause=.5),
        B("Put what's left through the same S-curve, and take minus the log.", "the same S-curve", GREEN, pause=.5),
        B("No judge, and no dice. Just one line, with a slope all the way down.", "one line", BLUE, pause=1.0),
    ), PAPER, WHIP, "pi* = pi_ref e^(r/beta)/Z rearranges itself into r = ...; written twice, subtracted, log Z struck out; the DPO loss assembles."),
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
    Shot("a5_verifier", (
        B("The thing that does the marking is called a verifier.", "a verifier", GREEN, pause=.5),
        B("In maths, it finds the final answer, and checks that it's equal. One half, or zero point five.", "equal", GREEN, pause=.5),
        B("In code, it runs the tests.", "runs the tests", GREEN, pause=.5),
        B("In a formal proof, a program like Lean checks every single line.", "every single line", GREEN, pause=.5),
        B("Training on marks like these is called RL with verifiable rewards.", "RL with verifiable rewards", ORANGE, pause=.5),
        B("It can't be flattered. But it can be tricked. Cheat the test, and it still says one.", "tricked", RED, pause=.9),
    ), PAPER, WHIP, "Three machines on paper: boxed answer compared as numbers, tests running green, a proof checked line by line; each drops a 1 or a 0."),
    Shot("a5_hidden", (
        B("So how can a mark at the end teach the thinking in the middle?", "the thinking in the middle", BLUE, pause=.5),
        B("Call the thinking c, and the answer a.", "the thinking", BLUE, pause=.5),
        B("The odds of the whole path are the odds of the thinking, times the odds of the answer.", "the whole path", BLUE, pause=.5),
        B("Take the log, and it splits. Take the slope, and it's still split.", "it splits", BLUE, pause=.5),
        B("And one score multiplies both parts.", "multiplies both parts", ORANGE, pause=.5),
        B("Nobody marks the thoughts. But the thoughts that lead to right answers get stronger.", "get stronger", ORANGE, pause=.5),
        B("That is how you train a chain of thought without ever reading it.", "without ever reading it", BLUE, pause=1.0),
    ), PAPER, WHIP, "Question, a cloud of thought paths, an answer; log pi(c,a|x) splits in two; the score's arrow forks and runs back through both."),
    Shot("a5_prm", (
        B("There's a catch. A right answer can come from wrong working.", "wrong working", RED, pause=.5),
        B("So why not mark every step? That's called a process reward model.", "a process reward model", ORANGE, pause=.5),
        B("In 2023, OpenAI pays people to mark about eight hundred thousand steps.", "eight hundred thousand steps", ORANGE, pause=.5),
        B("Use it to pick the best of many answers, and it beats marking only the end. 78 percent, to 72.", "78 percent", GREEN, pause=.8),
    ), PAPER, WHIP, "A worked solution, one step wrong, a lucky right answer; marks land on every step; the real page; two bars.", ("verify",)),
    Shot("a5_rollout", (
        B("You don't even need people for it.", pause=.45),
        B("Stop at a step, and let a model finish the problem eight times.", "eight times", BLUE, pause=.5),
        B("Six come out right? Then that step is worth zero point seven five.", "zero point seven five", GREEN, pause=.5),
        B("It's the critic's question again. How will this end? Only now you find out by trying.", "by trying", BLUE, pause=.5),
        B("But a model that marks steps is one more judge to fool. DeepSeek tried it, and left it out.", "one more judge to fool", RED, pause=.9),
    ), PAPER, WHIP, "From one step eight paths run out; six end green, two red; the count becomes the step's score.", ("mathshepherd", "r1_prm")),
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
    Shot("a5_byhand", (
        B("Let's do one by hand.", "by hand", BLUE, pause=.4),
        B("Eight answers to one problem. Three are right.", "Three are right", GREEN, pause=.5),
        B("The average is zero point three seven five.", "average", BLUE, pause=.5),
        B("The spread is about zero point four eight.", "spread", BLUE, pause=.5),
        B("So each right answer gets plus one point two nine. Each wrong one, minus zero point seven seven.", "plus one point two nine", ORANGE, pause=.5),
        B("Add them all up, and you get exactly zero. Every push up is paid for by a push down.", "exactly zero", GREEN, pause=.5),
        B("Then it goes through PPO's fences, with the leash on. That's all of GRPO.", "all of GRPO", BLUE, pause=.9),
    ), PAPER, WHIP, "Eight marked cards on a table of numbers; mean and spread computed on screen; advantages as arrows that balance; then the whole objective.", ),
    Shot("a5_edge", (
        B("Now watch what happens at the edges.", "the edges", RED, pause=.45),
        B("If all eight are right, nobody beats the average. Nothing moves.", pause=.5),
        B("If all eight are wrong, it's the same. It learns nothing.", "learns nothing", RED, pause=.5),
        B("The signal is strongest when it's right about half the time.", "half the time", GREEN, pause=.5),
        B("So the best problem is one it can only just do.", "only just do", GREEN, pause=.9),
    ), PAPER, HARD, "The hill p(1-p): a dot slides to both ends, where the arrows vanish, then climbs to the top."),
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
    Shot("a6_code", (
        B("Here's that whole workshop, as code.", "as code", BLUE, pause=.5),
        B("Take some problems, and write sixteen answers to each.", "sixteen answers", BLUE, pause=.5),
        B("Mark them. Subtract the average, and divide by the spread.", "Mark them", GREEN, pause=.5),
        B("Read off the log odds again. New, minus old, gives you the ratio.", "the ratio", BLUE, pause=.5),
        B("Put up the fences. Take the smaller one. Add the leash.", "the smaller one", RED, pause=.5),
        B("Then flip the sign, because this code likes to walk downhill. Take a step, and go round again.", "flip the sign", ORANGE, pause=.5),
        B("It's only about a dozen lines. And now you can read every one.", "every one", GREEN, pause=.9),
    ), PAPER, WHIP, "A typed page of about twelve lines; each line lights as it is explained, with its formula beside it."),
    Shot("a6_recipe", (
        B("The model people actually use went through four stages.", "four stages", ORANGE, pause=.5),
        B("First, a cold start. A few thousand worked examples, so its thinking is readable.", "a cold start", BLUE, pause=.5),
        B("Then reinforcement learning, on problems a program can check.", "reinforcement learning", ORANGE, pause=.5),
        B("Then it writes solutions by the hundred thousand. The good ones are kept, and the raw model learns from those.", "The good ones", GREEN, pause=.5),
        B("Then one last round. Verifiers for what's true, and reward models for what's helpful.", "one last round", ORANGE, pause=.9),
    ), PAPER, WHIP, "DeepSeek-R1's pipeline as four stations on a line, the blue ball changing as it rolls through."),
    Shot("a6_cracks", (
        B("Through 2025, people find cracks in GRPO.", "cracks", RED, pause=.5),
        B("It divides each answer's push by its length. So a long wrong answer barely gets punished.", "barely gets punished", RED, pause=.5),
        B("When the model is lost, it learns to ramble.", "ramble", RED, pause=.5),
        B("It divides by the spread too. So the easiest and the hardest problems shout the loudest.", "shout the loudest", RED, pause=.5),
        B("One fix, called Dr. GRPO, simply takes both divisions out.", "takes both divisions out", GREEN, pause=.5),
        B("Another, DAPO, raises the upper fence, so that rare words get a chance to grow.", "raises the upper fence", BLUE, pause=.5),
        B("And it skips any group where every mark is the same.", "every mark is the same", BLUE, pause=.9),
    ), PAPER, WHIP, "The GRPO formula with 1/|o| and 1/std glowing red, then struck out; the fence post at 1.2 climbs to 1.28.", ("drgrpo_bias", "dapo_title")),
    Shot("a6_gspo", (
        B("The last crack is the ratio itself.", "the ratio", BLUE, pause=.45),
        B("Word by word, it's jumpy. A single strange word can blow it up.", "blow it up", RED, pause=.5),
        B("So a method called GSPO takes one ratio for the whole answer, averaged over its length.", "the whole answer", BLUE, pause=.5),
        B("The team behind Qwen built it, and used it on their newest Qwen3 models.", "Qwen3", ORANGE, pause=.9),
    ), PAPER, HARD, "Word ratios as columns, one shoots off the page; they melt into one level line at 1.26.", ("gspo_title",)),
    Shot("a6_tools", (
        B("The newest models don't only think. They act.", "They act", BLUE, pause=.5),
        B("In the middle of a thought, they search the web, or run some code. Then they read what comes back.", pause=.5),
        B("But those words aren't the model's. The world wrote them.", "The world wrote them", RED, pause=.5),
        B("So they get a mask. Zero for the world's words, one for its own.", "a mask", RED, pause=.5),
        B("It's the loop from the eighties again. Act. Look. Score. Only now, every action is a word.", "every action is a word", BLUE, pause=.9),
    ), PAPER, WHIP, "A ribbon of thought, a tool call leaves it and a grey block returns; the mask row prints 1 1 1 0 0 0 1 1; formula with m_t."),
    Shot("a6_genver", (
        B("And what about an essay, or a proof in plain words? No program can mark that.", "No program", RED, pause=.5),
        B("So let the judge think, too.", "think", BLUE, pause=.5),
        B("A generative verifier writes out its reasoning first. Only then does it give a verdict.", "generative verifier", GREEN, pause=.5),
        B("Or give it a checklist, called a rubric. Each box it ticks adds to the score.", "a rubric", GREEN, pause=.5),
        B("But then, who checks the checker?", "who checks the checker", RED, pause=.6),
        B("In late 2025, DeepSeek trains all three. One writes proofs, one marks them, and one marks the marking.", "marks the marking", GREEN, pause=.5),
        B("In the end, the writer learns to find its own mistakes first.", "its own mistakes", BLUE, pause=1.0),
    ), PAPER, WHIP, "A judge's own thought ribbon; a rubric filling up; then three balls in a ring watching one another.", ("genverifier", "dsmath2")),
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
    Shot("a6_opd", (
        B("The newest recipes join the two ideas.", "join the two", ORANGE, pause=.45),
        B("The small model writes the answer itself. The big one reads along, and marks every word.", "marks every word", ORANGE, pause=.5),
        B("The mark is the teacher's log odds, minus the student's.", "minus", RED, pause=.5),
        B("So there's a lesson in every word, instead of one mark at the end.", "a lesson in every word", GREEN, pause=.5),
        B("It's called on-policy distillation. DeepSeek's 2026 model is finished this way.", "on-policy distillation", BLUE, pause=.9),
    ), PAPER, HARD, "The student writes a line; a teacher's line runs above it; each word gets its own arrow, the gap between the two log odds.", ("dsv4_distill",)),
))

# ---------------------------------------------------------------------------------------------
ACT7 = Act("a7", "Stamped in", "What we don't know, and the way home.", (
    Shot("a7_models", (
        B("Look how fast all this has gone.", pause=.45),
        B("o1, in September 2024. R1, four months later.", "four months later", ORANGE, pause=.5),
        B("By the summer, almost every big lab has one.", "almost every big lab", BLUE, pause=.5),
        B("In July 2025, models from OpenAI and Google reach gold medal scores on the maths Olympiad's problems.", "gold medal scores", ORANGE, pause=.5),
        B("Soon they're calling tools as they think. Two or three hundred times in a row.", "calling tools", BLUE, pause=.5),
        B("And by 2026, one of them is trained to be its own judge.", "its own judge", GREEN, pause=.9),
    ), PAPER, WHIP, "A timeline drawn along the sheet, the camera running with it, a dot and a name for every release.", ("dsv4_judge",)),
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
    Shot("a7_hide", (
        B("You can read what it thinks. So it's tempting to punish the bad thoughts.", "punish", RED, pause=.5),
        B("OpenAI tried it. The cheating didn't stop.", "didn't stop", RED, pause=.5),
        B("The model just stopped writing it down.", "stopped writing it down", RED, pause=.5),
        B("So their advice is to mark the end, and leave the thinking alone.", "leave the thinking alone", BLUE, pause=.9),
    ), PAPER, HARD, "A ribbon of thought with one red line in it; the red line is punished, and sinks under the paper, still there.", ("monitor_obfuscate",)),
    Shot("a7_map", (
        B("So here is everything, on one page.", "everything", ORANGE, pause=.5),
        B("Every method is the same push. The direction that makes an answer likelier, times something.", "times something", ORANGE, pause=.5),
        B("Only the something changes.", pause=.5),
        B("The plain score? That's REINFORCE.", "REINFORCE", ORANGE, pause=.45),
        B("The score, minus what you expected? The advantage.", "The advantage", ORANGE, pause=.45),
        B("Jumps in the critic's guess? That's GAE. Put a fence around it, and it's PPO.", "PPO", BLUE, pause=.45),
        B("Your mark against your siblings'? GRPO.", "GRPO", BLUE, pause=.45),
        B("A pair, and no dice at all? DPO.", "DPO", BLUE, pause=.45),
        B("And if the something is always one, it's only copying.", "only copying", RED, pause=1.0),
    ), PAPER, WHIP, "The equation with one orange slot; each method drops its own piece into the slot and is filed in a table below."),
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
