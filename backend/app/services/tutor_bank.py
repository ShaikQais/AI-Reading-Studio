"""Story-specific chapter-end tutor scripts (public-domain titles)."""

from __future__ import annotations

import re

_SCRIPTS: dict[tuple[str, int], dict] = {}


def _add(slug: str, idx: int, payload: dict) -> None:
    _SCRIPTS[(slug, idx)] = payload


_add(
    "pride_and_prejudice",
    0,
    {
        "opening": "You wrapped Chapter I—that opening is basically a comedy sketch about marriage economics. Before you roll on, two quick checks in plain language.",
        "closing": "Beautiful—those beats will pay off all through the novel. Head to Chapter II when you are ready.",
        "turns": [
            {
                "prompt": "Why is Mrs. Bennet so worked up about Netherfield Park being let? What is she actually trying to secure for her daughters?",
                "reference_answer": "A wealthy young bachelor has moved in nearby; Mrs. Bennet wants her daughters introduced and married well because the family’s future depends on advantageous marriages.",
                "hint": "Re-read the famous first sentence: it jokes that a rich single man is automatically considered the ‘property’ of local families with daughters. Mrs. Bennet is acting on that logic.",
                "praise": "Exactly—Netherfield is not just gossip; it is opportunity. Austen is setting up marriage as practical survival, not only romance.",
                "min_similarity": 0.2,
                "must_include_any": ["marry", "marriage", "daughter", "bachelor", "fortune", "wife", "money", "husband"],
            },
            {
                "prompt": "How does Mr. Bennet tease his wife in this chapter—and what does that show about their marriage dynamic?",
                "reference_answer": "He pretends indifference and refuses to promise a visit, then reveals he already saw Bingley; he enjoys provoking Mrs. Bennet while she is urgent and anxious.",
                "hint": "Notice the dialogue beats: she presses for action; he answers minimally and turns her urgency into a joke—then lands a twist.",
                "praise": "Yes—his humor is dry and controlling; her anxiety is loud and forward. That contrast drives a lot of scenes ahead.",
                "min_similarity": 0.18,
                "must_include_any": ["tease", "visit", "bingley", "joke", "provoke", "ignore", "mock", "wit"],
            },
        ],
    },
)

_add(
    "pride_and_prejudice",
    1,
    {
        "opening": "Chapter II done—this is where the household’s ‘campaign’ on Bingley gets moving. Let’s talk motive and manners.",
        "closing": "Great instincts—keep an eye on who actually acts versus who only talks. Chapter III awaits.",
        "turns": [
            {
                "prompt": "Mr. Bennet visits Mr. Bingley without telling his wife first. Why is that visit such a big deal for Mrs. Bennet—and what does Elizabeth’s hat-trimming moment quietly signal?",
                "reference_answer": "Mrs. Bennet needs social access for her daughters; Mr. Bennet’s secrecy frustrates her plan. Elizabeth working on a hat shows domestic life continuing while marital strategy swirls around her.",
                "hint": "Think about information control: who knows what, when—and what Mrs. Bennet thinks ‘fair’ in matchmaking politics.",
                "praise": "Right—this chapter is about leverage and face-saving as much as politeness.",
                "min_similarity": 0.18,
                "must_include_any": ["visit", "daughter", "elizabeth", "lizzy", "hat", "wife", "secret", "bingley"],
            },
            {
                "prompt": "How does Austen use small domestic details (coughing, nerves, teasing) to characterize Kitty, Lydia, and the parents?",
                "reference_answer": "Mrs. Bennet’s nerves are treated as comic; Mr. Bennet weaponizes wit; Kitty’s cough becomes a metaphor for attention-seeking and poor discipline among the younger girls.",
                "hint": "Look at the exchange about Kitty’s coughing—who is performing, who is judging, and who is actually in charge?",
                "praise": "Nice—those little cruelties and habits make the Bennet household feel lived-in, not just argued about.",
                "min_similarity": 0.16,
                "must_include_any": ["kitty", "cough", "nerves", "lydia", "mother", "father", "tease"],
            },
        ],
    },
)

