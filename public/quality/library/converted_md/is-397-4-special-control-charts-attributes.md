---
title: "IS 397-4 SQC: Special Control Charts by Attributes"
pillar: B
authors_or_org: "Bureau of Indian Standards (CC0)"
year: 2003
source_url: "https://archive.org/download/gov.in.is.397.4.2003/is.397.4.2003.pdf"
source_sha256: 2371fcbf73c234aed6e04a3b658ff59143308b378d598ff1f01473de7c1f43a4
page_count: 27
word_count: 10393
extraction_method: fitz-text
extraction_status: ok
language: en
---

# IS 397-4 SQC: Special Control Charts by Attributes

<!-- Page 1 -->
Disclosure to Promote the Right To Information
Whereas the Parliament of India has set out to provide a practical regime of right to 
information for citizens to secure access to information under the control of public authorities, 
in order to promote transparency and accountability in the working of every public authority, 
and whereas the attached publication of the Bureau of Indian Standards is of particular interest 
to the public, particularly disadvantaged communities and those engaged in the pursuit of 
education and knowledge, the attached public safety standard is made available to promote the 
timely dissemination of this information in an accurate manner to the public. 
इंटरनेट
मानक
“!ान$ एकन' भारतका+नम-ण”
Satyanarayan Gangaram Pitroda
“Invent a New India Using Knowledge”
“प0रा1 कोछोडन' 5 तरफ”
Jawaharlal Nehru
“Step Out From the Old to the New”
“जान1 का अ+धकार, जी1 का अ+धकार”
Mazdoor Kisan Shakti Sangathan
“The Right to Information, The Right to Live”
“!ानएकऐसाखजाना> जोकभीच0रायानहB जासकताहै”
Bhartṛhari—Nītiśatakam
“Knowledge is such a treasure which cannot be stolen”
”
है”
ह”
ह
IS 397-4 (2003): Method for Statistical Quality Control
During Production, Part 4: Special Control Charts by
Attributes [MSD 3: Statistical Methods for Quality and
Reliability]

<!-- Page 2 -->


<!-- Page 3 -->


<!-- Page 4 -->
IS 397
(Part
4):
2003
Indian Standard
METHODS
FOR STATISTICAL
QUALITY
CONTROL
DURING PRODUCTION
PART 4 SPECIAL
CONTROL
CHARTS
BY ATTRIBUTES
(First Revision)
ICS 03.120.30
0
BIS 2003
BUREAU
OF
INDIAN
STANDARDS
MANAK
BHAVAN,
9
BAHADUR
SHAH
ZAFAR
MARG
NEW DELHI 110002
December
2003
Price Group 9

<!-- Page 5 -->
Statistical Methods for Quality and Reliability Sectional Committee, MSD 3
FOREWORD
This Indian Standard (Part 4) (First Revision) was adopted by the Bureau of Indian Standards, after the draft
finalized by the Statistical Methods for Quality and Reliability Sectional Committee had been approved by the
Management and Systems Division Council.
The efficacy of control charts m regulating production
is quite well known.
Part 2 of this standard covers
traditional control charts for attributes. This Part 4 of the standard dealing with special control charts by attributes
has been prepared for use in those circumstances wherein the traditional control charts are not applicable, less
efficient or more time consuming.
Since the basic philosophy for the use of control charts in manufacturing operations remains unaltered-irrespective
of the type of chart used, this Part 4 should be read along with Part 2 for obtaining an integrated approach to the
theory and practice of control charts.
Part 2 of the standard is therefore necessary adjunct to this standard since many of the basic principles in the
construction of control charts and their interpretation explained in Part 2 have not been repeated.
This standard was originally published in 1987. In view of the experience gained with the use of this standard in
course of years, it was felt necessary to revise this standard so as to make the concepts more up-to-date. Following
changes have been made in this revision:
a)
Demerit control chart has been included,
b)
Standardized p-chart has been included, and
c)
Many editorial mistikes have been corrected.
In addition to this Part, IS 397 has the four parts. The other parts are:
IS No.
Title
397
Methods for statistical quality control during production:
(Part O) :2003
Guidelines for selection of control charts (jirst
revision)
(Part 1): 2003
Control charts for variables (second revision)
(Part 2): 2003
Control charts for attributes and count of defects (third
revision)
(Part 3) :2003
Special control charts by variables (&w
revision)
The composition of the Committee responsible for the formulation of this standard is given in Annex B.

<!-- Page 6 -->
IS 397 (part 4): 2003
Indian Standard
METHODS
FOR STATISTICAL
QUALITY
CONTROL
DURING PRODUCTION
PART 4 SPECIAL
CONTROL
CHARTS
BY AITRIBUTES
(First Revision)
1 SCOPE
This standard (Part 4) describes the following control
‘k-+” .vith examples:
Master control systems chart for controlling
the
quality
during
production
and
determining significant cause(s) of variation
affecting quality.
Demerit control chart.
Standardized p-chart.
2 REFERENCES
The following standards contain provisions, which
through reference in this text constitute provisions of
this standard. At the time of publication, the editions
indicated were valid. All standards
are subject to
revision
and parties
to agreements
based on this
standard are encouraged to investigate the possibility
of applying the most recent editions of the standards
indicated below:
IS No.
397 (Part 2): 2003
7920
(Part 1): 1994
(Part 2): 1994
Title
Methods for statistical
quality
control during production: Part 2
Control charts for attributes and
count of defects (third
revision)
Statistical
vocabulary
and
symbols:
Probability and general statistical
terms (second revision)
Statistical quality control (second
revision)
3 TERMINOLOGY
For the purpose of this standard the definitions given
in IS 7920 (Part 1) and IS 7920 (Part 2) shall apply.
4 MASTER
CONTROL
SYSTEMS
CHART
4.1 Master control systems
make use of enormous
amount of attribute type of data for designing a quality
control system so as to provide a factual basis on which
production
people should
act
to
prevent
non-
conformities, serve as an instrument of accountability
for supervision at all levels and provide an aid to
judgment by the timely identification
of the ‘vital’
situations requiring action. This system is essentially
a quality information feedback and i$ based on the
routine inspection data and as such it involves no
additional effort.
4.2 The two main features of master control systems
chart are as follows:
a)
Master control sheet, and
b)
Principle of pyramiding.
4.2.1 Master
Control
Sheet
4.2.1.1 The master control sheet can be explained best
by an example from speedometer assembly. Table
1
forms a typical master control sheet.
4.2,1.2 The lower portion of the master control sheet
contains a table and upper portion a chart (see Table 1).
The main body
of the table gives the number of
non-conformities on each day due to various types of
non-conformities,
such
as, incorrect
reading,
sticking and carried oscillation. The total number of
non-conformities,
number of units produced each day
and number of non-conformities
per 100 units are
entered in the COIS27, 28 and 29 of Table 1. Col 29 of
Table 1 gives the standard values of average number
of non-conformities
per 100 units for each type of
non-conformity, based on past experience frecords and
used for calculating the control limits for the current
month. Col 28 of Table 1 gives the actual values of
average number of non-conformities per 100 units for
each type of non-conformity during the month.
4.2.1.3
While writing
down the number
of non-
conforrnities, the upper control limit (t/CL)
and lower
control limit (LCL), corresponding to the number of
units produced
and the standard value of average
number
of non-conformities
per
100 units,
are
calculated with the help of following relationship:
()
E Ci
Central line (CL) = E F = —
n
LCL
=
.?-3
(loo~)~

<!-- Page 7 -->
Table
1 Main Assembly
Speedometer
(Clauses
4.2.1.1,4.2.1.2,4.2.
1.4 and4.2.
1.7)
,,
Dates ~
2
3
4
5
6
7
9
10
11
12
13
14
16
17
18
19
20
21
23
24
25
26
27
28
29 Corrected
~
Standard
Non-conformities
Total
z
:)
(2)
(3)
(4)
(5)
(6)
(7)
(8)
(9)
(10)
(11)
(12)
(13)
(14)
(15)
(16)
(17)
(18)
(19)
(20)
(21)
(22)
(23)
(24)
(25)
(26)
(27)
(28)
(29)
Incorrect reading
11
18
24
19
24
52
42
35
29
9
41
32
15
29
30
23
28
23
26
73
42
12
23
31
50
551
5.32
5.63
Sticking
3618141883
4526
~5628412
11
25
6
14
4
12
1.49
Carried oscillation
6
2
0
0
23
6
4
19
15
13
23
14
10
9
11
23
5
10
12
5
8
3
1
5
13
151
1.33
171
1.74
1.92
O-Mark
30
FTO
04000
00000000
0
0
13
6
6
5
14
10
0.10
0.22
Odometer
30
30
27
21
7
11
12
5
3
8
17
12
4
7
14
5
23
26
59
41
19
16
20
5
~
275
3.34
3.48
Front ring
4
10
6
8
26
13
12
XT
9
31
9
17
17
19
17
13
12
6
3
6
1
6
2
3
182
1,64
1.90
Glass
9
8
8
6
8
0
9
10
14
11
33
9
1
9
12
9
11
7
1
14
10
8
5
2
0
171
1.43
1.55
Dial
32300042
20128241
94120401
7
38
0.35
0.44
Pointer
596387116
839075312
82484002
0
Dial shift orslant
55123
1104027
6245154
6877132
130
1.04
1.04
89
0.71
0.75
Ratio
00000200
00100000
04030000
0
1
0.01
0.05
Other defects
6
19
12
9
13
7
9
10
15
16
15
19
13
12
15
17
25
15
17
11
13
20
8
11
26
327
2.73
2.73
Free play
131315127604
7101260254
831106460
4
145
1.20
1.33
Odo reverse not
12012102
10201210
00000000
0
16
0.13
0.13
working
Lamp position
00011000
00003014
00222020
0
14
0.12
0.14
m
Total non-
99
124
131
100
121
114
115
108
96
86
194
115
86
103
126
112
143
114
147
191
155
87
92
71
133
conformities
—
Total assembled
386
555
547
534
433
414
612
548
531
305
524
377
588
536
441
591
548
440
478
634
605
427
S22
411
486
No. of Non-
25.6
22.5
23.9
18.7
27.9
27.5
18.6
19.7
18.1 28.2
37.0
30.5
14.6
19.2 28.6
19.0
26.1
25.9
30.8
30.1 25.6 20.4
17.6 17.3 27.4
conformities
per 100 units
----
A
-----”
-----
. . .. . . .. . ..-
-
$
04
=
1
234567
8910111213141516
171819202122232425
OAY
CONTROL CHART
UCL
CL
LCL

