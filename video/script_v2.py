# -*- coding: utf-8 -*-
"""Script v2 (anglais, 4 personnages). who = qui parle ; scene = plan visuel (None = suite du plan)."""


def L(who, text, scene=None, pause=0.0, mood=None):
    return dict(who=who, text=text, scene=scene, pause=pause, mood=mood)


CHAPTERS = ["Introduction", "The game", "Results", "Conclusion"]

LINES = [
    # ---------------- INTRODUCTION — Nathan, éditeur du NYT
    L("nathan", "March 1971.", "v_title", pause=0.6),
    L("nathan", "Imagine you are the editor of The New York Times.", "v_nathan_intro"),
    L("nathan", "One of your journalists brings you 7,000 secret pages about the Vietnam War.", "v_pages"),
    L("nathan", "These documents reveal that the American government has not always told the truth about the war.",
      "v_truth"),
    L("nathan", "You have a big decision to make. Should you publish them?", "v_decision", pause=0.3),
    L("nathan", "On one hand, the public has the right to know the truth.", "v_dilemma"),
    L("nathan", "But on the other hand, the government could sue you. You could lose money or even be stopped "
                "from publishing.", None),
    L("nathan", "So, what do you do?", "v_what", pause=0.4),
    L("nathan", "Let's publish!", "v_lets_publish_nyt", pause=0.6, mood="happy"),
    # ---------------- Matteo, narrateur
    L("matteo", "The government is furious!", "v_furious"),
    L("matteo", "President Richard Nixon wants to stop the newspapers.", "v_nixon"),
    L("matteo", "He takes The New York Times to court to prevent further publication.", "v_court_nyt"),
    L("matteo", "But then, something interesting happens.", "v_but_then", pause=0.3),
    L("matteo", "The Washington Post decides to publish the documents too!", "v_post"),
    L("matteo", "And it knows exactly what happened to The New York Times.", "v_post_knows"),
    L("matteo", "Still, it takes the risk.", "v_risk", pause=0.4),
    # ---------------- Noah, éditeur du WP
    L("noah", "Why should we stay silent?", "v_noah_intro"),
    L("noah", "The public deserves to know the truth. Let's publish!", None, pause=0.6, mood="happy"),

    # ---------------- CORPS — Célia
    L("celia", "But wait!", "v_wait", pause=0.3),
    L("celia", "Why would newspapers publish if they know they could face a lawsuit?", "v_q1"),
    L("celia", "And why would the President sue them if he could lose in court?", "v_q2"),
    L("celia", "Both sides have something to gain and something to lose.", "v_both_sides"),
    L("celia", "To understand their decisions, we created a sequential game.", "v_seq_game"),
    L("celia", "In this game, each player makes a decision, one after another, like a chess game, knowing that "
               "the opponent has played before.", "v_chess"),
    L("celia", "Our question is simple.", "v_question", pause=0.2),
    L("celia", "How certain must Nixon and the two newspapers be that they win in court so that the story goes "
               "as it really is, the newspapers publishing and Nixon suing them?", None),
    L("celia", "Let's see how it works!", "v_see_how", pause=0.3, mood="happy"),
    L("celia", "First, The New York Times decides whether to publish or stay silent.", "v_tree"),
    L("celia", "If it publishes, the President decides whether to sue or not.", None),
    L("celia", "Then, The Washington Post makes its decision. It also chooses between publishing and staying "
               "silent.", None),
    L("celia", "If the Post publishes, the government can sue it too.", None),
    L("celia", "Each newspaper compares the reward from publishing with the possible cost of a lawsuit.",
      "v_compare_np"),
    L("celia", "The President also compares the benefits and costs of taking the newspapers to court.",
      "v_compare_pres"),
    L("celia", "Note that there are two courts: one for the Times, and the Supreme Court for the Post.",
      "v_two_courts"),
    L("celia", "In 1971, nobody could predict the judges, so let's assume that the government has a 50% chance "
               "of winning each case.", "v_fifty"),
    # ---------------- Matteo — résolution
    L("matteo", "Now, let's solve the game step by step.", "v_solve"),
    L("matteo", "We start from the end: the President's last decision, then the Post's, and we go back to the "
                "first move.", "v_backward"),
    L("matteo", "This is called backward induction: each player anticipates its chances of winning in court and "
                "what the others will do next.", "v_bi_title"),
    L("matteo", "The President has a lot to gain if he wins.", "v_pres_gain"),
    L("matteo", "So, even with an equal chance of winning or losing, he decides to take both newspapers to "
                "court.", "v_sue_both"),
    L("matteo", "Knowing this, the newspapers compare: publishing brings a big reward, while the legal risk is "
                "relatively small.", "v_np_compare"),
    L("matteo", "So, they publish it anyway.", None, pause=0.3),
    L("matteo", "The final result? Both newspapers publish, and government sues both of them.", "v_equilibrium"),
    L("matteo", "Just like in the real story!", "v_real_story", pause=0.5, mood="happy"),

    # ---------------- RÉSULTATS — Nathan, Célia, Noah
    L("nathan", "But is this result always the same?", "v_always", pause=0.3),
    L("nathan", "We tested three different situations.", "v_three"),
    L("nathan", "First: What if government has a much better chance of winning?", "v_sit1"),
    L("nathan", "The newspapers become more careful.", "v_sit1_graph"),
    L("nathan", "If they think losing the case is almost certain, they may decide not to publish.", None),
    L("nathan", "This shows that newspapers are willing to take risks, but not unlimited risks.", "v_sit1_lesson",
      pause=0.3),
    L("celia", "Second: What if the story is less important?", "v_sit2"),
    L("celia", "Imagine that publishing brings a much smaller reward.", "v_small_reward"),
    L("celia", "Now, the risk of a lawsuit becomes much more important.", None),
    L("celia", "Even a moderate legal risk could stop the newspapers from publishing.", "v_sit2_graph"),
    L("celia", "So, a big story is worth taking risks for, but a smaller story may not be.", "v_big_small",
      pause=0.3),
    L("noah", "Third: What if lawsuits become more expensive?", "v_sit3"),
    L("noah", "If lawsuits become very expensive for newspapers, they may decide to stay silent.", "v_costs"),
    L("noah", "But what if lawsuits also become very expensive for the government?", None),
    L("noah", "Then the President may decide that suing is not worth it.", "v_not_worth"),
    L("noah", "And without this threat, newspapers can publish more freely.", "v_freely", pause=0.5),

    # ---------------- CONCLUSION — dialogue
    L("celia", "So, why did the newspapers publish?", "v_dialogue"),
    L("nathan", "Because the story was too important to ignore.", None),
    L("matteo", "And because the possible rewards were greater than the risks.", None),
    L("noah", "Why did the government sue?", None),
    L("nathan", "Because Nixon still had something to gain, even if he was not sure he would win.", None),
    L("celia", "And what happened in real life?", None, pause=0.3),
    L("matteo", "On June 30, 1971, the Supreme Court ruled in favour of the newspapers.", "v_verdict"),
    L("noah", "The press won!", "v_press_won", pause=0.4, mood="happy"),
    L("noah", "So, our main lesson is simple: newspapers did not publish only because they were brave.",
      "v_lesson"),
    L("noah", "It was also a rational decision.", None),
    L("noah", "So, when was the real story the logical result?", "v_range"),
    L("noah", "Whenever the government had a reasonable chance of winning: a very wide range.", None, pause=3.5),
]

CHAPTER_START = [0, 18, 44, 60]