_add(
    "pride_and_prejudice",
    2,
    {
        "opening": "Chapter III finished—this is the assembly-room world: first impressions, pride, and public performance. Two story-forward questions.",
        "closing": "Sharp reading—those first impressions will echo. Continue to Chapter IV when you like.",
        "turns": [
            {
                "prompt": "At the assembly, how does Darcy’s behavior toward Elizabeth differ from Bingley’s—and what impression does it create in the room?",
                "reference_answer": "Bingley is open and friendly; Darcy seems proud, refuses to dance with locals, and slights Elizabeth as not handsome enough to tempt him, which insults her publicly.",
                "hint": "Compare who dances freely versus who stands apart judging the company—especially the line about Elizabeth’s looks.",
                "praise": "Yes—that slight is social violence dressed as taste; it sets their arc in motion.",
                "min_similarity": 0.18,
                "must_include_any": ["darcy", "dance", "proud", "insult", "handsome", "bingley", "assembly"],
            },
            {
                "prompt": "Why might Jane’s gentleness become both a strength and a vulnerability in this marriage market?",
                "reference_answer": "Her modest sweetness attracts Bingley but can be misread as indifference; in a competitive marriage plot, too little self-assertion can leave her exposed.",
                "hint": "Notice how characters read Jane’s quiet warmth—who interprets it generously, who might underestimate it?",
                "praise": "Exactly—Austen often tests whether goodness can survive social misinterpretation.",
                "min_similarity": 0.16,
                "must_include_any": ["jane", "gentle", "quiet", "modest", "bingley", "shy", "kind"],
            },
        ],
    },
)

_add(
    "alice_in_wonderland",
    0,
    {
        "opening": "End of Down the Rabbit-Hole—classic Carroll absurdity. Let’s check what you tracked about Alice’s curiosity and the rules of her world.",
        "closing": "Wonderful—when you are ready, dive into *The Pool of Tears*.",
        "turns": [
            {
                "prompt": "What specifically about the White Rabbit makes Alice follow him—what breaks the ‘normal’ rules of her afternoon?",
                "reference_answer": "The Rabbit worries about being late, talks to itself, and pulls a waistcoat watch from a pocket—ordinary rabbits do not do that, so curiosity overrides caution.",
                "hint": "Focus on clothing, speech, and timekeeping—Carroll stacks impossible details until Alice cannot not chase him.",
                "praise": "Yes—Carroll signals ‘wrong world’ through props and etiquette borrowed from adult life.",
                "min_similarity": 0.18,
                "must_include_any": ["watch", "waistcoat", "late", "pocket", "rabbit", "curious", "talk"],
            },
            {
                "prompt": "How does Carroll describe Alice’s fall down the well, and what does that long fall do for pacing and tone?",
                "reference_answer": "The fall stretches time; Alice talks to herself, inspects shelves and jars, and treats danger like a daydream—tone becomes comic and philosophical rather than scary.",
                "hint": "Think about what she *does* while falling (not just that she falls): shelves, maps, ideas about latitude—what mood does that create?",
                "praise": "Exactly—the fall is a playground for ideas; fear keeps dissolving into wonder.",
                "min_similarity": 0.16,
                "must_include_any": ["fall", "well", "slow", "jar", "shelf", "think", "wonder", "time"],
            },
        ],
    },
)

_add(
    "alice_in_wonderland",
    1,
    {
        "opening": "You finished The Pool of Tears—things get wet, weird, and wonderfully logical-illogical. Two quick checks.",
        "closing": "Lovely—next up is the caucus-race energy of Chapter III.",
        "turns": [
            {
                "prompt": "Why does Alice cry enough to swim in her own tears—what emotional logic is Carroll exaggerating?",
                "reference_answer": "She fluctuates in size and loses control of her body; frustration and fear become huge, literalized as a pool of tears she later must navigate.",
                "hint": "Connect body horror (wrong size) to emotion—what happens when a child’s feelings have nowhere proportional to go?",
                "praise": "Yes—Carroll literalizes overwhelm: feelings become geography.",
                "min_similarity": 0.16,
                "must_include_any": ["cry", "tear", "size", "grow", "shrink", "scared", "swim", "pool"],
            },
            {
                "prompt": "How do the Mouse and Alice misunderstand each other at first, and what comic device does that rely on?",
                "reference_answer": "Alice brings up cats and dogs without realizing how threatening that sounds to a mouse; the comedy is cross-species social blindness and puns.",
                "hint": "Remember what topic accidentally insults the Mouse—and how language (‘nice’ stories) can be dangerous if you forget your audience.",
                "praise": "Right—Carroll uses politeness gone wrong as engine for slapstick and satire.",
                "min_similarity": 0.15,
                "must_include_any": ["mouse", "cat", "dog", "offend", "story", "french", "misunderstand"],
            },
        ],
    },
)