<!-- Page 8 -->
where FI is the standard value of the average number
of non-conformities per 100 units and n is the number
of units produced.
NOTE — To facilitate computations, UCL and LCL have been
computed in Annex A.
4.2.1.4
If the number of non-conformities exceeds the
upper control limit, a continuous circle is put around
the actual number of non-conformities
and it falls
below the lower control limit, the dotted circle is drawn.
At the end of the month, the figures in each row are
added horizontally eliminating the figures which are
circled and the average number of non-conformities
per 100 units calculated and written
down inCO128
of Table 1. The new set of average number
of non-
conformities per 100 units so calculated is compared
with the corresponding standard values.This new set
of calculated values is taken as standard values for the
next
month
provided
these
do not exceed
the
corresponding standard values for the current month.
In case of significant increase in the average number
of non-conformities per 100 units for any particular
non-conformity, corrective actions are initiated.
4.2.1.5 In the upper portion of the master control sheet,
that isthe control chart for number of non-conformities
per 100 units are plotted. Once again, points out of
upper control limit are circled continuously and those
out of lower control limit are circled with dotted lines.
While a continuous circle in a master control sheet is
an indication for the concerned supervisor of the need
for immediate action, value of any dotted circle should
not be underestimated.
A dotted circle represents a
change for better performance.
It tells the supervisor
that opportunity exists to discover the cause and make
it a permanent feature in the process.
4.2.1.6 Instead of number of non-conformities wherein
equal importance
is given to each
type of non-
conformity, average demerit score may .be calculated
by giving demerit score to each type of non-conformity
(depending upon its
criticality). For fhrther details,
see 5.
4.2.1.7 One important feature of the master control
sheet is the increases in sensitivity obtained by the
breakdown of the total number of non-conformities.
As may be seen from Table
1, the frequency
of
occurrence for out of control points daily for total
number of non-conformities
during the month is far
less than that of each type of non-conformity. Breaking
down the non-conformities due to individual operations
or sources could increase the sensitivity further.
4.2.2 Principle
of Pyramiding
4.2.2.1
The central
idea behind
the principle
of
pyramiding is that, as far as practicable, each person
in the manufacturing organization should be provided
IS 397 (Part 4) :2003
with a master control sheet pertaining to his sphere of
responsibility.
Persons at the lower levels of the
organization have to actually initiate corrective action.
Hence the information given to them should be more
pin-pointing.
At higher levels, unnecessary details
shall be avoided and information just sufficient to
monitor the situation be provided.
4.2.2.2
Figure
1 illustrates
how the principle
of
pyramiding for master control systems works. Charts
1 through 11 are the foremen’s charts. Chart 12-is for
vendor
non-conformities.
Chart
13 is for non-
conformities whose sources are undetermined, design
quality and comprising standards.
Charts 14 through
17 are the charts for the superintendents.
Charts 18
and 19 are for the assistant managers. Chart 22 is for
the manager, the apex of the pyramid. Number 20 is
for inspection and 21 is for engineering. The foremen’s
totals are pyramided
to form the superintendent’s
charts.
The superintendent’s
totals are likewise,
pyramided to form the assistant manager’s charts. The
two assistant manager’s totals and the totals for vendor
non-conformities
and engineering non-conformities
are pyramided to form the manager’s chart.
4.2.2.3 Table 2 shows the manager’s control chart for
December.
It can be observed that the total for the
manager
is out of control
on the high side for.3
December. This could be rapidly traced down through
the pyramid to the three principal non-conformities at
fault simply by following
the continuous
circles.
Figure 2 shows the excerpts from the master control
systems that pin-point these three causes.
4.2.2,4 The-lower the level of the chart in the pyramid,
the more sensitive the control becomes.
Hence, the
men who need to take action have the pin-pointing
information to guide them daily. As the level in the
pyramid
becomes
higher,
the more
details
are
eliminated.
The charts are so directly connected to
each other that the entire data directly below a person
in the pyramid
becomes
easily and immediately
available to him at his discretion.
4.2.2.5 The importance of each senior discussing each
circle
on his chart
daily
with the subordinates
concerned cannot be over-emphasized.
Any person
in the pyramid can activate that portion directly below
him by following the rule.
A plant manager thus
devoting a few minutes per day can be assured that all
the men in his organization are regularly investigating
and taking action on the out-of-control conditions that
are indicated by their respective charts.
4.3 Examples
The master control sheet is firther illustrated with a
variety of examples. Table 3 gives the master.control
sheet for a textile mill manufacturing sarees wherein
3

<!-- Page 9 -->
IS 397 (Part 4):
2003
22
MANAGER
T
FE
1
[
I
TTV7
3
I
v)
.!4
.g
7
I
r---
FIG. 1 PYRAMIDIZATION OF INFORMATION
department-wise (weaving, dyeing and printing) break-
conformities.
However, if the number of classes of
up of non-conformities
;S given.
Table 4 gives the
master control sheet for one of these departments,
namely, dyeing department. Table 5 is a master control
sheet for a blade section wherein source-wise break-
up of rejections is given.
5 DEMERIT
CONTROL
CHART
5.1
In case of control
chart
for number
of non-
conformities, all the non-conformities on an item are
counted and plotted on the control chart.
This chart
has a disadvantage that it gives equal importance to
each class of non-conformities.
But the different non-
conformities are unequal in their influence on costs.
Some may be corrected by simple inexpensive rework
operation, other may require costly rework, still others
may involve the scrapping of the items inspected.
A
practical solution to this problem is to classify the
various non-conformities into some broad categories,
like critical, major and minor non-conformities
and
run separate control charts for each class of non-
non-conformities increase, it may be ditllcult to have
so many control charts simultaneously.
A simpler
solution is to give the different demerit rating (weights)
to each class of non-conformities
and calculate the
demerit score for each item. This demerit score may
be plotted on the demerit control chart.
5.2 In case of demerit score;the underlying distribution
is also Poisson type. The non-conformities are given
weights since all types of non-conformities cannot be
treated alike.
The criteria for selection of demerit
weights is discussed in 5.2.1.
5.2.1 The method for selection of demerit weights for
various
non-conformity
depends
on the type of
products under consideration,
Broadly, there are two
types of products. In the first instance, it is possible to
rectify
a non-conformity
by either
replacing
a
component or by carrying out suitable rework.
The
products of engineering industry involving assembly
of large number of components is an example of this
4

<!-- Page 10 -->
IS 397 (Part 4) :2003
MANAGER (22)
I
100 p
I
I
Actual No. of Defectives
I
3.7
Assistant Manager (18)
180
1.4
Assistant Manager (19)
56
0.3
Vendor
18
4.6
Engineering
142
10.0
Total
396
Assistant Manager (IS)
100p
Number
2.1
Superintendent (14)
98
1.6
Superintendent (15)
82
3.7
Sub-total
180
v
v
Superintendent
(14)
Superintendent
(15)
100p
Number
100p
Number
0.5
Current coil
54
0.6
Electromagnet
20
1.4
Resistors
34
1.0
Test and repair
62
0.2
Potentiometer
10
1.6
Sub-total
82
2.1
Sub-total
98
Current
Coil
Test and Repair
100p
Number
100p
Number
0.35
Rubber flows
46
0,2
Digit off zero
3
0.10
Bent loads
6
0.3
Screws loose
25
0.05
Miscellaneous
2
0.4
Pointer off zero
32
0.50
Sub-total
54
0.1
Miscellaneous
2
1.0
Sub-total
62
FIG.2
BREAKDOWN OF REJECTIONS
type. In the second situation, it may not be possible to
carry out the rectification of the end-product. The part
of the end-product or item is graded in three or more
grades and sold as such.
The textile products are
examples
of thix category.
Most
of the non-
conformities that arise in weaving, finishing, printing,
etc, of fabric are graded and sold at varying prices.
The approach for selection of demerit weights for both
the situations is explained below.
5.2.1.1 In cases of the first type of product, the choice
of demerit weights (wi) depends generally
on the
criticality of the non-conformity, which is generally
determined by taking into account various aspects of
5

