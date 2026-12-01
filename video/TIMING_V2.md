# Timing v2 — qui parle et quand

Durée 5:10.0 · débit visé ≈ 181 mots/min

| Début | Fin | Qui | Plan | Réplique |
|---|---|---|---|---|
| 0:00.4 | 0:01.6 | Nathan | v_nathan_intro | March 1971. |
| 0:02.4 | 0:06.0 | Nathan | ↳ | Imagine you are the editor of The New York Times. |
| 0:06.6 | 0:11.1 | Nathan | v_pages | One of your journalists brings you 7,000 secret pages about the Vietnam War. |
| 0:11.7 | 0:17.2 | Nathan | v_truth | These documents reveal that the American government has not always told the truth about the war. |
| 0:17.8 | 0:21.6 | Nathan | v_decision | You have a big decision to make. Should you publish them? |
| 0:22.5 | 0:26.7 | Nathan | v_dilemma | On one hand, the public has the right to know the truth. |
| 0:27.0 | 0:33.8 | Nathan | ↳ | But on the other hand, the government could sue you. You could lose money or even be stopped from publishing. |
| 0:34.1 | 0:36.0 | Nathan | ↳ | So, what do you do? |
| 0:36.9 | 0:38.1 | Nathan | v_lets_publish_nyt | Let's publish! |
| 0:40.1 | 0:41.7 | Matteo | v_furious | The government is furious! |
| 0:42.0 | 0:44.8 | Matteo | ↳ | President Richard Nixon wants to stop the newspapers. |
| 0:45.4 | 0:49.6 | Matteo | v_court_nyt | He takes The New York Times to court to prevent further publication. |
| 0:50.2 | 0:52.1 | Matteo | v_but_then | But then, something interesting happens. |
| 0:53.2 | 0:56.4 | Matteo | v_post | The Washington Post decides to publish the documents too! |
| 0:56.6 | 1:00.5 | Matteo | ↳ | And it knows exactly what happened to The New York Times. |
| 1:01.1 | 1:03.0 | Matteo | v_risk | Still, it takes the risk. |
| 1:04.3 | 1:06.2 | Noah | v_noah_intro | Why should we stay silent? |
| 1:06.4 | 1:09.7 | Noah | ↳ | The public deserves to know the truth. Let's publish! |
| 1:10.8 | 1:12.0 | Celia | v_wait | But wait! |
| 1:13.6 | 1:17.8 | Celia | v_questions | Why would newspapers publish if they know they could face a lawsuit? |
| 1:18.1 | 1:22.6 | Celia | ↳ | And why would the President sue them if he could lose in court? |
| 1:23.2 | 1:26.7 | Celia | v_both_sides | Both sides have something to gain and something to lose. |
| 1:28.2 | 1:31.4 | Celia | v_chess | To understand their decisions, we created a sequential game. |
| 1:31.7 | 1:39.2 | Celia | ↳ | In this game, each player makes a decision, one after another, like a chess game, knowing that the opponent has played before. |
| 1:39.7 | 1:41.3 | Celia | v_question | Our question is simple. |
| 1:41.8 | 1:51.9 | Celia | ↳ | How certain must Nixon and the two newspapers be that they win in court so that the story goes as it really is, the newspapers publishing and Nixon suing them? |
| 1:52.5 | 1:54.4 | Celia | v_see_how | Let's see how it works! |
| 1:55.7 | 1:59.9 | Celia | v_tree | First, The New York Times decides whether to publish or stay silent. |
| 2:00.2 | 2:04.0 | Celia | ↳ | If it publishes, the President decides whether to sue or not. |
| 2:04.3 | 2:09.5 | Celia | ↳ | Then, The Washington Post makes its decision. It also chooses between publishing and staying silent. |
| 2:09.8 | 2:13.3 | Celia | ↳ | If the Post publishes, the government can sue it too. |
| 2:13.9 | 2:18.7 | Celia | v_compare_np | Each newspaper compares the reward from publishing with the possible cost of a lawsuit. |
| 2:19.0 | 2:23.9 | Celia | ↳ | The President also compares the benefits and costs of taking the newspapers to court. |
| 2:24.4 | 2:30.3 | Celia | v_two_courts | Note that there are two courts: one for the Times, and the Supreme Court for the Post. |
| 2:30.9 | 2:38.0 | Celia | v_fifty | In 1971, nobody could predict the judges, so let's assume that the government has a 50% chance of winning each case. |
| 2:38.6 | 2:41.5 | Matteo | v_solve_tree | Now, let's solve the game step by step. |
| 2:41.7 | 2:48.6 | Matteo | ↳ | We start from the end: the President's last decision, then the Post's, and we go back to the first move. |
| 2:48.9 | 2:56.1 | Matteo | ↳ | This is called backward induction: each player anticipates its chances of winning in court and what the others will do next. |
| 2:56.6 | 3:00.2 | Matteo | v_pres_gain | The President has a lot to gain if he wins. |
| 3:00.7 | 3:06.9 | Matteo | v_sue_both | So, even with an equal chance of winning or losing, he decides to take both newspapers to court. |
| 3:07.5 | 3:13.3 | Matteo | v_np_compare | Knowing this, the newspapers compare: publishing brings a big reward, while the legal risk is relatively small. |
| 3:13.6 | 3:15.5 | Matteo | ↳ | So, they publish it anyway. |
| 3:16.3 | 3:20.6 | Matteo | v_equilibrium | The final result? Both newspapers publish, and government sues both of them. |
| 3:20.8 | 3:23.1 | Matteo | ↳ | Just like in the real story! |
| 3:24.1 | 3:26.7 | Nathan | v_always | But is this result always the same? |
| 3:27.2 | 3:29.1 | Nathan | ↳ | We tested three different situations. |
| 3:30.1 | 3:34.0 | Nathan | v_sit1 | First: What if government has a much better chance of winning? |
| 3:34.6 | 3:36.5 | Nathan | v_sit1_graph | The newspapers become more careful. |
| 3:36.8 | 3:42.0 | Nathan | ↳ | If they think losing the case is almost certain, they may decide not to publish. |
| 3:42.5 | 3:47.1 | Nathan | v_sit1_lesson | This shows that newspapers are willing to take risks, but not unlimited risks. |
| 3:47.9 | 3:50.8 | Celia | v_sit2 | Second: What if the story is less important? |
| 3:52.4 | 3:55.3 | Celia | v_small_reward | Imagine that publishing brings a much smaller reward. |
| 3:55.6 | 3:59.1 | Celia | ↳ | Now, the risk of a lawsuit becomes much more important. |
| 3:59.7 | 4:03.6 | Celia | v_sit2_graph | Even a moderate legal risk could stop the newspapers from publishing. |
| 4:04.1 | 4:09.7 | Celia | v_big_small | So, a big story is worth taking risks for, but a smaller story may not be. |
| 4:10.5 | 4:13.1 | Noah | v_sit3 | Third: What if lawsuits become more expensive? |
| 4:15.0 | 4:19.6 | Noah | v_costs | If lawsuits become very expensive for newspapers, they may decide to stay silent. |
| 4:20.6 | 4:22.8 | Celia | v_dialogue | So, why did the newspapers publish? |
| 4:23.1 | 4:26.0 | Nathan | ↳ | Because the story was too important to ignore. |
| 4:26.2 | 4:29.8 | Matteo | ↳ | And because the possible rewards were greater than the risks. |
| 4:30.0 | 4:31.9 | Noah | ↳ | Why did the government sue? |
| 4:32.2 | 4:37.7 | Nathan | ↳ | Because Nixon still had something to gain, even if he was not sure he would win. |
| 4:38.0 | 4:40.2 | Celia | ↳ | And what happened in real life? |
| 4:41.1 | 4:45.6 | Matteo | v_verdict | On June 30, 1971, the Supreme Court ruled in favour of the newspapers. |
| 4:46.2 | 4:47.4 | Noah | v_press_won | The press won! |
| 4:49.7 | 4:54.9 | Noah | v_lesson | So, our main lesson is simple: newspapers did not publish only because they were brave. |
| 4:55.1 | 4:57.4 | Noah | ↳ | It was also a rational decision. |
| 4:57.6 | 5:00.8 | Noah | ↳ | So, when was the real story the logical result? |
| 5:01.1 | 5:05.6 | Noah | ↳ | Whenever the government had a reasonable chance of winning: a very wide range. |
