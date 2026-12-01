# The 56-person case and the geometry behind the arrows

**Fifty-six people at eight tables of seven can have exactly eight rounds.** The square conditions permit a ninth round. A result on permutation codes excludes it. The eight-round seating comes from the affine plane over the field of eight elements. [Eight-round seating](schedules/56-8.json) · [Published golfer comparison, Table 8](https://eprints.gla.ac.uk/377866/4/377866_suppl.pdf)

## From people to an equidistant permutation code

Apply the table-graph argument with `q = 8`. A hypothetical ninth round would label the 56 people by permutations of nine symbols. Each person and their unique absent partner would have inverse permutations. Every other person would agree with them in precisely one position, the round in which they meet. Choose one person from each of the 28 inverse pairs. The resulting 28 permutations would differ pairwise in exactly eight of their nine positions. [Derivation from the round structure](perfect-matching.md)

Patric Östergård and Luka Tolonen determined the exact maximum size of such a set in October 2026. It is **20**. Hence the ninth round is impossible. This conclusion uses their full permutation-code classification and does not require a census of biplanes. [Östergård and Tolonen, *Classifying Equidistant Permutation Codes*](https://doi.org/10.1002/jcd.70043)

## What the geometry literature already proves

Adriaensen, Bamberg and Williford define a *sharply deranged family* on `q+1` symbols. It has `q(q−1)` permutations, closed under inverses. No member fixes a point or a two-element set. Distinct members other than inverse partners agree at exactly one position. They prove that such a family is equivalent to a regular antipodal plane of order `q`. They also make the connection to the 20-permutation bound for order eight. Their November paper builds on Payne’s 1972 arithmetic obstructions and his conjecture that no such planes exist for orders greater than three. [November preprint, propositions 2.13 and discussion before table 4](https://arxiv.org/html/2611.17855v1#S2.SS3) · [Payne’s paper and earlier obstructions as cited in theorem 2.1](https://arxiv.org/html/2611.17855v1#S2.SS1)

For `q ≥ 3`, the forward direction from unlabelled seating is supplied by our table-graph calculation. The reverse direction is immediate from a sharply deranged family. Use the `q+1` positions as rounds and the `q` possible images of each position as tables. To see the balance, count pair meetings in one position and sum over all positions. With `v=q(q−1)`, the family has exactly `v(v−2)/2` meetings over all positions. The least possible total is `(q+1)q × C(q−1,2)`, attained by equal table sizes. These totals agree, so every table has size `q−1`. Thus a seating of exactly q+1 rounds is equivalent to the regular antipodal plane for this range of table counts.

## A direct experiment with a biplane

A biplane is a collection of equally sized blocks in which two points belong to exactly two common blocks and two blocks meet in exactly two points. Pick one block as the label set. Every other block is indexed by the two labels it contains. For any point outside the chosen block, those label pairs are the edges of disjoint cycles covering all labels. Each label has degree two because the outside point meets it in two blocks.

Two outside points share two edges. To make a schedule from them, orient each cycle so that the two common edges agree in direction once and disagree once. Reversing a cycle flips one binary variable. Each pair of outside points supplies one linear equation modulo two. A solution produces the directed permutations and their inverses. An inconsistency can be verified by adding the indicated equations to obtain `0 = 1`. Related binary signing equations on biplane flags appear in lemma 2.7 of the November preprint. [Flag-signing formulation](https://arxiv.org/html/2611.17855v1#S2.SS2)

The complement of the Fano plane gives an actual four-round example with six people. The cyclic 37-point biplane obtained by translating the nonzero fourth powers modulo 37 fails for all 37 choices of distinguished block. The program checks both biplane incidence conditions, every binary contradiction, and every pair meeting in a successful conversion. The 56-person upper bound above comes independently from the published permutation-code theorem. [Residual test](biplanes.py)

```sh
python biplanes.py Fano --all
python biplanes.py quartic37 --all
```
