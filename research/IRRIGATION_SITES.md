# Sites for the irrigation scheme

Found by `tools/find_irrigation_sites.py` along the documented irrigation canals (research/RIVER_NETWORK.md): the primary canals of the Eridu region, the survey canals
between Uruk and Larsa and the channel network of Jotheri et al. 2018, only those 10 to 14 m wide (the model's canal is 10 m). The scheme needs 150 m along the canal and 94 m
across, no other canal or river inside, 200 m from any city, 150 m from the wall of Uruk, and where there are terrain rasters (the patch of Uruk) no water but its own
canal and a ground within 1.5 m. Metres are east (x) and south (z) of Uruk's tell; the bearing is that of the model's front (the scheme side).

Placed: `irrigation_works_uruk` (canal jotheri_037), `irrigation_works_larsa` (canal canal_w2).

306 sites at least 1.5 km apart (before the selection of the three), nearest to a city first:

| # | canal | width m | source | nearest city | city m | x | z | bearing |
| --- | --- | --- | --- | --- | --- | --- | --- | --- |
| 0 | canal_w2 | 14 | survey | larsa | 1810 | 18883.3 | 5051.8 | 347.7 |
| 1 | jotheri_037 | 10 | jotheri2018 | uruk | 1901 | 181.4 | 1892.0 | 347.8 |
| 2 | jotheri_118 | 14 | jotheri2018 | larsa | 1937 | 21084.0 | 5910.1 | 298.8 |
| 3 | jotheri_162 | 10 | jotheri2018 | larsa | 2045 | 22409.6 | 3632.9 | 109.0 |
| 4 | jotheri_050 | 10 | jotheri2018 | uruk | 2234 | 2221.8 | -233.2 | 178.9 |
| 5 | jotheri_037 | 10 | jotheri2018 | uruk | 2823 | -1326.2 | 2491.7 | 90.1 |
| 6 | jotheri_036 | 10 | jotheri2018 | uruk | 2882 | -111.9 | -2879.6 | 45.8 |
| 7 | jotheri_118 | 14 | jotheri2018 | larsa | 3164 | 19081.8 | 1223.1 | 83.1 |
| 8 | jotheri_162 | 10 | jotheri2018 | larsa | 3316 | 23217.5 | 2316.5 | 335.5 |
| 9 | jotheri_049 | 10 | jotheri2018 | uruk | 3337 | 2494.5 | 2216.2 | 116.2 |
| 10 | jotheri_049 | 10 | jotheri2018 | uruk | 4209 | 1866.8 | 3772.8 | 106.0 |
| 11 | jotheri_026 | 10 | jotheri2018 | uruk | 4291 | -2170.6 | -3701.4 | 77.4 |
| 12 | jotheri_063 | 10 | jotheri2018 | uruk | 4480 | 4338.2 | -1117.4 | 278.2 |
| 13 | jotheri_037 | 10 | jotheri2018 | uruk | 4490 | -1852.7 | 4090.4 | 296.1 |
| 14 | jotheri_118 | 14 | jotheri2018 | larsa | 4683 | 21815.0 | 8561.2 | 71.6 |
| 15 | jotheri_118 | 14 | jotheri2018 | larsa | 4736 | 17686.6 | 221.9 | 215.0 |
| 16 | canal_c6 | 14 | survey | uruk | 4755 | 4242.2 | 2148.5 | 216.5 |
| 17 | jotheri_036 | 10 | jotheri2018 | uruk | 4837 | 881.4 | -4756.2 | 115.9 |
| 18 | jotheri_107 | 10 | jotheri2018 | larsa | 4935 | 16115.7 | 1671.7 | 264.4 |
| 19 | jotheri_162 | 10 | jotheri2018 | larsa | 4990 | 24708.6 | 1545.7 | 335.7 |
| 20 | jotheri_049 | 10 | jotheri2018 | uruk | 5240 | 793.2 | 5179.4 | 117.9 |
| 21 | jotheri_063 | 10 | jotheri2018 | uruk | 5361 | 4584.9 | -2777.6 | 91.2 |
| 22 | jotheri_050 | 10 | jotheri2018 | uruk | 5629 | 5628.1 | -80.8 | 200.6 |
| 23 | jotheri_125 | 10 | jotheri2018 | larsa | 5741 | 16414.0 | 8205.9 | 358.2 |
| 24 | jotheri_026 | 10 | jotheri2018 | uruk | 5871 | -2540.1 | -5293.4 | 61.2 |
| 25 | jotheri_037 | 10 | jotheri2018 | uruk | 5994 | -2743.6 | 5329.2 | 294.2 |
| 26 | jotheri_125 | 10 | jotheri2018 | larsa | 6083 | 17414.7 | 9381.9 | 65.9 |
| 27 | jotheri_125 | 10 | jotheri2018 | larsa | 6103 | 14900.1 | 6701.7 | 38.9 |
| 28 | jotheri_107 | 10 | jotheri2018 | larsa | 6177 | 15921.5 | -145.6 | 251.6 |
| 29 | jotheri_162 | 10 | jotheri2018 | larsa | 6230 | 26619.1 | 4683.5 | 110.2 |
| 30 | jotheri_036 | 10 | jotheri2018 | uruk | 6266 | 1872.2 | -5980.0 | 134.6 |
| 31 | jotheri_049 | 10 | jotheri2018 | uruk | 6288 | 4954.7 | 3871.3 | 63.9 |
| 32 | jotheri_080 | 10 | jotheri2018 | larsa | 6422 | 14518.3 | 1550.9 | 25.9 |
| 33 | jotheri_162 | 10 | jotheri2018 | larsa | 6500 | 26189.3 | 1103.6 | 232.4 |
| 34 | jotheri_049 | 10 | jotheri2018 | uruk | 6521 | -169.2 | 6518.5 | 98.8 |
| 35 | jotheri_162 | 10 | jotheri2018 | larsa | 6719 | 26929.9 | 2439.3 | 233.9 |
| 36 | jotheri_063 | 10 | jotheri2018 | uruk | 6877 | 6053.7 | -3262.3 | 21.2 |
| 37 | jotheri_125 | 10 | jotheri2018 | larsa | 6984 | 18474.3 | 10799.5 | 282.7 |
| 38 | jotheri_050 | 10 | jotheri2018 | uruk | 7119 | 7100.7 | 507.1 | 7.2 |
| 39 | jotheri_118 | 14 | jotheri2018 | larsa | 7151 | 23496.7 | 10544.7 | 237.0 |