_add(
    "alice_in_wonderland",
    2,
    {
        "opening": "Chapter III down—the caucus-race is peak nonsense-as-structure. Let’s see what you noticed.",
        "closing": "Great—Chapter IV’s bill-business awaits.",
        "turns": [
            {
                "prompt": "What is absurd about the ‘caucus-race’ itself—what rules does it break about competitions and prizes?",
                "reference_answer": "Everyone runs in different directions, stops whenever they like, and nobody wins clearly; the Dodo declares everyone has won and Alice must award comfits as prizes—justice and sport are meaningless.",
                "hint": "Ask yourself: is there a finish line? Is there a fair winner? Who decides the outcome anyway?",
                "praise": "Exactly—Carroll parodies adult institutions by draining them of logic but keeping the ceremony.",
                "min_similarity": 0.16,
                "must_include_any": ["prize", "win", "dodo", "race", "everyone", "nonsense", "confusing"],
            },
            {
                "prompt": "How does Alice’s size problem continue to shape how other creatures treat her in this chapter?",
                "reference_answer": "Creatures argue with her as if she is a peer politician one moment and a clumsy giant the next; scale shifts keep altering social power.",
                "hint": "Watch who scolds her and why—especially when wet bodies and drying debates get involved.",
                "praise": "Yes—identity in Wonderland is unstable because scale and species keep rewriting etiquette.",
                "min_similarity": 0.14,
                "must_include_any": ["big", "small", "dry", "mouse", "argue", "creature"],
            },
        ],
    },
)

_add(
    "wizard_of_oz",
    0,
    {
        "opening": "You survived The Cyclone—Baum’s Kansas grayness vs Oz-color is the whole thesis. Two questions about stakes and setting.",
        "closing": "When you are ready, meet the Munchkins in Chapter II.",
        "turns": [
            {
                "prompt": "Describe how the cyclone is experienced from inside the house—what does Dorothy do, and why does the hole in the floor matter?",
                "reference_answer": "The house spins in the wind; Dorothy climbs into bed with Toto, the bed travels through the air, and the cyclone opens a hole so she falls toward the floor but is carried along safely in the storm.",
                "hint": "Track Dorothy’s movement: bed, sleep, falling sensation, and how the house becomes a vehicle.",
                "praise": "Yes—the house is both shelter and ship; Baum makes domestic space magical.",
                "min_similarity": 0.16,
                "must_include_any": ["bed", "spin", "house", "hole", "wind", "storm", "toto", "sleep"],
            },
            {
                "prompt": "What kind of life do Uncle Henry and Aunt Em lead before the storm, and how does Baum’s description color the story’s emotional palette?",
                "reference_answer": "Kansas life is gray, harsh, and joyless; Aunt Em was once cheerful but the prairie dulled her, and the landscape makes hope feel thin—so escape to Oz feels necessary.",
                "hint": "Look at the repeated words about color and emotion in the opening pages—what has the prairie done to Aunt Em?",
                "praise": "Exactly—Baum wants you to *feel* why Oz must be brighter than Kansas.",
                "min_similarity": 0.15,
                "must_include_any": ["gray", "kansas", "prairie", "sad", "aunt", "uncle", "dull", "farm"],
            },
        ],
    },
)

