# When a sixth round is impossible

The later [two-empty-seat theorem](empty-seats.md) settles every intermediate number of empty seats, including the cases left undecided by divisibility below.

For 21, 22 or 23 people at five tables of four or five, the maximum is **five rounds**. The same person can attend every round, and no two people sit together twice. The five-round lower bounds are published in Table 4 of the Glasgow supplement. Here is an upper bound that works for all three rosters and for a family of larger ones. [Miller, Valkov and Abel, supplementary tables](https://eprints.gla.ac.uk/377866/4/377866_suppl.pdf)

## A divisibility condition

Use `q` tables. In every round let `h` tables seat `q−1` people and let the other `q−h` tables seat `q` people, where `1 ≤ h < q`. The room holds `q²−h` people. Call a table with `q` seats a full table.

**Proposition.** There can be at most `q+1` rounds. To attain `q+1`, the integer `t = q+1−h` must divide `q`.

**Proof.** Fix a full table in the first round. In every other round its `q` occupants must sit at different tables. There are exactly `q` tables, so anyone outside the original table meets precisely one of its occupants in every subsequent round. After `q` such rounds that person has met them all. This proves the round limit. At the limit, everyone who ever sits at a full table meets every other person.

Call a person who ever sits at a full table a full-table participant. If they attend `a` full tables in `q+1` rounds, they meet `(q+1)(q−2)+a` distinct people. Equating this with the other `q²−h−1` people gives `a = q+1−h = t`. Every full-table participant therefore attends exactly `t` full tables.

Now fix a small table in one round. Each of the `q−h` full tables in each of the other `q` rounds intersects it in exactly one person. Counting these intersections by participant gives exactly `t` per full-table participant at the small table. Hence their number there is `q(q−h)/t = q(t−1)/t`. It is an integer. Consecutive integers `t` and `t−1` are relatively prime, so `t` divides `q`. ∎

At five tables, 21 people require four small tables, 22 require three, and 23 require two. The required divisors are respectively 2, 3 and 4. None divides 5. This rules out six rounds for all three rosters. For 24 people the divisor is 5, and six rounds are attainable by removing one person from the 25-person affine-plane schedule. The distinction matters when there is just one empty seat.

## Schedules attaining the bound

For prime `q`, take a square grid of people with coordinates modulo `q`. For each slope `m`, seat everyone on a line `y = mx+b` together. As `b` varies, these lines split the grid into `q` full tables. Different slopes never seat the same pair twice. Remove `h` people from the column `x = 0`. Each line in each of the `q` rounds loses at most one person, and exactly `h` tables lose one. This constructs `q` rounds. If `h = 1`, the vertical lines give one more round.

Thus for **every prime `q`** and **every `2 ≤ h < q`**, the maximum is exactly `q` rounds. For `h = 1`, it is `q+1`. The construction also works over any finite field. For a prime power, each `h` for which `q+1−h` fails to divide `q` gives the same exact answer. Divisibility alone gives a necessary condition in the other cases.

The argument above was derived here. The dated scheduling tables establish the comparison, and historical priority for this general proposition has not been established.
