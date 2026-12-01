# Thirteen people at four tables

With three tables of three and one of four in every round, **four rounds are possible and five are impossible**. The Glasgow researchers use this roster as their introductory mixed-size example. Their construction gives four rounds. The general divisibility condition permits a fifth, so it takes a different argument to exclude it. [Miller and colleagues, section 4](https://www.mdpi.com/2073-8994/13/1/13)

Suppose five rounds exist. Call the five four-person tables by the names of their rounds, A through E. Every two of those tables intersect in exactly one person, since the four people at one full table subsequently occupy four different tables. The full-table argument gives two appearances at four-person tables to every person who attends one. There are consequently ten such people. Label them AB, AC, and so on, according to the two full tables they attend. Three other people attend only three-person tables.

In round A, the four-person table contains the pairs involving A. Each three-person table must contain two of the remaining pairs and one of the three other people, by the intersection count in the general proof. The two pairs there have no letter in common. Two pairs with letter B in common, for instance, have already met at the four-person table in round B.

Introduce a sixth letter F. At a small table in round A, put AF with its two disjoint pairs. This gives a perfect matching of the six letters, a partition into three pairs. Make the same assignment in the other four rounds, pairing F with the respective round letter.

Pick one of the three people who only use small tables. Over five rounds they meet each of the ten letter-pair people exactly once. Their five perfect matchings therefore partition all fifteen edges of the complete graph on six letters. This is a *one-factorization*. Two different people who only use small tables would give disjoint one-factorizations. Indeed a matching determines its round from the partner of F and, within that round, identifies the table from its other two pairs. Each such table contains only one of those three people.

But any two one-factorizations of the six-letter graph share a matching. This classical property is also small enough to check by enumerating the fifteen perfect matchings. The script below finds six one-factorizations and finds exactly one common matching in each of their fifteen pairwise comparisons. Thus five rounds are impossible. [Bailey and colleagues, section 2](https://link.springer.com/article/10.1007/s13253-020-00388-1)

Run `python check_six.py` to check the finite fact, or `python classify.py 13 4 5` for an independent direct search of the scheduling problem.
