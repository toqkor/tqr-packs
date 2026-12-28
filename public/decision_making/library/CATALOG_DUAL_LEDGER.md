---
type: Reference
title: Decision-Making Literature Dual Ledger Catalog
description: Complete Dual Ledger (grouped summary + full untruncated alphabetical register) for all 22 open-access decision-making PDFs and converted Markdowns, plus enterprise markdown sync status.
tags: [decision-making, dual-ledger, catalog, open-access]
status: stable
generated: { by: "agent:lit-harvester", at: "2026-12-11T12:16:00Z" }
---

# Decision-Making Literature — Dual Ledger Catalog

- **Corpus Root:** `${USER_HOME}/ideation/literatura/decision-making/`
- **PDF Directory:** `${USER_HOME}/ideation/literatura/decision-making/pdf/`
- **Total Open-Access Works:** 22 verified PDFs (100% `%PDF` magic-byte & `>30KB` verified) and 22 converted `.md` files (PyMuPDF `fitz`).
- **enterprise Markdown Sync:** 89 / 89 `.md` files synced from `${TQR_PACKS_ROOT}/enterprise/library/converted_md/` to `${USER_HOME}/ideation/literatura/enterprise/markdown/` via `shutil.copy2`.

---

## (a) Grouped Summary

| Group | Count | Total Pages | Core Focus |
| :--- | :---: | :---: | :--- |
| **1. Foundational Textbooks & Uncertainty Quantification** | 5 | 1,403 | MDP/RL foundations, bandit regret theory, distribution-free conformal prediction & risk control |
| **2. Agentic & LLM Decision-Making Architectures (2022–2023)** | 7 | 158 | Synergized reasoning-acting (ReAct), tree/MCTS planning (ToT, RAP, LATS), verbal RL (Reflexion), debate, generative agents |
| **3. Formal Decision Theory, Active Inference & Ergodicity** | 5 | 145 | Functional Decision Theory (FDT), Expected Free Energy (EFE) & discrete active inference, non-ergodic time-average growth |
| **4. Strategic Reasoning, Game Theory, Causal LLMs & MCDA** | 5 | 151 | Game-theoretic & strategic LLM surveys, causal/counterfactual LLM reasoning, Best-Worst Disaggregation (MCDA) |
| **Total** | **22** | **1,857** | **Full end-to-end decision-making stack** |

### Note on Excluded / Gate-Blocked Sources
- `algorithmsbook.com/files/dm.pdf` (*Algorithms for Decision Making*, Kochenderfer et al.) returned an HTML gate (`<!DOCTYPE ht`, 133 KB) rather than a direct PDF binary; per Gate-0 anti-bypass rules it was not bypassed and was replaced in Group 1 by Aleksandrs Slivkins' *Introduction to Multi-Armed Bandits* (`arXiv:1904.07272`, 188 pp.).

---

## (b) Full Untruncated Alphabetical Register (22 / 22)

