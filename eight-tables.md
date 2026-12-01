# Ten rounds at eight tables

With eight tables and any roster of 26 through 32 people, the maximum is ten rounds. The witnesses start from Alejandro Aguado’s published 32-person seating, which realizes the earlier construction result of Shen and Colbourn. At 32 everyone misses one partner. Remove both members of any such pair and the lost seats are at different tables every round. Removing just one also works. [Aguado’s seating and history](https://www.mathpuzzle.com/MAA/54-Golf%20Tournaments/socgolf1.pdf)

Smaller rosters need different itineraries. For each line below start from the indicated seating, remove the numbered people, and renumber the survivors in their existing order. Append one new person per string. Its ten digits give the table occupied in each successive round, counting tables from zero.

| From | To | People removed | New itineraries |
| ---: | ---: | --- | --- |
| 32 | 29 | 1, 2, 6, 13 | `0075410101` |
| 32 | 28 | 9, 17, 23, 25, 26 | `3732601757` |
| 28 | 27 | 3, 6, 12, 28 | `0222422222`, `3735416705`, `1752651457` |
| 27 | 26 | 1, 2, 8, 15, 25 | `7511626314`, `0220211222`, `4563400620`, `0072520101` |

For n people there are n−24 four-person tables and 32−n three-person tables. A round uses 3n−48 distinct pairs. Dividing the available n(n−1)/2 pairs by 3n−48 and rounding down gives ten in every case. At 25 this calculation gives eleven. That bound was attained in the earlier literature on Kirkman school projects. The archive also contains an eleven-round cyclic seating on 25, with only a triangle of three missing pairs, and an eleven-round nearly Kirkman triple system on 24. [Černý, Horák and Wallis](https://doi.org/10.1016/S0012-365X(97)00227-6) · [25-person starter](starters/25-8-11.json) · [24-person starter](starters/24-8-11.json)

Cao and Tang studied the case of two quadruples and all other blocks of size three. Their appendix gives the 23-person, seven-table result, and a note added in March 2003 records the resolution of the 26-person, eight-table case. The 22-person, seven-table case is a canonical Kirkman packing with one quadruple. The archive’s schedules for these parameters are independently constructed witnesses to previous results. [Cao and Tang, concluding remarks and appendix B](https://www.mathpuzzle.com/MAA/54-Golf%20Tournaments/54-Extra/dmct2004.pdf#page=10) · [Deng and Su, theorem 1.1](https://ajc.maths.uq.edu.au/pdf/42/ajc_v42_p189.pdf#page=2)

The verifier checks all ten rounds, full attendance, table sizes and all pairs. The schedules use 300, 330, 360, 390, 420, 450 and 480 distinct pairs, respectively. [Seven schedules and reconstruction](eight_tables.py) · [General itinerary search](exchange_people.py) · [Independent verifier](verify.py)

```sh
python eight_tables.py
python verify.py schedules/26-8.json schedules/32-8.json
```
