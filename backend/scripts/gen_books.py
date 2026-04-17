import json
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
OUT = ROOT / "data" / "books.json"

specs = [
    (
        "b001",
        "Pride and Prejudice",
        "Jane Austen",
        "Classic",
        1813,
        "A classic novel of manners examining marriage, class, and character in Regency England.",
        "Elizabeth Bennet is the second of five daughters. She meets the proud Mr. Darcy at a ball, where first impressions lead to misunderstanding before respect and love develop.",
    ),
    (
        "b002",
        "1984",
        "George Orwell",
        "Dystopian",
        1949,
        "A political novel about totalitarian surveillance and thought control.",
        "Winston Smith works at the Ministry of Truth rewriting history. The Party, led by Big Brother, monitors citizens through telescreens and punishes independent thought.",
    ),
    (
        "b003",
        "Sapiens",
        "Yuval Noah Harari",
        "Nonfiction",
        2011,
        "A sweeping history of humankind from the Cognitive Revolution to modern societies.",
        "Harari argues that shared myths and cooperation enabled large-scale human societies. Agriculture, empires, and science shaped the world we inhabit today.",
    ),
    (
        "b004",
        "The Selfish Gene",
        "Richard Dawkins",
        "Science",
        1976,
        "An influential perspective on evolution centered on genes rather than organisms.",
        "Dawkins describes how natural selection acts on replicators. Behaviors can spread if genes that encourage them survive across generations.",
    ),
    (
        "b005",
        "Educated",
        "Tara Westover",
        "Memoir",
        2018,
        "A memoir about growing up without formal schooling and choosing education against family pressure.",
        "The author grows up in rural Idaho with survivalist parents. She enters a classroom for the first time at seventeen and pursues learning at great personal cost.",
    ),
    (
        "b006",
        "The Name of the Wind",
        "Patrick Rothfuss",
        "Fantasy",
        2007,
        "A fantasy bildungsroman following a gifted musician and arcanist recounting his legend.",
        "Kvothe narrates his rise from a traveling performer to a student at a university of magic, seeking knowledge and revenge.",
    ),
    (
        "b007",
        "Thinking, Fast and Slow",
        "Daniel Kahneman",
        "Psychology",
        2011,
        "A summary of decades of research on judgment, decision-making, and cognitive biases.",
        "System 1 is fast and intuitive; System 2 is slow and effortful. Heuristics help us decide but also produce predictable errors.",
    ),
    (
        "b008",
        "The Murder of Roger Ackroyd",
        "Agatha Christie",
        "Mystery",
        1926,
        "A celebrated detective novel featuring Hercule Poirot and an infamous narrative twist.",
        "Poirot retires to a village but is drawn into a case involving blackmail, secrets, and a narrator whose reliability becomes central.",
    ),
    (
        "b009",
        "Project Hail Mary",
        "Andy Weir",
        "Science Fiction",
        2021,
        "A lone astronaut must save Earth using science, ingenuity, and an unexpected alliance.",
        "Ryland Grace wakes with amnesia aboard a spacecraft. He pieces together a mission to stop an astrophage that threatens the sun.",
    ),
    (
        "b010",
        "Atomic Habits",
        "James Clear",
        "Self-Help",
        2018,
        "A practical framework for building good habits through small, consistent changes.",
        "Identity-based habits, environment design, and the four laws make it obvious, attractive, easy, and satisfying to repeat good behaviors.",
    ),
    (
        "b011",
        "The Design of Everyday Things",
        "Don Norman",
        "Design",
        1988,
        "Foundational ideas on usability, affordances, and human-centered product design.",
        "Good design communicates how objects should be used. Errors often arise from poor mappings and unclear feedback, not user failure.",
    ),
    (
        "b012",
        "Deep Work",
        "Cal Newport",
        "Productivity",
        2016,
        "An argument for focused, cognitively demanding work in a distracted world.",
        "Attention is a scarce resource. Rituals, scheduling, and minimizing shallow work protect depth and quality.",
    ),
    (
        "b013",
        "Becoming",
        "Michelle Obama",
        "Biography",
        2018,
        "A memoir tracing family, public service, and life in the White House.",
        "The author reflects on childhood in Chicago, education, career, marriage, and the pressures and purpose of national leadership.",
    ),
    (
        "b014",
        "The Art of Statistics",
        "David Spiegelhalter",
        "Statistics",
        2019,
        "How statistical thinking helps interpret data, uncertainty, and real-world claims.",
        "Probability expresses uncertainty. Models simplify reality; clear communication prevents misinterpretation of risk and evidence.",
    ),
    (
        "b015",
        "Dune",
        "Frank Herbert",
        "Science Fiction",
        1965,
        "Epic politics, ecology, and prophecy on the desert planet Arrakis.",
        "Control of spice melange shapes interstellar politics. Paul Atreides survives betrayal and engages with Fremen culture and destiny.",
    ),
]


def main() -> None:
    books: list[dict] = []
    for sid, title, author, genre, year, desc, passage in specs:
        books.append(
            {
                "id": sid,
                "title": title,
                "author": author,
                "genre": genre,
                "year": year,
                "description": desc,
                "avg_rating_hint": round(4.1 + (abs(hash(sid)) % 8) * 0.05, 2),
                "comprehension_passage": passage,
                "questions": [
                    {
                        "question": "Summarize the main idea of the passage in your own words.",
                        "reference_answer": passage,
                    },
                    {
                        "question": "Who or what is central, and what situation does the passage describe?",
                        "reference_answer": f"The passage focuses on the setup and stakes described for {title}, especially how {passage.split('.')[0]}.",
                    },
                    {
                        "question": "What problem, tension, or question does the passage highlight for the reader?",
                        "reference_answer": passage,
                    },
                ],
            }
        )
    OUT.parent.mkdir(parents=True, exist_ok=True)
    OUT.write_text(json.dumps(books, indent=2), encoding="utf-8")
    print("Wrote", len(books), "books to", OUT)


if __name__ == "__main__":
    main()
