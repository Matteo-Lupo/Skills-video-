# Timing v2 — qui parle et quand

Durée 5:15.0 · débit visé ≈ 188 mots/min

| Début | Fin | Qui | Plan | Réplique |
|---|---|---|---|---|
| 0:00.4 | 0:01.6 | Nathan | v_nathan_intro | March 1971. |
| 0:02.4 | 0:05.9 | Nathan | ↳ | Imagine you are the editor of The New York Times. |
| 0:06.4 | 0:10.9 | Nathan | v_pages | One of your journalists brings you 7,000 secret pages about the Vietnam War. |
| 0:11.4 | 0:16.8 | Nathan | v_truth | These documents reveal that the American government has not always told the truth about the war. |
| 0:17.3 | 0:21.1 | Nathan | v_decision | You have a big decision to make. Should you publish them? |
| 0:21.9 | 0:26.0 | Nathan | v_dilemma | On one hand, the public has the right to know the truth. |
| 0:26.3 | 0:32.9 | Nathan | ↳ | But on the other hand, the government could sue you. You could lose money or even be stopped from publishing. |
| 0:33.2 | 0:35.0 | Nathan | ↳ | So, what do you do? |
| 0:36.0 | 0:37.2 | Nathan | v_lets_publish_nyt | Let's publish! |
| 0:39.2 | 0:40.7 | Matteo | v_furious | The government is furious! |
| 0:41.0 | 0:43.8 | Matteo | ↳ | President Richard Nixon wants to stop the newspapers. |
| 0:44.3 | 0:48.4 | Matteo | v_court_nyt | He takes The New York Times to court to prevent further publication. |
| 0:48.9 | 0:50.8 | Matteo | v_but_then | But then, something interesting happens. |
| 0:51.9 | 0:55.1 | Matteo | v_post | The Washington Post decides to publish the documents too! |
| 0:55.3 | 0:59.1 | Matteo | ↳ | And it knows exactly what happened to The New York Times. |
| 0:59.6 | 1:01.5 | Matteo | v_risk | Still, it takes the risk. |
| 1:02.8 | 1:04.7 | Noah | v_noah_intro | Why should we stay silent? |
| 1:04.9 | 1:08.1 | Noah | ↳ | The public deserves to know the truth. Let's publish! |
| 1:09.2 | 1:10.4 | Celia | v_wait | But wait! |
| 1:12.0 | 1:16.1 | Celia | v_questions | Why would newspapers publish if they know they could face a lawsuit? |
| 1:16.4 | 1:20.8 | Celia | ↳ | And why would the President sue them if he could lose in court? |
| 1:21.3 | 1:24.8 | Celia | v_both_sides | Both sides have something to gain and something to lose. |
| 1:26.3 | 1:29.4 | Celia | v_chess | To understand their decisions, we created a sequential game. |
| 1:29.7 | 1:37.0 | Celia | ↳ | In this game, each player makes a decision, one after another, like a chess game, knowing that the opponent has played before. |
| 1:37.5 | 1:39.1 | Celia | v_question | Our question is simple. |
| 1:39.5 | 1:49.3 | Celia | ↳ | How certain must Nixon and the two newspapers be that they win in court so that the story goes as it really is, the newspapers publishing and Nixon suing them? |
| 1:49.9 | 1:51.7 | Celia | v_see_how | Let's see how it works! |
| 1:53.1 | 1:57.2 | Celia | v_tree | First, The New York Times decides whether to publish or stay silent. |
| 1:57.4 | 2:01.2 | Celia | ↳ | If it publishes, the President decides whether to sue or not. |
| 2:01.5 | 2:06.5 | Celia | ↳ | Then, The Washington Post makes its decision. It also chooses between publishing and staying silent. |
| 2:06.8 | 2:10.2 | Celia | ↳ | If the Post publishes, the government can sue it too. |
| 2:10.7 | 2:15.5 | Celia | v_compare_np | Each newspaper compares the reward from publishing with the possible cost of a lawsuit. |
| 2:15.7 | 2:20.5 | Celia | ↳ | The President also compares the benefits and costs of taking the newspapers to court. |
| 2:21.0 | 2:26.7 | Celia | v_two_courts | Note that there are two courts: one for the Times, and the Supreme Court for the Post. |
| 2:27.2 | 2:34.2 | Celia | v_fifty | In 1971, nobody could predict the judges, so let's assume that the government has a 50% chance of winning each case. |
| 2:34.8 | 2:37.6 | Matteo | v_solve_tree | Now, let's solve the game step by step. |
| 2:37.8 | 2:44.5 | Matteo | ↳ | We start from the end: the President's last decision, then the Post's, and we go back to the first move. |
| 2:44.7 | 2:51.7 | Matteo | ↳ | This is called backward induction: each player anticipates its chances of winning in court and what the others will do next. |
| 2:52.2 | 2:55.7 | Matteo | v_pres_gain | The President has a lot to gain if he wins. |
| 2:56.2 | 3:02.2 | Matteo | v_sue_both | So, even with an equal chance of winning or losing, he decides to take both newspapers to court. |
| 3:02.8 | 3:08.5 | Matteo | v_np_compare | Knowing this, the newspapers compare: publishing brings a big reward, while the legal risk is relatively small. |
| 3:08.7 | 3:10.6 | Matteo | ↳ | So, they publish it anyway. |
| 3:11.4 | 3:15.5 | Matteo | v_equilibrium | The final result? Both newspapers publish, and government sues both of them. |
| 3:15.8 | 3:17.9 | Matteo | ↳ | Just like in the real story! |
| 3:19.0 | 3:21.5 | Nathan | v_always | But is this result always the same? |
| 3:22.0 | 3:23.9 | Nathan | ↳ | We tested three different situations. |
| 3:25.0 | 3:28.7 | Nathan | v_sit1 | First: What if government has a much better chance of winning? |
| 3:29.5 | 3:31.3 | Nathan | v_sit1_graph | The newspapers become more careful. |
| 3:31.6 | 3:36.6 | Nathan | ↳ | If they think losing the case is almost certain, they may decide not to publish. |
| 3:37.2 | 3:41.6 | Nathan | v_sit1_lesson | This shows that newspapers are willing to take risks, but not unlimited risks. |
| 3:42.4 | 3:45.2 | Celia | v_sit2 | Second: What if the story is less important? |
| 3:46.9 | 3:49.7 | Celia | v_small_reward | Imagine that publishing brings a much smaller reward. |
| 3:50.0 | 3:53.4 | Celia | ↳ | Now, the risk of a lawsuit becomes much more important. |
| 3:54.0 | 3:57.7 | Celia | v_sit2_graph | Even a moderate legal risk could stop the newspapers from publishing. |
| 3:58.3 | 4:03.7 | Celia | v_big_small | So, a big story is worth taking risks for, but a smaller story may not be. |
| 4:04.5 | 4:07.0 | Noah | v_sit3 | Third: What if lawsuits become more expensive? |
| 4:09.0 | 4:13.4 | Noah | v_costs | If lawsuits become very expensive for newspapers, they may decide to stay silent. |
| 4:13.7 | 4:17.4 | Noah | ↳ | But what if lawsuits also become very expensive for the government? |
| 4:18.0 | 4:21.8 | Noah | v_not_worth | Then the President may decide that suing is not worth it. |
| 4:22.3 | 4:25.4 | Noah | v_freely | And without this threat, newspapers can publish more freely. |
| 4:26.5 | 4:28.7 | Celia | v_dialogue | So, why did the newspapers publish? |
| 4:28.9 | 4:31.7 | Nathan | ↳ | Because the story was too important to ignore. |
| 4:32.0 | 4:35.4 | Matteo | ↳ | And because the possible rewards were greater than the risks. |
| 4:35.7 | 4:37.5 | Noah | ↳ | Why did the government sue? |
| 4:37.8 | 4:43.1 | Nathan | ↳ | Because Nixon still had something to gain, even if he was not sure he would win. |
| 4:43.4 | 4:45.5 | Celia | ↳ | And what happened in real life? |
| 4:46.4 | 4:50.8 | Matteo | v_verdict | On June 30, 1971, the Supreme Court ruled in favour of the newspapers. |
| 4:51.3 | 4:52.6 | Noah | v_press_won | The press won! |
| 4:54.8 | 4:59.9 | Noah | v_lesson | So, our main lesson is simple: newspapers did not publish only because they were brave. |
| 5:00.1 | 5:02.3 | Noah | ↳ | It was also a rational decision. |
| 5:02.9 | 5:06.0 | Noah | v_range | So, when was the real story the logical result? |
| 5:06.2 | 5:10.6 | Noah | ↳ | Whenever the government had a reasonable chance of winning: a very wide range. |