<!-- Page 11 -->
m
Table 2 Manager’s
Control
Sheet
(Clause
4.2.2.3)
100 ~
Dates
-+
1
2
3
4
6
7
8
9
10
11
13
14
15
16
17
18
20
21
22
23
24
27
28
29
30
31
Factors
4
3.7
Assistant
80
69
180
58
36
87
106
45
34
39
68
28
33
37
76
29
89
45
78
72
72
50
78
83
71
81
Manager (18)
1.4
Assistant
30
28
56
22
14
55
59
17
11
22
31
11
14
23
22
13
24
16
39
40
2°
18
25
30
27
17
Manager (19)
0.3
Vendor
9518643142
31653892
77453668
32
4.6
Engineering
140
60
142
88
86
185
172
68
57
44
54
62
51
53
133
62
83
47
41
78
95
77
100
91
98
86
10.0
Total
259
162
396
174
140
330
351
132
105
106
159
106
101
121
240
106
203
115
162
195
190
151
209
212
199 186
Production
2876 1360 3251 1580 1556 3612 3679 1312 1050 1053 2=
1263 902 1281 2827 1348 2421 1261 2~
1878 1679 1476 2213 2431 2350 2117
Percent non-
9.0
11,9
12.2
11.0
9.0
9.1
9.5
10.1 10.0 10.1
6.4
8.4
11.2
9.4
8.5
7.9
8.4
9.1
7.3
10.4
11.3
10.2
9.4
8.7
8.5
8.8
conforming
—
—
UCL
-------------
-
CL
k~
a;
..0-.
-..-...s-
=
7-
--. ”--”
-.-- ..a”
-..
-.
. . . . . . . . . . . . ---
LCL
---------
. . .
-. -
~
f3~
--.
..a-
g
51
g4~
.—
12345678
9
10
11
12
13
14
15
16
17
18
19
20
21
22
23
24
25
26
1M%
CONTROLCHART

<!-- Page 12 -->
Table 3 Master
Control
Sheet — Textile
Mill
-J
(Clause
4.3)
Day
12345678
9
10
11
12
13
14
15
16
17
18
19
20
21
22
23
24
25
26
Corrected
_
Standard
Total
c
~
Total number
2868 13773333157915583600
36891326105310502526
1263
90512872620134824211265
22001874168414742222
244423512126
of sarees
manufactured
Non-
{
Number
814
4931034
440
48511691128
385
288
301
560
264
278
390
705
4+8
613
405
738
630
449
454
662
669
618
480
con for-
——
9998
Per 100
2~
35.8
31 27.9 29.8 32.5 30.6
29 27.4 28.7 22.2 20.9 30.7 30.3
;
31 33.6
32 33.5 33.6 2~
30.8 29.8 28.2 26.3 22.6
.—
—
29.8
31.25
mities
units
——
—
—
——
—
Department-
257
98
278
113
85
364
334
99
86
77
150
53
58
76
120
f4+
210
128 278
150
115
136
170
177
160
146
(source) wise
—
—
—
2868
7.9
8.00
break up of
non-
conforrnities
Weaving
Dyeing
259
202
312
185
115
439
351
162
115
126
259
156
161
141
446
151
340
162 285
274
190
185 274
300
259
150
3687
12.5
13.50
Printing
298
193
~
142
~
366
=
124
67
98
~
55
59
173
140
126
263
115
175
206
144
133 218
212
199
259
—.
—
—
3090
9.4
9.75
38
20
+
..
--
. .-.
..-...9.
-----
-m ----
-. ..
. . . -
j
J—-—T
——
12345678
:.
9
10
11
12
13
14
15
16
17
18
19
20
21
22
23
24
25
26
DAY
CONTROL
CHART
UCL
CL
LCL

<!-- Page 13 -->
Table 4 Master
Control
Sheet — Textile
Mill Dyeing
Unit
(Clause
4.3)
Day
12345678
910111213141516
171g
192021222324
25
26
COrre~.
_
Standard
Total numberof sarees
2888 1377 3333 1579 1558 3600 3689 1326 1053 1050 2526 1263
905 1287 2820 1348 2421 1265 2200 1874 1684 1474 2222 2444 2351 2126
manufactured
Non-
{
Number 259
202
312
185
115
439
351
162
115
126
259
156
161
141
445
151
340
162
285
274
190
185
274
300
259
150
—
—
—
Conformities
—
—
per loo
N
14.7
u
11.7
u
12.2
u
12.2 10.9 12.0 KU
12.4 17.s
11.o 15.8 11.2 14.o 12.8 13.o 14.6 11.3 12.6 12.3 12.3 Lo
Q
——
Dueto Dying
“nits
Cause/Stage/Source-
wise break-up
Stentor
Chhera
Crease
Tom Pieces
Old dagi
Kachra dagi
Mud dagi
(Dyeing) D-Damage
m
Madi dagi
Short w]dth
&
69
&
~
36
~
~
45
34
39
~
28
33
37
76
29
89
45
78
72
52
50
78
83
71
G
50
18
74
0
~
55
39
17
11
22
31
11
14
23
22
13
34
16
39
40
20
20
25
30
27
15
29
12
41
17
11
45
36
18
8
18
20
3
4
7
106
12
20
11
17
22
12
14
18
20
15
10
108
71
&
50
~
179
~
40
38
30
~
52
69
57
103
52
112
55
89
80
62
65
90
100
86
~
~
12
~
59
10
~
31
14
10
7
28
20
21
5
35
25
10
16
18
18
14
11
17
19
31
10
901012”
642
3166108307
74563688
63
261024211186
56161024289
126109581310
97
2805620108
40101050135
198119831112
116
Q
3
g
55181072316
14302841479
894121435
73233555
00220050
80
11105424
02
ted
c
Total
3687
12.0
3.3
1.3
0.9
4.0
0.9
0.2
0.4
0,4
0,4
0.2
r
13.5
3,7
1.4
1.0
4.6
1.0
0,3
0.4
0.4
0.4
0.3
20-
g
18
u)
w
16 + _..
-m...
-q.
..v.
.-v.
J=-------
----
“.*.
.-
~fn
--”.
-----
. .
. . . . . . . . . . ------
. . . . . . . . . . . . .
UCL
~z
&g
14-
A
o-
,2,
CL
%Z
7 9.
----
0’
. . . . . . . . . --------
-m. . . . . .
10 ;
~
-----
3
6j
64—
i23456789
10
11
12
13
14
15
16
17
18
19
20
21
22
23
24
25
26
DAY
CONTROLCHART

<!-- Page 14 -->
Table 5 Master Control Sheet — Blade
Section
(Clause
4.3)
Production
quantity
Total
{
No.
deviations
%
Degree of deviation
{
No.
1. Passed
v.
{
No.
2, Rework
Y.
{
No.
3. Scrap
%
Source-wise detail
1. Operator
u
2. Tool fixture
3. Cutter
4. Machine
5. Gauge
6. Material
1
700
222
31.7
216
30.8
0
0
6
0.9
15
4
86
0
2
115
2
743
174
23.4
172
23.1
0
0
2
0.3
75
0
31
0
2
66
3
667
169
25.3
167
25.0
0
0
2
0.3
166
0
3
0
0
0
4
809
138
17.1
128
15.8
0
0
10
1.3
84
0
2
0
0
52
5
6
695
440
104
8
—
15.0
~
—
104
8
15.0
1.8
0
0
0
0
0
0
0
0
99
2
0
0
0
4
0
2
0
0
5
0
7
8
828
1060
43%
5.2
4.2
—
—
59
44
4.7
4.2
4
0
0.5
0
0
0
0
0
23
40
0
0
12
4
0
0
0
0
8
0
9
881
26
—
~
26
3.0
0
0
0
0
26
0
0
0
0
0
10
I050
44
—
4,2
—
40
3.8
0
0
4
0.4
34
0
0
10
0
0
27
762
o
0
0
0
0
0
Q
o
0
0
0
0
28
240
~
0.8
—
o
0
2
0.8
0
0
2
0
0
0
0
0
29
846
~
0.4
—
3
0.4
0
0
0
0
J
o
0
0
0
0
30
558
18
—
3.2
—
18
3.2
0
0
0
0
18
0
0
0
0
0
31
120
0
0.0
—
o
0
0
0
0
0
0
;
o
0
0
0
35-
Gtso.
9
UCL
;
...
. ..=l. -
...
..-
. . . ..-
. . ----
.-
------
.
-“”
-.. _..
. . ..
8
. . . ..-
. . . ..-
. . . ..-
#20-
CL
*
o15-
------
m------
..-
-----
-.
.
‘.-.
G
:1o-
.
G
b
8
LCL
g
5-
*
o-
DAY
CONTROLCHART

<!-- Page 15 -->
IS 397 (Part 4) :2003
product such as safety, performance
and customer
reaction.
In general,
a non-conformity
may be
classified into three classes, namely, minor, major
and critical
non-conformities.
If need arises, this
categorization may be tin-therextended by sub-dividing
these classes into two or more.
A demerit weight is
then assigned to each class taking into account the
various aspects mentioned above.
Another approach
for selection of demerit weights is by estimating the
financial loss in the form of scrap, rework or potential
loss of resources due to diversion of production efforts.
The financial loss due to passing of a non-conforming
item having particular non-conformity to the assembly
or final product can also be taken in account,
The
demerit weight may then be fixed in proportion to the
financial loss due to a non-conformity.
Generally, few
classes may then be worked out on the basis of the
rationalization of these losses and the demerit weights
assigned to each of these classes rather than treating
each non-conformity separately.
An approach where
a combination
of critically
of non-conformity
and
financial loss is taken into account, for assigning the
demerit weights, may also be followed.
5.2.1.2 In the second situation, the approach followed
involves the final grading of the end-product initially.
This graded product is then inspected for various types
of non-conformities present in it. The demerit weights
to each type of non-conformity are assigned in such a
way that a distinct total demerit score can be assigned
to each grade of the product. The various combinations
of non-conformities giving rise “toa distinct grade of
the end-product would result in a total demerit score
which should not overlap for the different
grades
assigned. This process of assigning the demerit weights
can be explained
by taking following
example of
fabrics.
a)
To begin with a meeting of heads of various
departments,
namely,
weaving, finishing,
printing, folding and sales is organized. This
meeting decides on classification
of non-
conformities into two or more classes.
The
extent of particular type of non-conformity
on the fabric may also be taken into account
when this classification
is carried out, for
example, the broken or missing end can be
classified differently depending on number
and length
of missing
ends.
The final
grade of the fabric depending on different
combinations of the non-conformities present
on a cut or piece is also to be arrived at in this
meeting.
b)
The next step is to select about 500 pieces
from
a production
line
and
these
are
independently graded into, say,
three final
grades,
namely,
fresh,
second
and
sub-standard
by four or five experienced
inspectors.
The pieces which are found
cutable are sub-divided into two and graded
once again.
c)
The pieces which give rise to different grading
by various inspectors are re-examined and
after discussions, properly re-graded.
The
pieces on which such a consensus of final
grading cannot be achieved are not taken into
account for the fkther analysis of the data.
d)
The
various
combinations
of
non-
conformities under various grades are then
listed fkom the pieces on which a consensus
of the uniform grading is achieved. This gives
a cross check on the definitions of grades and
also enables to complete this definitions by
including additional
combinations
of non-
conforrnities which might have escaped notice
earlier.
The next step is to assign different
combinations
of demerit weights for each
category
of non-conformity
and the total
demerit score for each piece is calculated. By
trial and error, the demerit scores shall be so
adjusted that there is no overlapping of total
demerit scores on the pieces which are graded
in different grades.
5.3 Before starting for the chart, for preliminaries to
installation of the chart, reference may be made to
IS 397 (Part 2). One of these is the homogenization
process, which has been discussed below.
5.3.1 Homogenization
for
Demerit
Score
5.3.1.1
For the purpose of homogenization, the upper
control limit for the demerit score per item is first
calculated as follows:
Let
Cij = number of non-conformities of i th class
inj th sub-group,
i
=1,2
. . . . . . . . . . . ..k
-i
=1,2
. . . . ... . . . . . ..m
c.
= total number of non-conformities of i th
1
class in all the sub-groups
=
y c..
j=]
lJ
Wi = demerit
weight
for
i th class of non-
conformity,
nj = number of items inj th sub-group,
N
= total
number
of items in all the sub-
m
grOUPS
=
,~lnj
.Dj
= total
demerit
score
for
j th
sub-
k
group = i~, Wicij
10

