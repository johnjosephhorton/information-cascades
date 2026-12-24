# Can two early guesses outweigh five contrary signals?

Imagine drawing a blue ball from an urn after six other agents have guessed that most of its balls are red. How much should you trust those six guesses? They might all be based on the same two pieces of evidence.

<!-- headline -->
**All seven agents guessed the opening color in both sequences that began with two matching draws.** Agents saw earlier guesses alone. Each of the last five agents drew the opposite color. When agents could also see earlier draws, the fourth agent broke the pattern both times.
<!-- /headline -->

[Explore the decisions interactively](https://john-joseph-horton.com/information-cascades/)

![The first sequence begins with two red draws and produces seven red guesses with guesses alone visible. Moving the first blue draw forward breaks unanimity.](writeup/figures/opening.svg)

*Read each group from left to right. The first row shows private draws. The next three rows show predictions under different information rules. The second group swaps draws two and three, keeping the total evidence fixed.*

## What we did

Seven AI agents took turns identifying an urn. One urn held two red balls and one blue. The other held two blue and one red. Each agent privately drew one ball, returned it, and guessed which urn it came from.

We used an EDSL state machine to control what each agent saw. We ran four handpicked draw sequences under three rules. Agents saw their draw alone, their draw plus earlier guesses, or their draw plus both earlier guesses and draws. Two of the four sequences reversed the colors of the other two.

## Did the private draw matter?

At turns three and seven, we held the history fixed and asked a fresh agent to decide with the opposite draw. The reversal changed all eight guesses when no history was visible. It changed only two of eight under each public rule.

Those identical totals hide an important difference. After two matching draws and five contrary ones, the final agent followed the opening color when only guesses were visible. When earlier draws were visible too, the final agent followed the majority of the draws.

Both a simple vote counter and a Bayesian rule reproduced all 132 recorded decisions, including the extra checks. These cases show how a cascade can persist. They leave open how the agents reasoned and how often a cascade would arise with random draws.

[Full report](writeup/report.md) · [One-page PDF in Actions artifacts](https://github.com/johnjosephhorton/information-cascades/actions/workflows/reproduce.yml) · [Decision data](results/decisions.csv) · [Benchmark comparison](experiments/002_benchmark/findings.md)

## Reproduce the study

With GNU Make and Docker installed, run `make container` from the repository root. It uses archived decisions and requires no model credentials. See [AGENTS.md](AGENTS.md) for setup, build outputs and maintenance.
