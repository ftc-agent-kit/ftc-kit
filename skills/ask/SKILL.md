---
name: ask
description: Answer an FTC programmer's question with citations, changing no code. Covers game rules and scoring, Team Updates and Q&A, whether something is allowed, Part specs, and how a library call is used. Use when a student asks 'is this legal', 'what does rule G304 say', 'how many points is a park worth', 'what is the encoder resolution of this motor' or 'what does Pedro's Follower do'.
---

# Ask

Ask answers a question from the Corpus and cites its Source. It changes no code. It writes no award or portfolio material. Tell the team the Kit does not cover it. A question about what the manual says on awards or advancement is a rules question.

Of the Groundwork, Ask needs only its "Library lookups", "Signing in" and "Kit updates" parts.

## Search

1. Read the `groundwork` skill of `ftc-kit` and follow the parts that apply.
2. Call `list_sources` if you have not this session. Note the manual's revision and the date the Q&A was last saved.
3. Pick the scope from the question:
   - Rules, scoring, Team Updates, Q&A and "is this allowed" go to `manual`.
   - A library call goes to that library at the repo's Version Line, as the Groundwork's "Library lookups" part says.
   - A Part's spec goes to `parts`.
   - A general FTC concept goes to `gm0`.
   - A question that spans two scopes gets one search in each.
4. Call `search_corpus`. Use `kind` to narrow a search when it helps, such as `qa` for Q&A answers or `api-class` for a library class. `list_sources` lists the kinds for each scope.
5. The Entries it returns are candidates, not answers. Read them and check that one answers the question. Call `get_entry` for any Entry you need whole.
6. If none answers it, reword the query in the Source's own terms and search again, up to two more times.

## Answer a rules question

1. For each rule in the answer, open the Q&As its Entry lists that bear on the question.
2. Write the answer in this order:
   1. The deciding sentence of the rule, quoted word for word.
   2. What it means, in plain words.
   3. The citation, with the rule number, the manual revision and the link, such as `G304 (Competition Manual, TU12)`.
3. If a Q&A narrows the rule, lead with the Q&A's reading and cite both.
4. Asked whether something is allowed, say plainly whether it fits the rule as written. Only when the rule's text does not settle it, add that the referees decide and that the team can ask on the official Q&A.
5. End with the manual revision and the date the Q&A was last saved. The Corpus can lag a new Team Update. Say that the Competition Manual itself is the final authority.

The Corpus holds only the current revision of the manual. Never say what a rule used to be.

## Answer a library or Part question

Cite the Source, its Version Line and the link. Say when the text is a Digest and not the original.

## When the Corpus has nothing

- **Rules, scoring, Team Updates and Q&A.** Never answer from memory and never search the web. Your memory of FTC rules is from past seasons. Say what you searched for, that the Kit found nothing, and that the team can ask on the official Q&A.
- **Libraries, Parts and general FTC knowledge.** You may search the web. Label that answer "from the web, not from the Kit".

If the Kit's tools cannot be reached, even after the Groundwork's "Signing in" part, a rules question gets no answer. Say so.

## Finish

End with two parts, not the Groundwork's four:

1. The answer, with its citations. When you quote an Entry's text, give the credit and licence line the Entry carries.
2. Anything you assumed or did not find.