<!-- Page 16 -->
IS 397 (Part 4): 2003
~
= demerit
score
per item for
j th sub-
/
Dj
k
grOUp
=
~j
‘~w~jinj
J=l
d
= demerit score per item for all the
sub-
*oUps
=
:1 DJ/N
J–
~
njd,
f
f
Wicij
j=l
i=l j=l
.—
.
N
N
k Wici
_
i=l
——
N
Upper Control Limit (UCL) for thej th sub-group
‘CL=2+3[(il~2c’)in’r
5.3.1.2
If the demerit score per item for each sub-
group is less than or equal to the corresponding upper
control limit, the initial data collected shall be deemed
to the homogeneous for the purpose of starting the
control chart. If the demerit score per item for one or
more sub-groups
exceeds the corresponding
upper
control limit, then the relevant sub-group(s) shall be
discarded and a new average demerit score per item
shall be computed for calculating
the revised upper
control limit,
This process shall be continued till the
demerit score per item for all the remaining sub-groups
is found to be less than its upper control limit.
5.4 Control
Limits
5.4.1 The central line of this chart is drawn a! the
average demerit score per item, d, as obtained from
the homogenized data (see 5.3.1). The upper and lower
control limits for
j th sub-group
are obtained
as
follows:
‘CL=‘+3(i9’2c’’Nn’?
‘CL=‘-3(ii~2’’NnJr
If LCL is negative, it is taken as zero.
5.5 In demerit control chart, a demerit score may be
achieved in many ways, that is, it may have few critical
non-conformities or many minor non-conformities.
So
even if there is a run, it shall not be interpreted in the
usual sense that an assignable cause may be present.
5.6 Example
5.6.1
In diesel
engine
industry,
several
non-
conformities have been identified which directly or
indirectly affect the quality of the engine.
From the
past experience, the demerit rating for each class of
non-conformity is given in Table 6. The number of
engines inspected and the number of non-conformities
obtained for each class of non-conformities are also
given in Table 6. Compute the control limits for the
demerit control chart.
5.6.2 Since the number of engines inspected on each
day do not differ much, average number of engines
(z)
inspected on each day maybe used for calculating
upper control Iimit for all the sub-groups.
N
=
~lnj
= 4250
~ wi~ = 17840
i=l
6=
;=177
~
WiCi ’881400
i=]
= 4.20
—
— 4.20 +-3~8t?l400/4250x1T7]%
= 4.20+ 3.25 = 7.45
‘CL
= 4.20 – 3.25
= 095
5.6.3 Since the demerit score per engine for each of
the sub-groups is less than UCL, these limits maybe
taken as control limits for demerit control chart.
5.6.4 With these control limits, the control chart for
demerit score as maintained.
The chart is illustrated
in Fig. 3.
6 STANDARDIZED
P-CHART
6.1 This chart is recommended when sample size varies
erratically.
It improves
visual appeal and avoids
confusion when larger ‘p’ for a sub-group is within its
upper control limit and smaller ‘p’ for another sub-
group is beyond its upper control limit.
-,., .
.
..4.
–C–,
-U
,..
--.
—-------
–r
—--
-
.
1nls cnarI Consls[s01 plommg sequence 01production
on x-axis and sample statistic
p
=
[&(
P-F)]/
[@(l-@]
ony-axis
with appropriate
scales. The
central line is zero. Upper and Lower Control Limits
are * 3 respectively.
11

<!-- Page 17 -->
IS 397 (Part 4) :2003
6.2 Example
The number of picture tubes processed (n) and found
non-conforming for a particular model for a period of
25 consecutive days are given in Table 7. The analysis
of the data with the help of p-chart and standardized
p-chart and also interpretation is given in Table 7.
6.2.1 Calculations
for p-Chart
~ = 1 467/27 474= 0.053
UC’L and LCL for each day, depending upon n, is given
in CO16 and 7 of Table 7 respectively.
6.2.2 Calculations
for
Standardized
p-Chart
The values for standardized p for each day is calculated
and given in CO17 of Table 7 and as mentioned above,
UCL and LCL are * 3 respectively.
6.3 Interpretation
Standardized p-Chart has been plotted in Fig. 4 for the
same data. The following is observed:
a)
From Table 7, it is observed that p on day 16
is higher than p on day 24, yet the former is
within UCL while the latter is beyond its UCL.
Again p on day 10 is lower than p on day 5,
yet the former is within LCL while the latter
is beyond its LCL. This is so because larger
sample size provides
stronger
evidence/
confidence for discrimination. This anomaly
is not seen on standardized p-Chart.
b)
On 6 days out of the 25 days examined, the
process is out of control. On 3 days it is better
and 3 days it is worse in relation to the overall
average performance
of 5.3 percent non-
conformities.
The reasons
for adverse
departures
from the standard
(average)
performance beyond the Upper Control Limit
(UCL)
are considered
feasible
for quick
identification of cause(s) for elimination and
prevention. Likewise reasons for favorable
departures fi-omthe standard beyond Lower
Control Limit (LCL) need to be cultivated for
improve menu.
c)
There are two favorable
runs of 6 and 7
points, from day 8 to day 13 and day 17 to
day 23 respectively. These provide evidence
for potential recurring benefits. Therefore it
is not rational to accept the present observed
p = 0.053 as process standard. Instead the
average of 13 days, 8 to 13 and 17 to 23, of
0.039 may accepted as first iterative bench
mark, showing an improvement of about 30
percent over present average of 0.05.3. Of
course, if reasons forp = 0.025,0.026,0.030
and 0.032 on days 12, 10,20 and 5 are traced
and cultivated
then
even
the target
of
p
= 0.026,
half of 0.053,
is feasible
for
potential recurring savings of about 50 percent
of existing loss at this iterative stage.
12

