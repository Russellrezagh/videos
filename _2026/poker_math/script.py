"""The narration. This file is the video's outline: edit here first.

`{name}` marks the instant the next word is spoken, so scenes can wait for it with
`beat.until("name")`. Numbers are written as words so they are read aloud correctly.
"""
from __future__ import annotations

import re
from dataclasses import dataclass


@dataclass(frozen=True)
class Beat:
    id: str
    marked: str

    @property
    def text(self) -> str:
        return " ".join(re.sub(r"\{\w+\}", "", self.marked).split())

    @property
    def marks(self) -> dict[str, int]:
        """mark name -> index of the word that follows it."""
        out, words = {}, 0
        for token in re.findall(r"\{\w+\}|[^\s{}]+", self.marked):
            if token.startswith("{"):
                out[token[1:-1]] = words
            elif re.search(r"\w", token):
                words += 1
        return out


@dataclass(frozen=True)
class ChapterScript:
    scene: str
    title: str
    beats: tuple[Beat, ...]


def chapter(scene: str, title: str, **beats: str) -> ChapterScript:
    return ChapterScript(scene, title, tuple(Beat(k, v) for k, v in beats.items()))


CHAPTERS: tuple[ChapterScript, ...] = (
    chapter(
        "Hook", "What is poker, really?",
        hook1="Here are two poker {two}players. {red}Red has two aces, the best starting cards in the game. {blue}Blue has a seven and a two, just about the {worst}worst.",
        hook2="They play a hand. Some {money}money goes in the middle. And a minute later, Blue {wins}takes all of it.",
        hook3="Nobody {cheat}cheated. And Blue never got lucky. So how did Blue {win}win? Take a guess.",
        hook4="Red {quit}gave up. Blue made a big bet, Red got {scared}scared, and threw the aces away. When everyone else gives up, you win, {whatever}whatever you're holding.",
        hook5="That's the strange thing about poker. It's {played}played with cards, but the cards aren't really the game. So let's {find}find out what the game is. I'll stop and {ask}ask you things along the way. Try to answer before I do. That's what makes it stick.",
    ),
    chapter(
        "KindOfGame", "What kind of game is this?",
        kind1="Start with {chess}chess. Both players can see the whole board. There's no luck, and there are no {secrets}secrets. If you lose, the other person just thought better than you did.",
        kind2="Now {roulette}roulette. The ball lands where it lands. There's nothing to figure out, because nothing you do {changes}changes it.",
        kind3="So where would you put {poker}poker? Closer to chess, or closer to roulette?",
        kind4="It has a piece of {both}both. The cards you get are pure {luck}luck, like the ball. What you do with them is up to {you}you, like a move in chess.",
        kind5="And then it adds something neither of them has. A {secret}secret. You can see your cards, but not mine. I can see mine, but not {yours}yours. We both have to decide with part of the picture {missing}missing.",
        kind6="That's the heart of it. And most of {life}life looks more like this than like chess. Taking a job. Starting a business. You never get to see all the cards. You can only ask, given what I {know}do know, is this a good bet?",
    ),
    chapter(
        "Stakes", "What are we playing for?",
        stakes1="So here's the {table}table. Four players, and everyone has some chips. Each round is called a {hand}hand. And the goal of every hand is to win the chips in the {middle}middle. That pile is called the {pot}pot.",
        stakes2="But imagine nobody had to put anything in to {start}start. You could throw away your cards for free, as many times as you like. What would be the {smart}smartest way to play?",
        stakes3="You'd {wait}wait. You'd throw away everything until you got two {aces}aces. And so would everyone else. Nobody would ever {play}play.",
        stakes4="So the game forces it. Before any cards are dealt, two players have to {pay}pay. One puts in a little, called the {small}small blind. The next one puts in double, the {big}big blind. Now there's something to fight for. And sitting around waiting {costs}costs you.",
        stakes5="After each hand, that job {moves}moves over one seat, so everyone takes a turn paying.",
    ),
    chapter(
        "Cards", "What makes a good hand?",
        cards1="Now the {cards}cards. Each player gets {two}two, face down. Those are your secret. Then, as the hand goes on, {five}five more get turned over in the middle, and everybody {shares}shares those.",
        cards2="So you end up with {seven}seven cards to choose from. Your hand is the {best}best five of them.",
        cards3="But what makes five cards {good}good? There's one idea behind the whole list. {rare}Rare beats common. So let's deal a {thousand}thousand hands at random, and sort them into piles.",
        cards4="{half}Half of them are nothing at all. Most of the rest have one {pair}pair. Two pair is a lot {twop}rarer. Three of a kind is {trips}rarer still. And over here, there's almost {nothing}nothing.",
        cards5="Now look at these {these}two. {straight}Five in a row. That's called a straight. And five of the {flush}same suit. That's a flush. Which one do you think should {win}win?",
        cards6="Let's count them. Out of every possible hand, here are the {s}straights. And here are the {f}flushes. There are only half as {many}many. So the flush wins.",
        cards7="The whole list {list}works that way. So if you ever forget what beats what, just ask which one is {harder}harder to get.",
    ),
    chapter(
        "OneHand", "One hand, start to finish",
        play1="Let's play one. You're {you}Blue, and here are your {cards}two cards. The six and five of hearts. Red and Green have already {blinds}paid the blinds.",
        play2="Purple goes {first}first, and doesn't like these cards. So Purple {folds}folds. That means you throw them away, and you're out until the next hand. It cost Purple {nothing}nothing.",
        play3="Now it's you. It costs twenty to stay in. You {call}call, which just means you match it.",
        play4="Red wants to make it more expensive, and {raises}raises to forty. Now anyone who wants to stay has to match {that}that. Green {green}folds, and loses the blind. You {callb}call.",
        play5="Everyone who's left has paid the {same}same, so the betting stops. The chips go to the {middle}middle, and three cards get turned over. This is called the {flop}flop.",
        play6="Look at what you have now. What are you {hoping}hoping for?",
        play7="{hearts}Hearts. You've got four of them, and five would make a flush. But right now, you have {nothing}nothing.",
        play8="Red goes first, and {checks}checks. That means, no bet, your turn. You check {too}too. So the next card is free. This one's called the {turn}turn.",
        play9="It doesn't {help}help. And now Red {bets}bets twenty-five. You can fold, call, or raise. Let's say you {call}call. But remember this {moment}moment, because we're coming back to it.",
        play10="One last card, called the {river}river. And it's a {heart}heart. Red checks, you {bet}bet fifty, and Red calls.",
        play11="Time to turn them {over}over. Red has a king and a queen. For each player, take the best five out of seven. Who {wins}wins?",
        play12="Red has a {pair}pair of kings. You have five {hearts}hearts. A flush beats a pair, so the pot is {yours}yours.",
        play13="And those are really all the rules. There are {four}four rounds of betting. And there are {two}two ways to win. Have the best cards at the {end}end. Or be the last one {left}left.",
    ),
    chapter(
        "Luck", "Is it luck, or skill?",
        luck1="So is this a game of {luck}luck? Here are two hundred {people}people. Half of them play a tiny bit better than average, and half a tiny bit worse. They each play {ten}ten hands. Going {up}up means winning, going down means losing.",
        luck2="Can you tell who the {good}good players are?",
        luck3="Here's the {answer}answer. Blue is good, red is bad. They're completely {mixed}mixed up. After ten hands, you can't tell {anything}anything.",
        luck4="But let them {keep}keep playing. A {thousand}thousand hands. {tenk}Ten thousand. A {hundredk}hundred thousand. And slowly, they come {apart}apart.",
        luck5="So it's {both}both. One night is mostly luck. A thousand nights is mostly skill. And that means one result tells you almost {nothing}nothing about how well you played.",
        luck6="You can play a hand perfectly and {lose}lose. You can play it terribly and {winx}win. The only thing you control is whether it was a good {bet}bet. So how do you know if it was?",
    ),
    chapter(
        "Chance", "How often will I win?",
        chance1="Let's go back to that {moment}moment. You have four hearts, and there's one card to {come}come. If it's a heart, you win. If it isn't, you {lose}lose.",
        chance2="Roughly how often do you {win}win? {a}One time in two? {b}One in three? {c}One in five? Or {d}one in ten?",
        chance3="You can see six cards. That leaves forty-six you {cant}can't see. The next card could be any of them. So think of each one as a possible {future}future. In {nine}nine of them, it's a heart, and you win. In all the {rest}rest, you don't.",
        chance4="Now sort them into five {groups}groups, all about the same size. The hearts fill {one}one of them. So you win about one time in {five}five.",
        chance5="The cards that save you are called your {outs}outs. And here's a {trick}trick good players use. Picture a hundred {squares}squares. Each out covers about {two}two of them. So nine outs is about {eighteen}eighteen percent. Count your outs, and double it.",
        chance6="If there are still two cards to come, each out gets two chances. So you multiply by {four}four instead.",
        chance7="Your turn. You need five in a {row}row, and there's one card to come. Which cards {save}save you? And how often will you get one?",
        chance8="Any {nine}nine. Or any {four}four. That's eight cards. Double it, and you get {sixteen}sixteen percent. About one time in {six}six.",
    ),
    chapter(
        "Price", "Is it worth the money?",
        price1="So, four hearts. You win one time in {five}five. Does that mean you should give {up}up? Not yet. It depends what you have to {pay}pay.",
        price2="There's a hundred in the pot, and Red bets {bet}twenty-five. Imagine playing this moment {fivet}five times. Four times, you {miss}miss, and lose your twenty-five. Once, you {hit}hit, and win everything that's there. The {hundred}hundred, and Red's twenty-five.",
        price3="Over all five, are you making money, or losing {it}it?",
        price4="Take what you {won}won, and use it to fill in the {holes}holes. It fills all four, and there's some {left}left over. So this is a good call. Most of the time you'll lose. And it's {still}still a good call.",
        price5="Same cards. But now Red bets {fifty}fifty. Is it still a good {call}call?",
        price6="The win is a bit {bigger}bigger. But the holes are twice as {deep}deep. You run {out}out. Same cards, same chances, different {price}price. This time, you fold.",
        price7="You can see this without adding anything up. Say they bet the {size}size of the pot. That's one block for the pot, one for their bet, and to call, you add a {third}third. You paid for one block out of {three}three. So you need to win at least one time in three.",
        price8="Now what if they only bet {half}half the pot? How often do you need to win?",
        price9="Cut the pot in {two}two. Add their half, and {yours}yours. You paid for one block out of {four}four. So, one time in four.",
        price10="That's the whole decision. How {often}often do I win? And how much of the pot am I {paying}paying for? If you win more often than you pay, you {call}call.",
    ),
    chapter(
        "Bluff", "How do you win with nothing?",
        bluff1="Now let's go back to the {start}start. Seven two, against two aces. But this time, sit in Red's {seat}seat.",
        bluff2="There are four {hearts}hearts on the table, and you don't have one. Blue has been betting the whole {way}way. And now, Blue bets {big}big.",
        bluff3="If you were Red, what would you think Blue {has}has?",
        bluff4="A {heart}heart, probably. Blue doesn't have one. But Blue's bets told a {story}story, and the story made sense. That's what a bluff is. It isn't a crazy {move}move. It's a believable story.",
        bluff5="And it doesn't have to work every {time}time. Say you bet fifty to win a hundred, and you have nothing. Out of three {tries}tries, how many times do they need to fold?",
        bluff6="Just {once}once. Twice, they call, and you lose fifty. Once, they {fold}fold, and you pick up a hundred. The holes are filled {exactly}exactly. If they fold any more often than that, you're making money with {nothing}nothing.",
        bluff7="And the best cards to bluff with aren't hopeless. They're hands like your four {hearts}hearts. If they fold, you {win}win. And if they call, you might still get {there}there.",
    ),
    chapter(
        "Balance", "Why not bluff every time?",
        balance1="So if bluffing works, why not bluff every {time}time?",
        balance2="Because people {notice}notice. If you always bluff, they'll start {calling}calling. So you stop bluffing. Then they notice that, and start {folding}folding. So you start bluffing {again}again.",
        balance3="Let's draw {draw}that. Left to right is how often you {bluff}bluff. Bottom to top is how often they {call}call. And at every point, there's an arrow showing where both players get {pushed}pushed.",
        balance4="Drop some players in, and they go round and {round}round, chasing each other.",
        balance5="But look at the {middle}middle. There's one point where nobody gets pushed anywhere. You bluff just enough that nothing they do can {punish}punish you. In nineteen twenty-eight, John von Neumann {proved}proved that games like this always have a point like that. It was one of the beginnings of {gt}game theory.",
        balance6="Real people are almost never at that {point}point. And that's good news. If someone calls too much, {stop}stop bluffing them. If someone folds too much, bluff them {more}more.",
    ),
    chapter(
        "Reading", "What could they have?",
        read1="There's one thing left. The {secret}secret. You can't know what they have. But you can work out what they {could}could have.",
        read2="Each of these dots is one {pair}possible pair of cards. There are more than thirteen {hundred}hundred. At the start, Red could have {any}any of them.",
        read3="Then Red {raises}raises. People don't usually raise with bad cards, so most of these go {away}away. You raise back, and Red raises {again}again. Now there's almost nothing {left}left.",
        read4="Say it's down to three {options}options. Two aces. Two kings. Or an ace and a king. Which one is most {likely}likely?",
        read5="Count the ways to {make}make each one. Here are the four {aces}aces. Every line is a different pair. That's {six}six ways. It's the same for the {kings}kings. But for ace king, any ace can go with any {king}king. That's {sixteen}sixteen. More than the other two put {together}together.",
        read6="So you didn't read Red's {face}face. You just counted. And every bet they make tells you a little {more}more.",
    ),
    chapter(
        "Better", "How do you play better?",
        better1="So how do you play {better}better? Four habits. And you already know {why}why each one works.",
        better2="{one}First, play fewer hands. This is every starting hand there is. Throw away about three out of {four}four. Keep the ones that start {strong}strong.",
        better3="Second, try to act {last}last. Poker is about missing information, and whoever goes last has seen what everyone else {did}did. So play more hands from {there}there.",
        better4="Third, {bet}bet more than you call. When you call, you can only win with the best {cards}cards. When you bet, you can win that way, or they can {fold}fold.",
        better5="And fourth. Say you have a coin that wins fifty-five times out of a {hundred}hundred. That's a great bet. How much of your money do you put on each {flip}flip? {a}A twentieth? {b}Half? {c}All of it?",
        better6="Here's a {small}twentieth. It's slow, but it grows. And here's {half}half. It's the same winning coin, and they go {broke}broke. A good bet is still a bad idea if it's too {big}big. So only play with a small piece of your money. And only money you can afford to {lose}lose.",
    ),
    chapter(
        "YourTurn", "Your turn",
        turn1="Let's see if it {stuck}stuck. One hand, and it's your {decision}decision. Pause if you want more time.",
        turn2="There's one card to come. There's a hundred in the {pot}pot, and Red bets a {hundred}hundred. Do you {call}call?",
        turn3="You need a {queen}queen, or a seven. That's eight cards. Double it, and that's about one time in {six}six. But Red bet the whole pot, so you're paying for one block in {three}three. You {fold}fold.",
        turn4="Now the exact same cards. But this time, Red bets {twenty}twenty. What do you {do}do?",
        turn5="Now you're only paying for one block in {seven}seven. And you win about one time in {six}six. So you {call}call.",
    ),
    chapter(
        "Ending", "So, what is poker?",
        end1="So what is poker, {really}really? It isn't about getting good cards. Play long {enough}enough, and everyone gets the same cards.",
        end2="It's about making good decisions when you can't see {everything}everything. What could they {have}have? How often will I {win}win? And what am I {paying}paying?",
        end3="Sometimes you'll get all of that right, and the wrong card will {come}come anyway. That's okay. Do it {again}again.",
    ),
)

BEATS: dict[str, Beat] = {b.id: b for c in CHAPTERS for b in c.beats}
