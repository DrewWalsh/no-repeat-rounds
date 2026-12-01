# Nine lines on sixty-four points

In the affine plane over the field of eight elements there are **13 inequivalent 42-point Kakeya sets** under affine semilinear transformations. Here a Kakeya set means the union of one affine line in each direction. One of the thirteen comes from the dual arc construction in Example 3.1 of Blokhuis, De Boeck, Mazzocca and Storme. The other twelve have a unique presentation by nine lines. Ten arise by translating two lines of a minimum Kakeya set. The remaining two require three translations. This addresses the order-eight boundary in their Remark 3.7. Dover and Mellinger subsequently computed the full spectrum of attainable sizes in small planes. The classification below concerns point sets of one size. [Remark 3.7 and Example 3.1](https://backoffice.biblio.ugent.be/download/4407005/4407006#page=10) · [Dover and Mellinger](https://doi.org/10.1515/advgeom-2015-0013)

## A counterexample by hand

Work in a field of even order q ≥ 8. Take the vertical line x = 0 and, for every slope m, the line y = mx + m². Two distinct slope lines meet at x = m+n, y = mn. No third slope line can pass through that point, since a quadratic has at most two roots. The intersections with x = 0 all have different heights. Every point in this union lies on two chosen lines, and the union has M = q(q+1)/2 points.

Pick a point outside the union. Take any two chosen lines and move each parallel to itself until both pass through that point. The resulting union has **M+q−2 points**. To see this, first remove the two old lines. Their one intersection is the only point lost. Each new line contains q/2 points of the old union: it meets the q old lines of other directions, in pairs. Neither new line passes through the lost intersection. The new lines therefore contribute q/2 previously exterior points apiece, of which their mutual intersection is counted twice. At q = 8 the count is 36−1+4+4−1 = 42.

The nine chosen lines are all the full lines in the resulting point set. Each removed line misses the lost intersection. Any other unchosen line started with q/2 points and gains at most two from the translates, fewer than q. This makes the underlying presentation intrinsic to the set.

Switching the two lines changes the parity of the number of lines through each point on four lines, except at their four pairwise crossings between directions. The number of points with odd multiplicity is therefore 4q−8, or **24 at order eight**. In Example 3.1, restoring two parallel lines gives a design with even coverage everywhere. Those lines affect just 2q points. The 24 odd points in the example above rule out that construction even after any affine change of coordinates.

For explicit coordinates at order eight choose the external point (1,1) and move the slope-zero and slope-one lines. The equation m²+m=1 has no solution in the field of eight elements, since any such root would have multiplicative order three. The two new equations are y = 1 and y = x. These equations and the seven unchanged lines specify the entire counterexample.

## The thirteen classes

| Fewest line translations from a minimum presentation, or origin | Affine point-set classes | Semilinear point-set classes | Defining presentations per set |
| --- | ---: | ---: | ---: |
| Two translations | 24 | 10 | 1 |
| Three translations | 6 | 2 | 1 |
| Dual arc of type (0,2,4) | 1 | 1 | 3 |
| **Total** | **31** | **13** | |

An affine change of coordinates may translate the plane and apply an invertible linear map. The semilinear count also allows the field automorphism x ↦ x² on both coordinates. Point sets and the lines chosen to present them have different counts. In the last row of examples, the same set of points can be presented in three ways.

The ten two-translation classes and the two three-translation classes all have 18 points covered once, 18 covered twice, and six covered three times. The dual arc example has 16 covered once, 24 twice, and two four times. The six affine classes that require three translations each admit four choices of a minimum presentation at that distance.

## Two enumerations

One program fixes the equations of a nonconcurrent triangle of chosen lines as x = 0, y = 0, y = x+1. It tries the eight possible intercepts in each remaining direction. Each point at which k chosen lines meet increases the union above 36 by (k−1)(k−2)/2 when k ≥ 2. This excess only grows when a line is added. To identify two ordered collections, the program maps every eligible ordered triangle to the fixed one. For each representative it tests all other full lines in the point set, all pairs of possible completing parallel lines for the dual arc, and translations of two or three lines back to a 36-point presentation. [Line enumeration](affine_eight.py) · [Construction and classification](kakeya.py)

The second program uses bitmaps of the 64 points and separate finite-field arithmetic. It fixes two axes by translation alone and tries all 8⁷ remaining sets of intercepts. There are 78,939 axis-normalized presentations of size 42, producing 78,057 distinct point sets up to translation. The generator actions for linear maps give 31 orbits, and adding the squaring map gives 13. Every generator image is checked against the independently enumerated inventory. [Point-set enumeration](kakeya_points.py)

## The order-four boundary

The same 2014 remark also mentions size 13 at order four. Every such union is the complement of three collinear points. Five lines in five directions have minimum union size ten. A 13-point union has excess three. The possibilities are one point on four chosen lines or three points on three chosen lines. For the latter, the three corresponding triples of line names can intersect pairwise in at most one name. Their union contains at least six names, although only five lines were chosen. Thus four of the lines pass through one point. They cover exactly thirteen points. The three missing ones lie on the fifth direction's line through that point. Conversely, four such concurrent lines and any parallel translate of that fifth line give this union. All these point sets are affinely equivalent. [Independent order-four check](kakeya_points.py)

## Why this turned up in a seating problem

Represent people as points in the order-eight plane and use its nine directions as rounds. Using only seven tables per round forces at least one of the eight parallel lines in every direction to be empty. The empty lines are a Kakeya configuration. This made it possible to check every affine-point core for 24 or 26 people, allowing two additional people to choose arbitrary itineraries. At 24, all 754,341 candidate point subsets across the representatives failed to extend. At 26, all 40,953 failed. The eight-round and nine-round general seating bounds are unaffected by this restricted search. [Seating question and other geometric searches](one-missing-pair.md)

```sh
python kakeya.py
python kakeya_points.py
python kakeya_points.py --order 4 --size 13
python affine_eight.py --people 26 --outsiders 2
```
