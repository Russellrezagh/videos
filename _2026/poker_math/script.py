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
        "ColdOpen", "Would you call?",
        open1="Here's a real poker decision. There's {pot}a hundred dollars in the middle, and {board}one more card to come.",
        open2="You're holding the {hand}six and five of hearts. One more {need}heart gives you a flush, and you win. Anything else, and you lose.",
        open3="Your opponent {bet}bets fifty dollars. {ask}Do you pay to see that last card?",
        open4="Now change one thing. {same}Same cards, same opponent, but the bet is only {small}twenty-five. Do you pay now?",
        open5="The right answer to the first one is {no}no. The right answer to the second is {yes}yes. Your cards didn't change. Your chances didn't change. Only the {price}price did.",
        open6="And that's the idea this whole video is built on. {title}Poker is a game about prices, that happens to be played with cards.",
        open7="By the end, you'll be able to make that decision in about {five}five seconds, in your head. And you'll know why it works.",
    ),
    chapter(
        "Luck", "If it's luck, why do some people keep winning?",
        luck1="First, some philosophy, because it changes how you see everything after it. If poker has so much luck in it, {q}how do some people win year after year?",
        luck2="Picture a {coin}coin that's bent slightly in your favor. It lands heads {p}fifty-five percent of the time. Heads, you {win}win a dollar. Tails, you {lose}lose one.",
        luck3="After {ten}ten flips, you're ahead only about half the time. You have an edge, and you {cant}can't even tell.",
        luck4="After a {hundred}hundred flips, you're ahead eighty-two percent of the time. After a {thousand}thousand, it's more than ninety-nine.",
        luck5="The luck never went away. It just got {out}outvoted.",
        luck6="So one hand can't tell you whether you played well. A {gl}good decision can lose. A {bw}bad decision can win. Beginners look at the {result}result. Good players look at the {decision}decision.",
        luck7="So from now on, don't ask, did I win? Ask, {ask}would I want to make this same bet ten thousand times?",
    ),
    chapter(
        "Rules", "The game in one minute",
        rules1="Quick rules, in case you're new. This is Texas hold'em. {hole}You get two private cards. Then five shared cards come out. {flop}Three at once, called the flop. Then {turn}one called the turn. And {river}one last card, called the river.",
        rules2="Your hand is the {best}best five cards out of those seven. And there's a {bet}round of betting before the flop, and again after each step.",
        rules3="So there are two ways to win. {show}Show the best hand at the end, or {fold}get everyone else to fold before then. Remember that second one. It matters more than you'd think.",
        rank1="And what makes one hand better than another? The {list}ranking looks like something you just have to memorize. But there's one rule behind it. {rare}Rarer hands win.",
        rank2="There are about {total}two point six million possible five-card hands. {pair}Forty-two percent of them are just one pair. A {flush}flush is about one in five hundred. A {royal}royal flush is one in six hundred and fifty thousand.",
        rank3="So that list everyone memorizes is really a {prob}probability table in disguise.",
    ),
    chapter(
        "Outs", "Question one: how often will I win?",
        outs1="Back to our hand. The first question is, {q}how often will I win? And to answer that, you just count.",
        outs2="There are {thirteen}thirteen hearts in the deck. You can {see}see four of them, two in your hand and two on the table. That leaves {nine}nine that help you. Those are called your {outs}outs.",
        outs3="You've seen {six}six cards, so forty-six are still hidden. {frac}Nine out of forty-six is just under {pct}twenty percent.",
        outs4="Nobody does that division at the table, so here's the {short}shortcut. Each out is worth roughly {two}two percent. Take your outs and {times}multiply by two. Nine outs, {eighteen}eighteen percent. That's close enough.",
        outs5="If there are {twocards}two cards still to come, you get two chances, so {four}multiply by four instead. Nine outs, {tsix}thirty-six percent. The exact answer is {tfive}thirty-five.",
        outs6="This is called the {rule}rule of two and four. In this chart, the {dots}dots are the exact odds, and the {lines}lines are the shortcut. It's nearly perfect for most hands. With two cards to come and a lot of outs, it {over}runs a little high. So above nine outs, shave a few points off.",
        outs7="One warning. {warn}Only multiply by four if you'll see both cards for one price, like when someone is {allin}all in. Otherwise, you'll probably have to pay again.",
        outs8="These four numbers cover most of what you'll see. {f}Flush draw, nine outs. {o}Open-ended straight draw, eight. {v}Two cards higher than the board, six. And a {g}gutshot, where you need one card in the middle of a straight, four.",
    ),
    chapter(
        "Price", "Question two: what does it cost?",
        price1="Now the second question. {q}What's the price?",
        price2="There's {pot}a hundred in the pot. Your opponent {bet}adds fifty. To stay in, {call}you add fifty too. So the final pot is {final}two hundred dollars, and a {quarter}quarter of it came from you.",
        price3="If you paid for a quarter of the pot, you need to {win}win it at least a quarter of the time. That's the entire idea. Players call it {odds}pot odds.",
        price4="So the price is {a}what you have to call, divided by {b}the pot after you call.",
        price5="You win about {twenty}twenty percent of the time. The price is {tfive}twenty-five. You'd be overpaying, so you {fold}fold.",
        price6="Now the smaller bet. {small}Twenty-five, into a final pot of {onefifty}one hundred and fifty. The price drops to about {seventeen}seventeen percent. Same hand, same chances, but now it's a {bargain}bargain. You call.",
        ev1="You can even put a {dollar}dollar amount on it. Take how often you win, times what you win. {minus}Subtract how often you lose, times what you lose. That's called {ev}expected value.",
        ev2="Calling the {big}big bet costs you about eleven dollars on average, every single time you do it. Calling the {small}small one earns you about four.",
        ev3="Most losing players {leak}never notice this. It doesn't feel like losing eleven dollars. It feels like bad luck.",
        price7="Here's the part worth memorizing. {q}A quarter-pot bet needs seventeen percent. {h}Half pot, twenty-five. {f}Full pot, thirty-three. {d}Double the pot, forty.",
        price8="And look at the curve. It {never}never reaches fifty. You don't have to be the favorite to call. You just have to {beat}beat the price.",
    ),
    chapter(
        "Bluffing", "The second way to win",
        bluff1="So far, we've only talked about calling. When you {call}call, there's one way to win. Have the best hand. When you {bet}bet, there are two. You have the best hand, or {they}they fold.",
        bluff2="And people have to fold a lot. Two different cards in your hand will {miss}miss the flop about two times out of three. Most of the time, nobody has much.",
        bluff3="Say you bet fifty into a hundred with {nothing}nothing at all. You're risking {risk}fifty to win a hundred. If they fold more than {third}one time in three, you make money. Your cards {dont}don't even matter.",
        bluff4="Now make that same bet with our {draw}flush draw. When they do call, you still {get}get there one time in five. So how often do they need to fold now? {ten}About one time in ten.",
        bluff5="That's called a {semi}semi-bluff, and it's one of the most useful plays in poker. If you're going to bluff, bluff with hands that can {improve}still get lucky.",
    ),
    chapter(
        "GameTheory", "Why not bluff every time?",
        game1="So why not bluff every time? Because {learn}people adjust.",
        game2="If you {never}never bluff, they fold whenever you bet, and your great hands win almost nothing extra. If you {always}always bluff, they always call. Somewhere in between, there's a {balance}balance.",
        game3="And we can actually see it. {xaxis}This direction is how often you bluff. {yaxis}This direction is how often they call. And the {height}height is your profit.",
        game4="It's shaped like a {saddle}saddle. When they {callmuch}call too much, you climb by bluffing less. When they {foldmuch}fold too much, you climb by bluffing more. And they're always trying to {push}push you back down.",
        game5="But there's {point}one point in the middle where neither of you can do better by changing. The mathematician {jvn}John von Neumann studied exactly this kind of bluffing problem, and it helped launch the whole field of {gt}game theory.",
        game6="At that point, if you bet the full pot, {third}one out of every three of your bets should be a bluff. And look at that number. {same}Thirty-three percent. It's exactly the {price}price you're charging them to call.",
        game7="So here's the practical version. The {bigger}bigger you bet, the more often you can bluff. And real people aren't balanced, so lean the other way. Someone who {nf}never folds? Don't bluff them. Someone who {af}always folds? Bluff them all day.",
    ),
    chapter(
        "Ranges", "What could they have?",
        range1="This next skill separates good players from beginners more than anything else. Beginners ask, {what}what do they have? Good players ask, {could}what could they have?",
        range2="This {grid}grid is every starting hand in poker. {pairs}Pairs run down the diagonal. {suited}Matching suits are above it, {off}mixed suits below. A {set}set of hands on this grid is called a range.",
        range3="Before anything happens, they could have {any}anything. Then they {raise}raise, and most of the weak hands disappear. You raise, and they {reraise}raise again. Now there's {little}almost nothing left.",
        range4="Every bet is {evidence}evidence. You start with everything that's possible, and let each action {rule}cross things out. Mathematicians call this {bayes}Bayesian reasoning. Poker players call it {read}reading hands.",
        range5="And now you can count. Say they'd only do this with {list}aces, kings, or ace-king. There are {six}six ways to be dealt aces, and six ways to be dealt kings. But there are {sixteen}sixteen ways to be dealt ace-king. So ace-king is the {most}most likely hand, even though it's the weakest of the three.",
        range6="If you're holding {queens}pocket queens, that's good news. Against {aa}aces or kings, you only win eighteen percent of the time. But against {ak}ace-king, it's fifty-six. Mix them together, and you get {avg}forty. And now you have a number you can {compare}compare to a price.",
    ),
    chapter(
        "Habits", "Five habits that win",
        habit0="So how do you turn all of this into better play? {five}Five habits, and each one comes straight from the math.",
        habit1="{one}One. Play fewer hands. Fold about {three}three out of every four. Keep the {pairs}pairs, the {big}big cards, and the suited cards that {connect}connect. Strong starting hands make every later decision easier.",
        habit2="{two}Two. Play more hands when you {last}act last. You get to see what everyone else does before you spend a dollar. In an {early}early seat, play maybe fifteen percent of your hands. On the {button}button, forty or more.",
        habit3="{three}Three. When you play, lean toward {bet}betting instead of calling. Betting gives you two ways to win. Calling gives you one.",
        habit4="{four}Four. Never risk too much at once. Remember our {coin}bent coin? This {curve}curve shows how fast your money grows, depending on how much you bet each time. {peak}Ten percent is the best. But bet more than {ruin}twenty percent, and you go broke playing a game you're winning.",
        habit4b="So in poker, don't sit down with more than about {fivep}five percent of your poker money, and never with money you {need}need.",
        habit5="{five}Five. When you're angry, {stop}stop playing. Poker players call it {tilt}tilt. All of this math only works if you keep making the good decision, and nobody does that when they're trying to win their money back.",
    ),
    chapter(
        "FiveSeconds", "Your turn",
        five1="Let's put it together. When someone bets, ask {a}three questions. What {b}could they have? How {c}often will I win? And {d}what's the price? If your chances beat the price, {call}call or raise. If they don't, {fold}fold, unless you think a bluff would work.",
        quiz0="Your turn. Three hands. {pause}Pause if you need to.",
        quiz1="Hand one. You have a {g}gutshot, with {one}one card to come. There's {pot}eighty in the pot, and they bet {bet}twenty.",
        quiz1a="{outs}Four outs, times two, is eight percent. The {price}price is twenty out of a hundred and twenty, about seventeen percent. {fold}Fold.",
        quiz2="Hand two. You're on the {flop}flop, with a flush draw and a straight draw at the {same}same time. That's {fifteen}fifteen outs. There's a {pot}hundred in the pot, and they go {all}all in for a hundred.",
        quiz2a="{times}Fifteen times four is sixty. That's a lot of outs, so shave some off. Call it {fiftyfour}fifty-four percent. The price is {price}thirty-three. {call}That's an easy call.",
        quiz3="Last one, and it's a trick. It's the {river}river. No more cards are coming. You have a {pair}decent pair, and they {bet}bet the full pot. There are no outs to count. So what do you ask?",
        quiz3a="The price is {price}thirty-three percent. So the question is, are they {bluff}bluffing at least one time in three? If you think they are, {call}call. You don't need to be sure. You just need to be right {enough}often enough.",
    ),
    chapter(
        "LongRun", "One very long hand",
        end1="One last thing. Let's go back to where we {start}started, with the small bet. You do the math. Twenty percent chance, {price}seventeen percent price. You {call}call.",
        end2="And the last card is {card}the queen of clubs. You miss. You lose.",
        end3="And you played it {perfect}perfectly.",
        end4="Because you're not playing {one}one hand. You're playing {many}ten thousand of them. And every time you pay less than something is worth, this line {climb}climbs.",
        end5="You can't control the cards. You can control {pay}what you're willing to pay. That's the math behind poker. And it's not a bad way to make {other}any decision you can't be sure about.",
        end6="Here's {sheet}everything on one page. Take a screenshot, and go play.",
    ),
)

BEATS: dict[str, Beat] = {b.id: b for c in CHAPTERS for b in c.beats}