_add(
    "wizard_of_oz",
    1,
    {
        "opening": "Chapter II complete—the Munchkins and the Good Witch reframe Dorothy’s ‘accident’ as destiny. Two questions.",
        "closing": "Onward to the Scarecrow rescue in Chapter III.",
        "turns": [
            {
                "prompt": "Who is the Wicked Witch of the East, and what does Dorothy’s house do to her—why is that important to the plot?",
                "reference_answer": "She rules the Munchkins cruelly; Dorothy’s falling house kills her, freeing the people and putting Dorothy in conflict with the surviving Wicked Witch of the West.",
                "hint": "Think about what the Munchkins celebrate when they see the silver shoes—and who used to own them.",
                "praise": "Right—Dorothy arrives as accidental liberator, not as a trained hero.",
                "min_similarity": 0.16,
                "must_include_any": ["house", "crush", "witch", "east", "dead", "munchkin", "silver", "shoe"],
            },
            {
                "prompt": "What guidance does the Good Witch of the North give Dorothy about reaching the Wizard—and what does that tell you about Oz’s politics?",
                "reference_answer": "She sends Dorothy along the yellow brick road to the Emerald City, suggesting the Wizard may help; power is centralized and witches divide territories, so travel is dangerous but purposeful.",
                "hint": "Remember the road’s color and destination—who supposedly holds answers in the capital?",
                "praise": "Yes—Oz is a map of alliances and threats; Dorothy is handed a quest-line.",
                "min_similarity": 0.15,
                "must_include_any": ["emerald", "wizard", "road", "yellow", "brick", "city", "north"],
            },
        ],
    },
)

_add(
    "wizard_of_oz",
    2,
    {
        "opening": "Chapter III finished—Dorothy meets the Scarecrow and the story’s ‘brains vs belief’ theme shows up. Two questions.",
        "closing": "Great—Chapter IV’s forest road is next.",
        "turns": [
            {
                "prompt": "Why does the Scarecrow think he needs brains, and how does Dorothy respond to him emotionally?",
                "reference_answer": "He believes he is foolish because he was made to scare crows but cannot scare them; Dorothy sympathizes and invites him to seek wisdom with her in the Emerald City.",
                "hint": "Listen to his self-image versus what he actually does in conversation—does he sound brainless?",
                "praise": "Exactly—Baum sets up irony: the Scarecrow talks like a philosopher while claiming emptiness.",
                "min_similarity": 0.15,
                "must_include_any": ["scarecrow", "brain", "fool", "crow", "dorothy", "help", "friend"],
            },
            {
                "prompt": "How does Dorothy free the Scarecrow from the pole—what does that small action show about her character?",
                "reference_answer": "She turns him on the pole until his threads loosen; she acts practically and kindly without needing permission, showing initiative and compassion.",
                "hint": "It is a physical puzzle solved by patience—what kind of hero solves problems that way?",
                "praise": "Yes—Dorothy’s heroism is hands-on decency, not speeches.",
                "min_similarity": 0.14,
                "must_include_any": ["pole", "turn", "free", "thread", "help", "kind"],
            },
        ],
    },
)


def _default_script(chapter_title: str, chapter_text: str) -> dict:
    snippet = re.sub(r"\s+", " ", chapter_text[:1200]).strip()
    return {
        "opening": f"You finished “{chapter_title.strip()}”. Before you continue, let’s chat like you’re telling a friend what mattered.",
        "closing": "Nice reflection—open the next chapter whenever you want.",
        "turns": [
            {
                "prompt": "What single moment or idea from this chapter would you explain to someone who hasn’t read it—and why does it change what happens next?",
                "reference_answer": snippet,
                "hint": "Skim the last few pages you read: pick a concrete scene, choice, or revelation—not a vague moral.",
                "praise": "That connects to the text—keep carrying that thread forward as you read on.",
                "min_similarity": 0.12,
                "must_include_any": [],
            },
            {
                "prompt": "Which character choice surprised you (or frustrated you), and what would you ask that character if you could?",
                "reference_answer": "The chapter hinges on motives—jealousy, kindness, ambition, fear—and those motives push the next events; naming a character and a choice shows you tracked causality.",
                "hint": "Name a character and a specific action—not just ‘the plot moved.’",
                "praise": "Good—engaged readers argue with characters; that keeps you sharp for the next chapter.",
                "min_similarity": 0.1,
                "must_include_any": [],
            },
        ],
    }


def get_script_for_chapter(slug: str, chapter_index: int, chapter_title: str, chapter_text: str) -> dict:
    if (slug, chapter_index) in _SCRIPTS:
        return _SCRIPTS[(slug, chapter_index)]
    return _default_script(chapter_title, chapter_text)