<!-- Page 18 -->
IS 397 (Part 4) :2003
. .
a
i
1,%
I
;<
I
I
I
I
I
I
I
I
I
I
I
I
I
I
I
I <
I
I
I
I
I
I
I(
I
I
I
I
I
I
I 4
1
I
;1
I
I
I
I
I
I
I
I
I
I
I
I
k
cm
t
Cn
g
&
w
13

<!-- Page 19 -->
IS 397 (Part 4) :2003
Table 7 Data on Picture
Tubes Processed
and Found Non-conforming
(Clauses
6.2,6.2.1
and 6.2.2)
Day
Number
Number Non-
/)-Chart
Standardised
Processed
conforming
p-values
n
d
p = dln
UCL =
LCL =
( --&
p+3 J-
p-3 Jm
&’-~(1-~)
(1)
(2)
(3)
(4)
(5)
(6)
(7)
I
2417
143
0.059
0.067
0.039
+ 1.3
2
2334
165
0.071
0.067
0.039
+ 3.9
3
954
63
0.066
0.075
0.03 I
+ 1.8
4
1104
55
0.050
0.075
0.03 I
-0.4
5
1246
40
0.032
0.072
0.034
-3.3
6
792
54
0.068
0.077
0.029
+1.9
7
1298
73
0.056
0.072
0.034
+ 0.5
8
321
12
0.037
0.091
0.015
-1.3
9
i 204
55
0.046
0.072
0.034
-1.1
10
576
15
0.026
0.081
0.025
-2.9
11
1151
59
0.051
0.073
0.033
-0.3
12
1256
32
0.025
0.072
0.034
4.4
13
1099
44
0.040
0.073
0.033
-1.9
14
811
98
0.121
0.077
0.029
+ 8.6
15
1073
65
0.061
0.074
0.032
+ 1.2
16
196
19
0.097
0.101
0.005
+ 2.8
17
1113
53
0.048
0.073
0.033
-0.7
18
I 066
40
0.038
0.076
0.030
-.2.2
19
828
38
0.046
0.077
0.029
-0.9
20
1083
33
0.030
0.073
0.033
-3.4
21
991
39
0.039
0.074
0.032
-2.0
22
1102
57
0.052
0.073
0.033
-0.2
23
I 226
60
0.040
0.072
0.034
-2.0
24
1140
90
0.079
0.073
0.033
+ 3.9
25
1093
65
0.059
0.073
0.033
+ 0.9
Total
27474
1467
10,
8
-4
.—
——
——
.
——
——
——
UCL
CL
LCL
FIG.4 STANDARDIZED
P-CHART
14

<!-- Page 20 -->
IS 397 (Part 4): 2003
ANNEX
A
(Clause
4.2.1 .3)
U(2L AND
LCL
FOR
CONTROL
CHART
ON NUMBER
OF DEFECTS
PER
100 UNITS
~+
01
02
W3
@4
05
ro
1“5
2“0
25
30
*5
4“0
4s
5“0
n
-+
10
20
30
40
50
60
70
80
30
100
120
140
160
180
200
250
300
350
400
450
500
600
700
800
3“10
0“00
’222
000
1°83
0“00
1“60
0“00
1“44
0’00
1‘-32
000
1“23
0“00
1“16
Omo
1“10
000
1“05
000
097
0“00
0“90
0“00
0“85
0“00
0“81
0“00
W77
0“00
0“70
000
065
0“00
0“61
croo
0“57
&oo
055
0’00
&52
0“00
0“49
0“00
0“46
0“00
044
0“00
444
0“00
3°20
OWo
2“65
000
2-32
Omo
2“10
04)0
1“93
mo
1“80
fYoo
1“70
000
1“61
000
1“54
Voo
1“42
0$00
1“33
0“00
1“26
000
1“20
0“00
1“15
0“00
1“05
000
(Y97
Omo
0“92
000
tY87
0“00
0“83
000
080
000
0“75
000
0“71
0-Wo
0-67
0“00
5“50
000
3“97
000
3“30
O’oo
2?)0
000
?62
0’00
2“42
000
226
OWo
2“14
0“00
2Q3
Woo
1’94
0“00
1“80
000
1“69
Owo
1“60
0“00
1-52
000
1“46
000
1“34
0“00
1“25
0“00
1“18
0“00
1“12
(POo
1“07
0“00
1“03
(MO
097
0“00
092
0“00
0“88
000
6W
0“00
4%4
mo
3“86
0’00
3“40
Omo
3“08
Omo
285
Omo
P67
Omo
2052
000
2“40
000
!?30
O@o
2“13
mo
2“00
000
1“90
Omo
1-81
000
1“74
mo
1%0
mo
1“50
Owo
1“41
0=00
1“35
0“00
1“29
000
1“25
Owo
1“17
0“00
1“12
0“00
1“07
(POo
7°21
O@O
5“24
0’00
437
cvoo
!V85
000
3“50
Omo
3“24
OfJo
3m4
000
2“87
O@
2“74
MO
2“62
Omo
244
0“00
?29
0“00
!218
0“00
2“08
O@
MO
000
1’84
0“00
1“72
Owo
1“63
0’00
1“56
MO
1“50
0“00
1“45
0“00
1“37
000
1“30
0“00
1“25
woo
1049
Owo
771
Wo
648
000
5“74
(m)
*24
000
Ik87
Om
459
000
435
0“00
416
woo
4W
Omo
3’74
O@o
3“54
(POo
3“37
000
3“24
0“00
3“12
owl
2“90
000
273
000
2“60
000
2“50
mo
2“41
woo
2“34
owl
2“22
0“00
2“13
woo
2“06
Ow
13”12
000
972
000
821
000
?31
Owo
6“70
000
624
000
5“89
0“00
5“61
0“00
Y37
0“00
5“17
000
4“85
Owo
*61
mo
440
0“00
424
o(x)
410
0“00
?82
0“00
3“62
000
3“46
0“00
3“34
Owo
3“23
0“00
$14
0“00
3“00
0“00
P89
011
2-80
&20
1!P42
0“00
11“49
Owl
975
0“00
871
lwo
8“oO
O@o
7“48
mo
7“07
000
6’74
0“00
647
0“00
624
(MO
5“87
Owo
5“59
0“00
5“35
0“00
5-16
0“00
Soo
Ow
4%8
0“00
445
0“00
427
O@o
412
000
400
0“00
3“90
010
3“73
0“27
Y60
0“40
3“50
050
1750
0“00
13”11
000
11°16
MO
1000
Owo
921
000
062
000
8“17
0“00
7“80
0“00
7“50
woo
7“24
Omo
&83
woo
&51
Omo
6“25
o “00
6“04
0“00
5“85
O@o
5“50
0“00
524
0“00
5“04
Omo
4“87
0“13
474
0’26
4“62
(Y38
#44
0“56
4’29
0“71
418
O“82
19”43
0“00
14”62
0“00
12”43
000
11“22
0“00
I(P35
000
971
0“00
921
0“00
8“81
000
8“48
0“00
8“20
0“00
7“74
0“00
7“39
0“00
7“11
0“00
6“87
0“00
6“67
0“00
6“29
0“00
600
0“00
5“78
0“22
5“60
0“40
5“45
0“55
5“32
0“68
5“12
0“88
4.96
1“04
484
1“16
21”25
0“00
16”05
0“00
1*75
000
1237
000
11”44
Omo
10”75
0’00
10”21
0’00
9“77
0“00
942
0“00
911
000
8“62
000
*24
000
7’94
0“00
7“68
000
7“47
000
7“05
0“00
6“74
026
650
050
tY31
069
6“15
0“85
6“01
099
5“79
1.21
5“62
1’38
5“48
1’52
22”97
0’00
1T42
000
I*95
0“00
1349
000
1249
000
11“75
Owo
11”17
000
l&71
Wo
KM2
0“00
Xmo
0’00
-948
000
9“07
000
8974
0“00
8“47
0“00
8’24
0“00
7“79
0“21
7“46
&54
7“21
0“79
7W0
1“00
6“83
1“17
6“68
1“32
6“45
1“55
6“27
1“73
6“12
1“88
2462
0“00
18”73
000
1612
(MO
14’56
0“00
13”50
000
12072
woo
1211
000
11“62
OwO
11”21
000
1086
Owl
1031
000
988
croo
9“53
0“00
9“24
0“00
9“00
owo
8“52
0“48
8“17
083
Tao
1“10
7%8
1“32
7“50
1“50
7“35
1“65
7“10
1“90
6.91
2’09
6“75
2“25
26-21
000
20”00
Owo
1725
000
l!Y61
0“00
14”49
0“00
13%6
0“00
13”02
0“00
1250
04)0
12-07
00)
11”71
000
11”12
000
10’67
0“00
10”30
0“00
1000
woo
9“74
0“26
9“24
0“76
8“87
1“!3
a59
1“41
835
1“65
816
1“84
8“OO
200
7“74
2“26
7“54
246
7“37
2“63
15

<!-- Page 21 -->
IS 397 (Part 4) :2003
ANNEX A — Contd.
UCL
AND
LCL
FOR
CONTROL
CHART
ON NUMBER
OF DEFECTS
PER
100 UNITS
+
900
W42
0-65
0“85
1“03
1“21
2W0
2“72
S“41
4“08
473
5“37
6“00
6’62
7“24
000
000
0“00
000
0“00
04M)
0“28
(Y59
092
1“27
163
2“00
2“38
2-76
1000
040
062
0“82
l@O
1“17
1“95
2“66
3“34
400
464
5“27
5“90
651
712
000
0“00
Ow
0“00
000
005
034
0“66
1“00
1“36
1“73
2“10
P49
2“88
1500
0“34
(P55
0“72
0089
1“05
1“77
245
solo
9“72
&34
495
5“55
614
673
000
(M)O
0“00
000
0“00
029
055
090
1“28
1“66
2“05
2“45
2“86
3“27
2000
0“31
050
067
0“82
0“97
1“67
2’32
2“95
3“56
416
475
5“34
5“92
650
0“00
0“00
000
woo
0“03
(Y33
068
1“05
1’44
1“84
2“25
2“66
3“08
W50
2500
0“29
0“47
0“63
0“78
092
1“60
2“23
2“85
3’45
4’04
462
5“20
5“77
&34
0“00
0“00
0“00
0“02
0“08
040
0’77
1“15
1“55
1“96
2“38
2“8(J
3“23
3“66
3000
0“27
(Y44
0%0
0“75
0“89
1“55
2“17
2“77
3“37
3“95
452
5“10
5“66
6“22
0“00
000
(rOo
0“05
0“11
0“45
0“83
1“23
1’63
2’05
2“48
2-90
3“34
3“78
5000
0“23
(P39
0“53
0“67
0“80
1“42
2“02
260
*17
3“73
429
0“00
001
485
5“40
5“95
@07
0’13
0“20
(Y58
098
1%0
1“83
2.27
2“71
3“15
3“60
4“05
5+
6’(J
7.0
~
9“0
I&o
12’0
14W
160
lWO
Zlvo
290
Wo
390
*O
4%
n
+
10
29”24
32”10
3483
37+6
40”00
44’86
49”50
53”95
58o25
62’43
72”43
81”96
91”12
100”00
108”64
0“00
000
0“00
0“00
000
0“00
000
0“00
0“00
0“00
000
0“00
Ow
0“00
0“00
20
22”43
2475
2&97
29”12
31“21
3Y24
3SP1O
4T83
46”46
WOO
58”54
6tY74
7469
0“00
82”43
90”00
0“00
0“00
000
0.00
0“00
000
moo
0“00
0“00
000
000
woo
0“00
0“00
30
19’42
21“49
23°49
25”43
27”32
30”97
34”49
37”91
41”24
0“00
4449
52”39
60”00
67’40
7464
81’74
0“00
0%)0
0“00
0“00
0“00
0“00
0“00
0“00
0“00
0“00
0“00
2“60
5“36
8“26
40
50
60
70
80
90
1-00
120
140
160
17”62
0“00
16-39
0“00
15”49
@oo
l&78
0“00
14’22
0“00
19’55
000
18”22
0“00
17”25
Ow
16”49
0“00
15”87
0“00
21”42
000
20W0
0“00
18°95
000
18-14
0“00
17’49
0“00
23”23
Ow
2i”7S
000
20”62
0“00
1976
0“00
25°00
0“00
23”42
0“00
28”43
0“00
2&70
000
31”75
000
2*87
mo
28”49
Ow
27”42
&58
2655
1“45
25”83
2“17
25”22
2“78
2#25
3“75
23”49
451
2P87
W13
34”97
0“00
32-97
0“00
31”49
(Y51
30’34
1“66
29’42
2-88
38”12
0“00
36”00
O@o
3443
1“57
33”21
2“79
32”23
3“77
41”21
000
38”97
1“03
37”32
2“68
3604
3“96
3YO0
5“00
4&72
55”98
1“28
*O2
46°21
53”24
3“79
676
w36
51”21
5“64
8“79
42”93
49”64
7“07
10”36
41”77
48-37
8“23
11“63
63-06
6“94
6(P1O
990
7000
10”00
6683
13”17
76”82
13”18
73”46
16”54
70-98
19”02
69”05
20’95
67”50
22”50
6621
23”79
22”25
0“00
21-34
0“00
25’42
000
24’42
woo
57”91
12’09
56”21
13”79
5*84
1&16
64”49
15”51
6268
17.32
2(Y61
0“00
2*62
0“38
-61”21
18-79
19”06
0“00
60”00
20’00
5*97
21”03
18”49
Omo
2000
0“00
1949
0“51
22’!75
1“05
28”65
3“35
2000
400
2&95
5’05
2614
Y86
31’42
458
30”73
5’27
2962
638
2W76
7“24
3+14
5“86
33”42
658
32”25
7“75
31”34
866
40”81
47’32
9“19
12”68
40-00
46”43
10”00
13”57
38”69
45”00
11”31
Km
37%8
43”89
12”32
1611
3686
42”99
1Y14
17”01
53”71
l&29
52”75
17”25
51-20
188o
5(MJO
!20wo
13”75
0“00
13”35
0“00
1T71
000
lr21
(POO
15”37
0“00
14”94
0“00
1425
000
13”71
(Y29
16-94
0“00
16”49
0“00
15”75
025
15”17
(P83
65’12
24-88
63”37
2663
62”01
27”99
22’39
1“61
21*49
251
2(T78
3“22
2@22
3“78
18”00
0“00
57”32
22”68
5&04
23-96
17”22
078
l&6 1
1“39
18”66
1’34
1602
1“98
1750
2“50
2?49
6951
2W6
7“94
3(P61
9“39
#03
2*97
55”00
25’00
61Y91
29’09
11”81
0“19
1Y27
(Y73
1471
1“29
16’12
1“88
16

<!-- Page 22 -->
IS 397 (Part 4): 2003
OF
DEFECTS
PER
100
UNITS
ANNEX A — Contd.
UCL
AND
LCL
FOR
CONTROL
CHART
ON
NUMBER
7’0
100
12”0
1+0
160
Iwo
20’0
2*O
3*O
3%0
4(PO
4*O
48”23
21”77
47”55
22”45
46”22
23”78
45”25
2475
180
11”48
052
200
11“20
080
12”92
1“08
12”61
1“39
120Z
1“98
11“58
2“42
14’32
1“68
lWO
MO
13”37
2“63
12”90
3“10
15’71
2“29
15”!!6
2“64
14”69
3“31
1*2O
3“80
17”07.
1975
2“93
425
16”71
1935
3’29
4’65
16”00
l&57
+00
5“4s
15”48
UPoo
*52
600
15”07
17”55
493
6-45
14”74
17”20
5“26
6“80
14”47
16”90
5’53
7“10
14”24
l&65
5’76
7“35
13”87
16”24
&13
7“76
13”59
l&93
6“41
8-07
13”35
15-67
6-65
8“33
13”16
15-46
6“84
8“54
13”00
1Y29
7“00
8“71
12”45
1*68
7°55
932
12”12
14”32
7“88
9“68
11”90
1408
&lo
992
11“73
13”90
827
10”10
11”34
1*47
&66
10”53
22’37
5“63
21”94
6W6
21”10
6“90
2M8
7“52
24”94
7“06
24”49
7“51
23”59
841
22”93
9“07
27-49
8“51
27”00
Wo
26-05
9“95
25”35
10”65
30%0
10”00
29”49
10”51
28-49
11”51
27”75
12”25
27-17
12-83
3618
42”25
IY82
17-75
35”61
41’62
14”39
18”38
34”49
40”39
15”51
19”61
33-66
39”49
l&34
20”51
54”14
25”86
53”42
26”58
52”00
28”00
50”95
29”05
60”00
30”00
59”23
3077
57”73
32”27
56”62
33”38
250
10065
1“35
300
10-24
1“76
33”02
3878
16”98
21”22
4449
25-51
50”14
29”86
55”76
34’24
350
9“93
2-07
400
9-67
2“33
11“24
2“76
1W97
3“03
12”54
3“46
13”81
4“19
20”00
8“00
22”41
9“59
24”80
11“20
32”50
38”22
17”50
21”78
43”87
26”13
“12-24
3“76
13”50
4“50
1961
8“39
22”00
10”00
24”36
11“64
24”00
12”00
26”71
13”29
49”49
3&51
3506
34”94
450
9“46
2“54
500
9“29
2“71
600
9“00
3“00
10”74
3“26
1(T55
3“45
1024
3“76
12”C0
4“00
11”79
421
11”46
+54
13”24
476
13-02
498
19”29
8“71
19”02
8“98
21”66
10”34
26”32
13”68
32”07
37”75
17”93
22”25
31’71
37”35
18-29
22o65
31”12
36”71
1888
23”29
43”37
2&63
4X.94
27”06
4225
27”75
48”94
31’06
48”49
31:51
47”75
32-25
54”49
35”51
54”00
36”00
53”22
$6”78
23”69
12”31
23”20
12”80
2&oo
14’00
25’48
“1452
21“37
10-63
20-90
11”10
12:67
5“33
1858
942
1824
9“76
20’54
11’46
22”81
13”19
25s07
1493
3(v67
3&21
19”33
23”79
41”71
28”29
47”17
32”83
52”61
37’39
700
8“78
3“22
1040
4-00
11”21
4“79
12””40
5“60
12-18
5“82
12”00
6“00
17”97
10”03
17”74
1026
17”55
10’45
20.~4
11”76
20”00
12”00
22”50
13”50
22”24
13”76
24”74
15’26
24”47
15’53
30”30
35-81
19”70
24”19
30”00
35”48
20’00
24”52
41”27
28”73
40”92
29”08
4671
33-29
46”32
33”68
52”12
37”88
51”71
38’29
800
8“60
3“40
900
8-45
3“55
9-81
*19
9“65
435
11”00
YOO
I(Y83
5“17
19”79
12”21
22”02
13”98
2P24
15”76
29’74
35”20
20’26
24”80
40”61
29”39
46-00
3’+”00
51”36
38’64
1090
8“32
3“68
9“51
*49
10”68
5-32
11“85
6“15
9“05
4“95
1019
5“81
11”32
6“68
l&90
11”10
19”10
12”90
21”29
1471
23”46
16”54
28”87
34”24
21”13
25”76
39”58
30”42
44”90
35”10
50”20
39-80
1500
7“90
4“10
l&51
11“49
20”85
15”15
23”00
17”00
28”35
33”67
21”65
26”33
2000
7“64
436
2500
7“47
4’53
3000
7“34
4“66
5000
7“04
4“96
8“77
923
8“59
5“41
8“45
5“55
990
6“10
9“70
fY30
ll”QI
699
1080
7“20
10%4
7’36
10”27
7“73
18”68
13”32
38”97
31”03
4*24
35”76
49’50
40”50
l&24
11-76
18”40
13”60
20”55
15”45
22”68
17-32
28’00
33”29
22”00
26”71
38”55
31”45
43’79
36”21
49”02
4!)”98
9“55
&45
9“20
6“80
16’05
11“95
18-19
13”81
20-32
15”68
22-45
17”55
27-74
33”00
22-26
27”00
38-24
31”76
37”51
32”49
43”46
36-54
42”68
37”32
48”67
41”33
47”85
42”15
8“12
5“88
15”59
12”41
17”70
1P30
19”80
1620
21”90
18”10
27”12
32-32
22”88
27”68
17

<!-- Page 23 -->
IS 397 (Part 4) :2003
ANNEX A — Conld.
UCL
AND
LCL
FOR
CONTROL
CHART
ON NUMBER
OF DEFECTS
PER
100 UNITS
z+
500
60’0
700
800
90”(J
10WO
12(VO
1400
IWO
1800
200@
25(Yo
300”0
35f%
40(YO
$
]0
117”08
133°48
149”37
16*85
l&J”OO 19*87
223”92
252”25
280”00
307”28
33*16
400”00
464”32
527”48
589”74
——
0“00
woo
woo
0“00
0“00
5“13
l&08
27”75
40000
52”72
65”84
100”00
13$68
172”52
21026
20
97”43
111.96
12612
140”00
153”64
167”08
193”48
2 t9”37
24*85
270-80
29487
356”07
416”19
475.50
53416
2“57
804
13”88
20”00
26”36
32-92
46”52
60”63
75”15
90”00
105”13
143”93
183”81
22W50
265”84
30
88”73
10T43
115”83
128”99
141”96
15#77
180000 20$81
22928
253”48
277”46
336”60
394”87
452”47
50954
11”27
17-57
2417
31”01
38”04
45”23
60”00
75”19
90”72
106”52
122”54
163-40
205”13
247”53
290”46
40
83”54
96.74
109”69
122-43
135”00
147”43
171”96
19fY12 220”00
243”64
267”08
325”00
382’16
438”74
49487
16”46
23”26
30”31
37”57
-45”00
52”57
68”04
83”88
100”00
116”36
132”92
175”00
217-84
261”26
305”13
50
80.00
92”86
10Y5o
117”95
130”25
142”43
166”48
190”20
213”67
236”92
260”00
317”08
373”48
429-37
48485
20”00
27”14
34”50
42”05
49”75
57-57
73”52
8!+80
106”33
123”08
140”00
182”92
226”52
270”63
315”15
60
77”39
90”00
102”40
114”64
126’74
138”73
162”43
185”83
208”99
231”96
25477
311”24
367”08
422”46
477”46
22”61
3000
37”60
45”36
53”26
61”27
77”57
94”17
111’01
128”04
145”23
188”76
232”92
277”54
322-54
70
75”35
8777
100”00
112”07
124”02
135”86
159”28
182”43
205”36
228”11
250’71
306”69
362”11
417”08
471-71
24”65
32”23
40”00
47”93
55”98
64’14
80”72
97”57
114”64
131”89
149’29
193”31
237”89
282”92
328”29
80
73”72
85”98
98’06
110’00
121”82
133”54
156”74
179”69
202-43
225-00
247”43
303”03
358”09
412”75
467”08
26”28
34”02
41”94
50”00
58°18
66”46
83-26
10031
117”57
13!kO0
152”57
196”97
241”91
287”25
332’92
90
72”36
84”49
96”46
108”28
120-00
131”62
15464
177”42
200”00
222”43
24472
300”00
354”77
40SP16
463”25
27’64
35”51
43”54
51”72
60”00
68”38
85”36
102”58
120”00
137”57
155”28
200”00
245”23
290”84
336”75
100
71’21
83-24
95”10
106”83
118”46
131%
152”86
175”50
197’95
220”25
242”43
297”43
351”96
406”12
460”00
28”79
3676
W90
53”17
61-54
7@O0
87”14
104”50
122”05
13975
157’57
202”57
246”04
293’88
340”00
120
69”36
81’21
92”91
104”49
115“98
127”39
150”o0 ‘172”40
194”64
216”74
238”73
293”30
347”43
401”23
454°77
30”64
38”79
4F09
55”51
6402
72”61
90”00
107”60
125”36
143”26
161”27
20670
252:57
298”77
345”23
140
67”93
79”64
91*2I
102+68
114”05
125”35
147”77
17VO0
192”07
21402
235’86
290”09
343”92
397”43
450”71
32”07
40’36
48”79
57”32
65”95
74”65
92-23
110-00
127”93
145”98
16414
209”91
256”08
302”57
349”29
160
66”77
78”37
89”84
101”21 112”50 123”72 145”98 168’06 190”00 211”82 233”54 287”50 341”08 39#37 447”43
33.23
41”63
50”16
58”79
67”50
76”28 9402
111“94 130”00 148”18 16&46 212”50 258”92 305”63 352”57
180
65”81
77”32
88”71 100”00 111”21 122”36 144”49 166”46 188”28 21000 231”62 285”36 338”73 391”83 444”72
34.19
42”68
51“29
60”00
68”79
77”64
95”51 113”54 131”72 150”00 168”38 21464 261”27 308”17 355”28
200
65’00
76”43
87”75
98”97 110”12 121-21 143.24 165.10 186.83 208.46 23VO0 283.54 336.74 389.69 442.43
35.00
43.57
52’25
61.03
69.83
78.79
9676
11#90
133.17 151.54 170.00 216’46 263.26 310.31 357.57
250
63”42
7v70
85.87
96.97 108.OO118.97 140078 -162.45 18400 205.46 22@83 280.00 332.86 385.50 437.95
36.58
45”30
54.13
6Y03
72.00
81”03
99.22 117.55 13&O0 15*54 173.17 22@00 267’14 31450 362.05
300
62.25
73”42
84.49
95.49 106.43 117.32 138.97 160.49 181.91 203.24 224’49 277.39 330.00 382.40 43464
37.75
46.58
55.51
64”51
73.57
82.69 101.03 119.51 13809
15&76 175”51 222.61 270.00 317.60 365”36
350
61.34
72.42
83.42
94.34 105”21 116”04 137.57 158.97 180.28 201.51 222’68 275.35 327.77 380.00 432.07
38’66
47”58
56.58
65.66
74.79
83.96 102.43 ]21.03 139’72 158.49 177.32 22465
272.23 320.00 367.93
400
60.61
71.62
82.55
93.42 104.23 115.00 136’43 157.75 178.97 200”12 221.21 273.72 325.98 378”06 43000
39.39
48”38
57.45
66”58
75.77
85.00 103.57 122.25 141.03 159.88 178.79 226.28 274.02 321.94 370”00
450
6000
70.95
81.83
92”65 103.42 114.14 135.49 156.73 177.89 198.97 220.00 272.36 324.49 376.46 428.28
40.00
49.05
58.17
67.35
76.58
85.86 10451
123.27 142.11 161.03 180’00 227.64 275.51 323.54 37172
500
59.49
70.39
81.22
92”00 102.73 113.42 134.70 155.87 176.97 198.00 218.97 271.21 323.24 375.1O 426.83
40’51
49.61
58.78
68.00
77.27
86.58 105.30 12413 143.03 162.00 181.03 228.79 276.76 324.90 373.17
600
58.66
69.49
80.25
90.95 101”62 112’25 133.42 154.49 175.49 196.43 217.32 269.36 321.21 372.91 424.49
41.34
50.51
59.75
69.05
78”38
87.75 10.6.58 125.51 144.51 163.57 182’68 230”64 27&79 327.09 375”51
700
58.02? 68.78
79.49
90.14 100.76 111.34 132.42 153.42 174.34 195.21 216”04 267.93 319%4 371.21 422.68
41.98
51”22
60”51
69.86
79.24
88.66 107.58 126.58 145”66 16*79
183.96 232.07 280.36 328.79 377.32
800
57.50
68.22
78.87
89.49 100.06 110.61 131”62 152”55 173.42 194”23 215.00 266”77 318.37 369.84 421.21
4~.50
51.78
61.13
70”51
79.94
89.39 108.38 127.45 146.58 165077 185.00 233.23 281.63 330.16 378.79
18

<!-- Page 24 -->
IS 397 (Part 4): 2003
ANNEX A — Concluded
UCL
AND
LCL
FOR
CONTROL
CHART
ON
NUMBER
OF DEFECTS
PER
100 UNITS
d +
50@0
604)0
7000
8W80
WOO
100
1200
14&0
160-0
IWO
200”0
2500
3000
3W0
40W0
n
4
900
57”07
67”75
78”37
8&94
99”49
llO”oo
130”95
151”83
172”65
193”42
214”14
265-81
317”32
368-71
4W”O0
42-93
52”25
61”63
71-06
80’51
90”00
109”05
128”17
147’35
166”58
185”86
234”19
282”68
331”29
380’00
1000
56-71
67-35
77”94
88”49
99”00
109”49
13@39
151”22
172”09
192”73
213”42
265”00
316”43
367”75
413”97
43”29
52”65
62W6
71“51
81-00
90’5[
109”61
128’78
148”00
167”27
188”58
235”00
283”57
332”25
38] ’03
1500
5748
6600
76°48
86”93
97”35
107”75
128”49
149”17
169”80
190”39
218”95
262”25
313”42 364’49
415”49
44-52
54”00
63”52
73”07
82”65
92-25
111“51 13083
150”20
169”61
189”05
237”75
28658
335’51
38451
2000
5474
65”20
‘75”61
86”00
96”35
106”71
127’35
147”94
168”49
189”00
209-49
26061
311“62
362”55
413”42
45”26
5480
6*39
74”00
83”64
93”29
112”65
132”06
151“51
171”oo
190”51
239”39
28838
337”45
386”58
2500
54”24
6465
7Y02
85”37
95”69
10600
12657
147”10
167”59
188”05
208”49
25949
31039
361”22
412”00
45-76
5Y35
6498
74”63
8+31
9*OO
113”43
132-30
152”41
171”95
191”51
240”51
289”61
33878
38800
3000
53”87
6424
7*58
8490
S5”20
105”48
126”00
146”48
16693
187”35
207”75
258”66
30949
360”25
410”95
46-13
55”76
.65”42
75”10
arao
9&52
11*OO
133”52
153”07
172”65
192”25
241-34
290’51
339”75
389’05
5000
53.00
63”29
73s55
83”79
94”02
10#24
12*65
145”02
16S37
185”69
2of3@3 256”71
307”35 357”94
408”49
47”00
56”71
6645
76%!1
85”98
95”76
11Y35
13498
15*63
174”31
19400
243”29
292”65
342”06
391”51
19

<!-- Page 25 -->
IS 397 (Part 4) :2003
ANNEX B
(Foreword)
COMMITTEE
COMPOSITION
Statistical Methods for Quality and Reliability Sectional Committee, MSD 3
Organization
Kolkata University, Kolkata
Bharat Heavy Electrical
Limited, Hyderabad
Continental Devices India Ltd, New Delhi
Directorate General of Quality Assurance, New Delhi
Laser Science and Technology Centre, DRDO, New Delhi
Escorts Limited, Faridabad
HMT Ltd, R & D Centre, ‘Bangalore
Indian Agricultural Statistics Research Institute, New Delhi
Indian Association for Productivity, Quality & Reliability, Kolkata
Indian Institute of Management, Lucknow
Indian Statistical Institute, Kolkata
National Institution for Quality sod Reliability, New Delhi
Powergrid Corporation of India Ltd, New Delhi
SRF Limited, Chennai
Standardization, Testing and Quality Certification Directorate,
New Delhi
Tata Engineering and Locomotive Co Ltd, Jamshedpur
University of Delhi, Delhi
In personal capacity (B-109, Malviya Nagar,
New Delhi 110017)
In personal capacity
(20/1, Krishna Nagar, Saf2arjung Enclave,
New Delhi 110029)
BIS Directorate General
Representative(s)
PROFS. P. MUKHEJUEE
(Chairman)
SHJUS. N. JHA
SHRIA.V.KJUSHNAN
(Alternate)
DR NAWNKAPUR
SHRIVIPULGUPTA(Alternate)
SHRIS. K. SRIVASTVA
LT-COLP. VIJAYAN(Alternate)
DR ASHOKKUMAR
SHJUC. S. V. NARENDRA
SHRJK. VIJAYAMMA
DR S. D. SHAIUMA
DR A. K. SRIVASTAVA
(Alternate)
DR B. DAS
PROFS. CHAKRABORTV
PROFS. R. MOHAN
PROFARVINDSETH(Alternate)
SHRJ Y. K. BHAT
SHRJG. W. DATSV(Ahernafe)
DR S. K. AGARWAL
SHRJD. Ctmrcwaorrw (Alternate)
SHRIA. SANJEEVA
RAO
SHJUC, DESIGAN(Alternate)
SHRIS. K. KIMOTHI
SHruP. N. SRIKANTH
(Alternate)
SHRIS. KUMAR
SHIUSHANTISARUP(Alternate)
PROFM. C. AGRAWAL
PROFA, N. NANKANA
SHIUD. R. SEN
SHRIP. K. GAMBHIF+
Director
& Head (MSD)
[Representing Director General (Ex-o@cio)]
Member Secretary
SHRI LALITKUMARMEHTA
Deputy Director (MSD), BIS
Basic Statistical Methods Subcommittee, MSD 3:1
KolkataUniversity,Kolkata
PROF S. P. MUKHERJEE(Convener)
Laser Science and Technology Centre, DRDO, New Delhi
DR ASHOK KUMAR
Indian Agricultural Statistics Research Institute, New Delhi
DR S. D. SHARMA
(Continued on page21 )
20

<!-- Page 26 -->
IS 397 (Part 4): 2003
(Conrirruedfrompage 20)
Organization
Indian Association for Productivity, Quality and Reliability, Kolkata
Indian Institute of Management, Lucknow
Indian Statistical Institute, Kolkata
National Institution for Quality and Reliability, New Delhi
Powergrid Corporation of India Ltd, New Delhi
Standardization, Testing and Quality Certification Directorate,
New Delhi
Tata Engineering and Locomotive Co Ltd, Pune
University College of Medical Sciences, Delhi
University of Delhi, Delhi
Impersonal capacity (B-109, Ma!viya Nagar, New Delhi l10017)
In personal capacity
(20/1, Krishna Nagar, Safdaq”ungEnclave,
New Delhi [10029)
Representative(s)
DR B. DAS
DRA. LAisnu(,41fernare)
PROFS. CHAKRABORTV
PROFS. R. MOHAN
SHRI Y. K. BHAT
Ssw G. W. DATSV(Aherrrale)
DR S. K. AGARWAL
.SHRI S. K. KIMOTHI
SHRI SHANTISARVP
DR A. INORAYAN
PROF M. C. AGRAWAL
PROF A. N. NANKANA
-SHFUD. R. SEN
Panel for Process Control, ‘MSD 3.
l/P-2
In personal capacity (B-J 09, Malviya Nagar, New Delhi 110017)
PROF A. N. NANKANA(Convener)
National Institution for Quality and Reliability, New Delhi
SHRI Y. K. BHAT
Powergrid Corporation of India Limited, New Delhi
DR S. K. AGARWAL
Standardization, Testing and Quality Certification Directorate,
SHRI S. K. KiMOTHI
New Delhi
Tata Engineering and Locomotive Co Ltd, Pune
SHRI SHANTISARUP
In personal capacity (20/[, Krishna Nagar, Sajiiarjung Enclave,
SHIU D. R. SEN
New Delhi 110029)
21

<!-- Page 27 -->
Bureau of Indian
Standards
BIS is a statutory
institution
established
under the Bureau
of Indian
Standards
Act,
1986 to promote
harmonious
development
of the activities of standardization,
marking and quality certification
of goods
and attending to connected matters .in the country.
Copyright
BIS has the copyright of all its publications. No part of these publications may be reproduced in any form
without the prior permission
in writing of BIS. This does not preclude
the free use, in the course of
implementing
the standard, of necessary details, such as symbols and sizes, type or grade designations.
Enquiries relating to copyright be addressed to the Director (Publications), BES.
Review
of Indian
Standards
Amendments are issued to standards as the need arises on the basis of comments. Standards are also reviewed
periodically; a standard along with amendments is reaffirmed when such review indicates that no changes are
needed; if the review indicates that changes are needed, it is taken up for revision. Users of “Indian Standards
should ascertain that they are in possession of the latest amendments or edition by referring to the latest issue of
‘BIS Catalogue’ and ‘Standards: Monthly Additions’.
This Indian Standard has been developed from Doc : No.
MSD 3 (220).
Amendments
Issued Since Publication
Amend No.
Date of Issue
Text Affected
BUREAU OF INDIAN STANDARDS
Headquarters :
Manak Bhavan, 9 13ahadurShah Zafar Marg, New Delhi 110002
Telegrams : Manaksanstha
Telephones :23230131,23233375,2323
9402
(Common to all offices)
Regional Offices :
Telephone
Central
:
Eastern
:
Northern
:
Southern
:
Western
:
Manak Bhavan, 9 Bahadur Shah Zafar Marg
{
23237617
NEW DELHI 110002
23233841
1/14 C.I.T. Scheme VII M, V. I. P. Road, Kankurgachi
{
23378499,23378561
KOLKATA 700054
23378626,23379120
SCO 335-336, Sector 34-A, CHANDIGARH 160022
{
603843
609285
C.I.T. Campus, IV Cross Road, CHENNAI 600113
{
22541216,22541442
22542519,22542315
Manakalaya, E9 MIDC, Marol, Andheri (East)
~2832
9295,28327858
MUMBAI 400093
128327891,28327892
Branches : AHMEDABAD. BANGALORE. BHOPAL. BHUBANESHWAR. COIMBATORE. FARIDABAD.
GHAZIABAD.
GUWAHATI.
HYDERABAD.
JAIPUR. KANPUR. LUCKNOW.
NAGPUR.
NALAGARH. PATNA. PUNE. RAJKOT. THIRUVANANTHAPURAM.
VISAKHAPATNAM.
Printed at Prabhat Offset Press, New Delhi-2
