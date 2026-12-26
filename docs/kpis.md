# Reading the dashboard KPIs

**English** | [Français](kpis.fr.md)

The trips cover November 2024 to January 2025. For each page, here is what the KPIs measure
and which decisions a bike share operator can draw from them.

## Fleet usage

![Fleet usage page](powerbi/usage.png)

| KPI | Value | Calculation |
|---|---|---|
| Trips | 8,142,600 | trips from 1 min to 24 h, without duplicates |
| Trips per day | 88,507 | trips / days observed |
| Electric bike share | 69.2% | electric bike trips / total |
| Average duration | 10.9 min | trip minutes / trips |

The daily average hides a sharp seasonal drop: 123,603 trips per day in November,
68,516 in January. Winter therefore leaves room to take bikes off the street and service them
before spring.

The hourly table helps schedule teams. On weekdays, demand peaks at 8 am and again at 5 pm.
On Tuesdays at 5 pm, the system records about 9,500 trips in one hour, against 4,000 at 10 am.
Bikes must be in place before these two peaks. At weekends, demand is spread over
the afternoon and rebalancing can wait until late morning.

More than two trips in three are electric. Much of the service therefore depends
on battery charging.

## Weather impact

![Weather impact page](powerbi/meteo.png)

| KPI | Value | Calculation |
|---|---|---|
| Effect of rain | -44% | trips in the rain / trips expected in dry weather |
| Effect of snow | -30% | same calculation, over 56 hours of snow |
| Trips per hour by temperature | 2,383 below 0 °C, 8,196 from 15 °C | trips / hours observed |

Rain is more frequent at certain hours and in certain months. To isolate its effect,
each hour is compared with the dry hours of the same month, at the same time and on the same type of day
(weekday or weekend). The drop is 40% in light rain and 52% from 1 mm per hour.

A rain forecast can therefore justify fewer rebalancing rounds the next day,
or bringing maintenance work forward. The effect of snow is less certain, because 56 hours
out of 2,208 is a small sample.

The temperature chart is a raw comparison. The mildest hours fall mostly
in the daytime and in November, which explains part of the gap.

## Equipment wear

![Equipment wear page](powerbi/usure.png)

| KPI | Value | Calculation |
|---|---|---|
| Station uptime | 93.7% | average of the published monthly rates, January 2024 to January 2025 |
| Repairs per month | 26,782 | bike repairs, average from January to November 2024 |
| Repairs per 1,000 trips | 7.0 | repairs / trips, over the same months |
| Fleet checked per month | 58.7% | distinct bikes checked or repaired / average fleet |
| Station visits per month | 4,699 | technician visits to stations |
| Intensity of use | 4.7 to 19.2 min | trip minutes per dock per day, depending on the borough |
| Out-of-service bikes | 11.7% | out-of-service bikes / bikes at stations, on December 25, 2026 |

The first five KPIs come from Citi Bike's
[monthly operating reports](https://citibikenyc.com/system-data/operating-reports).

Maintenance did not keep up with demand. Between January and October 2024, trips rose
from 1.9 to 5.1 million per month, while repairs fell from 27,307 to 24,385.
That is 14.5 repairs per 1,000 trips in January and 4.7 in October. The share of the fleet
checked during the month went from 64.9% in June to 50.0% in November. An operator can use this
to plan workshop staffing before the summer.

Station uptime fell from 95.3% in February 2024 to 92.1% in November, before
recovering to 93.5% in January 2025. Across 2,216 stations, those three lost points are equivalent
to about 70 stations being down all the time. Station visits stayed stable,
between 4,518 and 4,917 per month. The reports do not give the cause of the downtime.

The December 2024 and January 2025 reports show exactly the same repairs (21,302)
and the same number of bikes checked (18,159) as November's. These values appear to have been copied
and are not used.

The reports have no breakdown by borough, so the last chart uses the real-time feed:
in the Bronx, one bike in four at stations (25.7%) could not be rented, against
8.4% in Manhattan, where docks are used four times as much. Heavy use alone therefore does not explain
this gap. The chart rests on 120 snapshots from a single day, two years after
the trips. It shows where to look first, but is not enough to base a decision on.

## Profitability

![Profitability page](powerbi/rentabilite.png)

| KPI | Value | Calculation |
|---|---|---|
| Revenue | $34.9M | public prices applied to each trip + share of memberships |
| Cost | $36.7M | wear per minute + operations per trip |
| Margin rate | -5.3% | (revenue - cost) / revenue |
| Loss-making stations | 54% | stations with a negative margin / active stations |

These amounts are estimates, calibrated on the 2024 accounts published by NYC DOT. They only count
money paid by riders. In 2024, sponsorship brought in another $12.7M, and that is what made
the system profitable: without it, 2024 would have ended at -3.0%.

The bike type filter gives the most useful result. An electric trip earns $5.19
and costs $4.50. A classic trip earns $2.25 and costs $4.54, because the first 45
minutes are included for members. The real gap is probably smaller: the model applies
the same cost per minute to both types, although an electric bike also needs batteries.

On the map, the stations around Central Park stand out. 7 Ave & Central Park South makes
$43,343 over three months. A breakdown there costs more than elsewhere, which makes
these stations the first to monitor.

The Bronx is the only borough where revenue per trip ($5.66) exceeds cost ($4.67).
This result calls for caution, because reduced-price memberships cannot be identified
in the data and revenue there may be overestimated.