| # | Slug | Title | Author(s) | Year | Source / arXiv | Pages | PDF (KB) | MD (KB) |
| :---: | :--- | :--- | :--- | :---: | :--- | :---: | :---: | :---: |
| 1 | `active_inference_discrete_first_principles_2025` | Active Inference in Discrete State Spaces from First Principles | Patrick Kenny | 2025/2026 | `arXiv:2511.20321` | 57 | 522 | 105 |
| 2 | `bandit_algorithms_lattimore_szepesvari` | Bandit Algorithms | Tor Lattimore, Csaba Szepesvári | 2020 | `tor-lattimore.com` (CUP Open) | 597 | 5,274 | 1,239 |
| 3 | `best_worst_disaggregation_mcda_2024` | Best-Worst Disaggregation: An approach to the preference disaggregation problem | Matteo Brunelli, Fuqi Liang, Jafar Rezaei | 2024 | `arXiv:2410.12678` | 24 | 593 | 72 |
| 4 | `causal_reasoning_llms_frontier_kiciman_2023` | Causal Reasoning and Large Language Models: Opening a New Frontier for Causality | Emre Kıcıman, Robert Osazuwa Ness, Amit Sharma, Chenhao Tan | 2023 | `arXiv:2305.00050` | 57 | 742 | 205 |
| 5 | `causal_reasoning_llms_survey_2025` | A Survey on Enhancing Causal Reasoning Ability of Large Language Models | Xin Li, Zhuo Cai, Shoujin Wang, Kun Yu, Fang Chen | 2025 | `arXiv:2503.09326` | 18 | 2,405 | 48 |
| 6 | `conformal_prediction_gentle_intro_angelopoulos_bates` | A Gentle Introduction to Conformal Prediction and Distribution-Free Uncertainty Quantification | Anastasios N. Angelopoulos, Stephen Bates | 2022 | `arXiv:2107.07511` | 51 | 5,235 | 149 |
| 7 | `conformal_risk_control_angelopoulos_bates` | Conformal Risk Control | Anastasios N. Angelopoulos, Stephen Bates, Adam Fisch, Lihua Lei, Tal Schuster | 2022/2025 | `arXiv:2208.02814` | 19 | 1,585 | 49 |
| 8 | `ergodicity_evaluating_gambles_peters_adamou_2016` | Evaluating gambles using dynamics | Ole Peters, Murray Gell-Mann | 2016 | `arXiv:1405.0585` | 11 | 797 | 46 |
| 9 | `ergodicity_st_petersburg_peters_2011` | Leverage efficiency | Ole Peters, Alexander Adamou | 2011/2020 | `arXiv:1101.4548` | 24 | 1,203 | 61 |
| 10 | `functional_decision_theory_yudkowsky_soares_2017` | Functional Decision Theory: A New Theory of Instrumental Rationality | Eliezer Yudkowsky, Nate Soares | 2017/2018 | `arXiv:1710.05060` | 36 | 446 | 133 |
| 11 | `game_theory_meets_llms_survey_2025` | Game Theory Meets Large Language Models: A Systematic Survey with Taxonomy and New Frontiers | Systematic Survey Authors | 2025 | `arXiv:2502.09053` | 35 | 743 | 159 |
| 12 | `generative_agents_park_2023` | Generative Agents: Interactive Simulacra of Human Behavior | Joon Sung Park, Joseph C. O'Brien, Carrie J. Cai, et al. | 2023 | `arXiv:2304.03442` | 22 | 11,667 | 129 |
| 13 | `lats_language_agent_tree_search_zhou_2023` | Language Agent Tree Search Unifies Reasoning, Acting, and Planning in Language Models | Andy Zhou, Kai Yan, Michal Shlapentokh-Rothman, Haohan Wang, Yu-Xiong Wang | 2023 | `arXiv:2310.04406` | 23 | 1,030 | 94 |
| 14 | `llm_strategic_reasoning_survey_2024` | LLM as a Mastermind: A Survey of Strategic Reasoning with Large Language Models | Yadong Zhang, Shaoguang Mao, Tao Ge, Xun Wang, et al. | 2024 | `arXiv:2404.01230` | 17 | 865 | 62 |
| 15 | `multi_armed_bandits_intro_slivkins_2019` | Introduction to Multi-Armed Bandits | Aleksandrs Slivkins | 2019/2024 | `arXiv:1904.07272` | 188 | 2,359 | 571 |
| 16 | `multiagent_debate_du_2023` | Improving Factuality and Reasoning in Language Models through Multiagent Debate | Yilun Du, Shuang Li, Antonio Torralba, Joshua B. Tenenbaum, Igor Mordatch | 2023 | `arXiv:2305.14325` | 27 | 1,738 | 95 |
| 17 | `rap_reasoning_via_planning_hao_2023` | Reasoning with Language Model is Planning with World Model | Shibo Hao, Yi Gu, Haodi Ma, Joshua Jiahua Hong, Zhen Wang, Daisy Zhe Wang, Zhiting Hu | 2023 | `arXiv:2305.14992` | 20 | 852 | 74 |
| 18 | `react_synergizing_reasoning_acting_yao_2022` | ReAct: Synergizing Reasoning and Acting in Language Models | Shunyu Yao, Jeffrey Zhao, Dian Yu, Nan Du, Izhak Shafran, Karthik Narasimhan, Yuan Cao | 2022/2023 | `arXiv:2210.03629` | 33 | 618 | 109 |
| 19 | `reflexion_verbal_reinforcement_shinn_2023` | Reflexion: Language Agents with Verbal Reinforcement Learning | Noah Shinn, Federico Cassano, Edward Berman, Ashwin Gopinath, Karthik Narasimhan, Shunyu Yao | 2023 | `arXiv:2303.11366` | 19 | 577 | 58 |
| 20 | `reframing_expected_free_energy_active_inference_2024` | Reframing the Expected Free Energy: Four Formulations and a Unification | Théophile Champion, Howard Bowman, Marek Grześ | 2024 | `arXiv:2402.14460` | 17 | 244 | 48 |
| 21 | `reinforcement_learning_sutton_barto_2nd_ed` | Reinforcement Learning: An Introduction (2nd Edition) | Richard S. Sutton, Andrew G. Barto | 2018/2020 | `incompleteideas.net` (MIT Press Open) | 548 | 71,415 | 1,522 |
| 22 | `tree_of_thoughts_yao_2023` | Tree of Thoughts: Deliberate Problem Solving with Large Language Models | Shunyu Yao, Dian Yu, Jeffrey Zhao, Izhak Shafran, Thomas L. Griffiths, Yuan Cao, Karthik Narasimhan | 2023 | `arXiv:2305.10601` | 14 | 780 | 58 |
