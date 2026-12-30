import forecast from '../Data/Outputs/Dashboard/forecast.json';
import evidence from '../Data/Outputs/Dashboard/evidence.json';
import data from '../Data/Outputs/Dashboard/data.json';
const run = forecast.example.quarters;
const low = run.reduce((a, b) => a.capacity_pct < b.capacity_pct ? a : b);
const end = run[run.length - 1];
const peak = run.reduce((a, b) => a.capacity_pct > b.capacity_pct ? a : b);
const full = (row: (typeof run)[number]) => row.capacity_pct.toFixed(1) + '%';
const period = (row: (typeof run)[number]) =>
  ['Jan–Mar', 'Apr–Jun', 'Jul–Sep', 'Oct–Dec'][row.quarter - 1] + ' ' + row.year;
const shore = (row: (typeof run)[number]) =>
  forecast.example.shorelines[String(run.indexOf(row)) as keyof typeof forecast.example.shorelines];
const chosenRun = forecast.example.number.toLocaleString('en-GB');
const selectionReason = `I chose <b>run ${chosenRun}</b> because its lowest storage, final storage and typical quarterly changes were close to the medians across all 10,000 runs.`;
const metres = (value: number) =>
  value.toLocaleString('en-GB', { minimumFractionDigits: 2, maximumFractionDigits: 2 });
const parts = [
  { name: 'Understanding the past', period: '2010–2026', start: 0 },
  { name: 'Exploring the future', period: '2027–2036', start: 16 },
];
const drivers = [
  [
    'Hills',
    'Rain and forests',
    'Rain feeds the rivers. Forests and soil help slow the flow of water into streams.',
  ],
  [
    'Reservoir',
    'Water in and out',
    'The Northern Collector Tunnel can bring water from other rivers. The amount drawn for Nairobi also affects how full the dam stays.',
  ],
  [
    'Nairobi',
    'Water reaching homes',
    'Population growth increases demand. Burst pipes and leaks reduce the water reaching households. To make up for these losses, Nairobi Water may need to draw more water from the reservoir. Illegal connections can also make it harder to track how much water people use.',
  ],
];
const reported = [
  ['Apr 2017', '21%'],
  ['Dec 2017', '37.98%'],
  ['Dec 2019', '94.14%'],
  ['Dec 2021', '69%'],
  ['Dec 2025', '≈84%'],
  ['Dec 2026', '46.78%'],
];
const quarters = data.rows.filter((r) => r.q === 4);
const estimateFor = (year: number) => quarters.find((r) => r.year === year)!;
const comparisons = reported.slice(1).map(([date, value], index) => {
  const year = Number(date.slice(-4));
  const reading = ['Year’s peak', '11 Dec', '7 Dec', 'Around 20 Dec', '20 Dec'][index];
  return { year, reading, value, estimate: estimateFor(year) };
});
const scenes = [
  [
    'Origins',
    'Understanding the past',
    'story-dam.jpg',
    'The blue area shows the estimated shoreline in late 2026. The figures for this period are provisional.',
    `I followed the changing water level at Ndakaini Dam in Murang’a County from <b>2010 to 2026</b> using satellite images.`,
    `Ndakaini, also called Thika Dam, opened in 1994. It can hold <b>70 million cubic metres</b> of water. Much of Nairobi’s water comes from here.`,
  ],
  [
    'The Aberdares',
    'Where does the water come from?',
    'story-forest.jpg',
    'Green marks the Aberdare Forest Reserve. Blue shows streams that feed the dam.',
    `Rain falling in the Aberdares feeds the <b>Thika, Githika and Kayuyu</b> rivers. Nairobi Water identifies these as the three main rivers supplying Ndakaini.`,
    `Smaller streams join these rivers on the way to the dam.`,
  ],
  [
    'Rain and rivers',
    'Where does the rain go?',
    'story-basin.jpg',
    'Rain falling inside the yellow line can flow towards Ndakaini.',
    `The hills around Ndakaini guide rainwater into streams that feed the dam. This area is called the catchment.`,
    `The Aberdare Forest Reserve covers <b>44.78 km²</b> of Ndakaini’s 71.79 km² catchment. That’s 62.4% of the area.`,
  ],
  [
    'Water extent',
    'How far did the water reach?',
    'story-low.jpg',
    'Drag the handle to compare late 2017 with mid-2024.',
    `In late 2017, water covered just <b>1.04 km²</b>. By mid-2024, it covered <b>2.45 km²</b>, more than twice as much.`,
    `Look at the narrow valleys on the left. The water reached much farther up them in 2024.`,
  ],
  [
    'Storage',
    'How full was the dam?',
    '',
    'A view across the valley in late 2026. The dashed line shows the full water level.',
    `By late 2026, I estimated that Ndakaini was <b>43.7% full</b>. It held about 30.56 million cubic metres of water.`,
    `The water sat about <b>15 metres below</b> the level it reaches when the dam is full.`,
  ],
  [
    'Flow',
    'How much water flowed in?',
    'story-basin.jpg',
    'Blue shows water flowing towards the dam. Orange marks a possible route downstream.',
    `From October to December 2019, I estimated that the rivers brought in about <b>six cubic metres of water every second</b>.`,
    `The available records cover 2010 to 2021. They leave the amount of water released from the dam uncertain.`,
  ],
  [
    'Findings',
    'Water levels often fell towards year-end',
    '',
    'The line tracks water levels. Open circles mark gaps I filled using nearby dates.',
    `Water levels fell towards the end of the year in <b>13 of the 17 years</b> I studied. In late 2026, the level fell by about <b>7.4 metres</b>.`,
    `I estimated that the dam was <b>22.5% full</b> in late 2017. By mid-2024, it had recovered to <b>81.9%</b>.`,
  ],

  [
    'Storage history',
    'Has Ndakaini ever held less water?',
    '',
    'These figures come from reports on selected dates. The December 2017 figure was the highest that year.',
    `On 20 December 2026, the dam was reported to be <b>46.78% full</b>. Around the same time in 2025, it was about 84% full.`,
    `In April 2017, it was only <b>21% full</b>. By December 2019, the dam was overflowing.`,
  ],
  [
    'Year-end storage',
    'How unusual was the 2026 drop?',
    '',
    'Select a year to see how much water the dam held towards year-end.',
    `Six earlier years had lower estimates for October to December. What stood out in 2026 was <b>how fast the water level fell</b>.`,
    `In 2026, storage fell from <b>67.3% to 43.7%</b> between the last two quarters. Only 2015 saw a bigger fall over the same period.`,
  ],
  [
    'Checking the figures',
    'How close were the estimates?',
    '',
    'Reports give readings on specific dates. My estimates cover October to December.',
    `On 20 December 2026, the dam was reported to be <b>${comparisons[4].value} full</b>. My estimate for October to December was <b>${estimateFor(2026).capacity.toFixed(2)}%</b>. That’s 30.56 million cubic metres, about 2.18 million less than the reported 32.74 million.`,
    `In 2019, the dam was <b>${comparisons[1].value} full</b> on 11 December. My three-month estimate was <b>${estimateFor(2019).capacity.toFixed(2)}%</b>. Clouds hid the dam the day before the reading. By 15 December, the satellite showed water covering <b>2.29 km²</b>, well above the three-month estimate of 1.50 km². The dam appears to have filled quickly.`,
  ],
  [
    'Rainfall',
    'How dry was it?',
    '',
    'Rainfall in October and November. The first bar shows the long-term average.',
    `The area around Ndakaini received <b>22.5% less rain than usual</b> in October and November 2026. Nairobi Water also reported less water flowing into the dam.`,
    `October and November were even drier in 2025. Yet the late-year drop was only 1.6 metres, compared with 7.4 metres in 2026.`,
  ],
  [
    'Forest change',
    'How much tree cover was lost?',
    '',
    'Choose a year to see how much tree cover was lost. The record ends in 2025.',
    `From 2010 to 2025, the land feeding Ndakaini lost <b>289 hectares</b> of tree cover. Of that, 110 hectares were inside the forest reserve.`,
    `The largest loss inside the reserve came in 2014. Satellite images show where trees disappeared, but the reason for the loss is often unclear.`,
  ],
  [
    'Water in and out',
    'More water out than in',
    '',
    'Nairobi Water reported this imbalance in December 2026.',
    `When more water leaves the dam than enters it, the amount stored falls. Nairobi Water reported that this was happening in December.`,
    `I estimated that the dam held <b>16.56 million cubic metres less water</b> in the last three months of 2026 than in the previous three. The report gave no clear indication of how long the imbalance lasted.`,
  ],
  [
    'The 2026 drop',
    'How far did the water fall?',
    '',
    'The two estimates show how full the dam was before and after the fall.',
    `I checked the shoreline in three ways. Each showed a fall of <b>about seven to eight metres</b> in late 2026.`,
    `One October image showed unusually little water. Leaving it out raised my estimate from <b>43.65% to 44.71% full</b>. The dam still held much less water than three months earlier.`,
  ],
  [
    'Nairobi water supply',
    'What did this mean for Nairobi?',
    '',
    'How much water Nairobi needed and how much it produced each day in December 2026.',
    `Nairobi Water estimates that Ndakaini supplies about <b>84% of the city’s water</b>. In December 2026, the city revised its rationing schedule.`,
    `Nairobi was short of about <b>240 million litres a day</b>, roughly a quarter of what the city needed.`,
  ],
  [
    'Conclusion',
    'What did we learn?',
    '',
    'Three turning points in Nairobi’s water supply.',
    `Ndakaini has recovered from low levels before. Even as the dam filled in 2019, households still faced rationing.`,
    `In late 2026, rain was scarce and more water was leaving the dam than entering it. <b>What could that mean for the next ten years?</b>`,
  ],
  [
    'Looking ahead',
    'Exploring the future',
    '',
    `The blue line shows run ${chosenRun}, one of 10,000 baseline runs.`,
    `How much water could Ndakaini hold from <b>2027 to 2036</b>? I used <strong class="simulationName">Monte Carlo simulation</strong> to explore 10,000 possible futures for each scenario.`,
    selectionReason,
  ],
  [
    'Water supply factors',
    'What could change the outlook?',
    '',
    'Select each stage to follow the water from the Aberdares to Nairobi.',
    `Rainfall, forest health and water from other rivers affect how much water reaches Ndakaini.`,
    `A growing city needs more water. Burst pipes and leaks can increase the amount Nairobi Water needs to draw from the dam.`,
  ],
  [
    'Monte Carlo simulation',
    'How Monte Carlo simulation works',
    '',
    'The bright blue line is the run I chose for Chapter 17. Each other line shows a different possible future.',
    `I used <b>17 years of records</b> to explore how wet and dry periods could affect the dam. Each run follows a different sequence of wet and dry periods.`,
    selectionReason,
  ],
  [
    'Water level outlook',
    'What could happen in 2027?',
    '',
    'Choose a period to see how the shoreline changes in this run.',
    `In run <b>${chosenRun}</b>, Ndakaini starts 2027 at <b>${full(run[0])} full</b>, down from an estimated 43.7% in late 2026.`,
    `The water rises again by midyear. By the last three months of 2027, the dam is <b>${full(run[3])} full</b> in this example.`,
  ],
  [
    'Ten-year outlook',
    'How far could the water level fall?',
    '',
    'Move the slider through all 40 quarters. The dashed line marks 30% full.',
    `In run <b>${chosenRun}</b>, the dam reaches <b>${full(peak)} full</b> in ${period(peak)}. Several years later, storage falls to <b>${full(low)}</b> in ${period(low)}.`,
    `By the end of 2036, it recovers to <b>${full(end)}</b>. This is one possible sequence of wet and dry periods.`,
  ],
  [
    'Shoreline comparison',
    'How much could the shoreline change?',
    '',
    'Drag the handle to compare the lowest point with the end of the same run.',
    `At its lowest point in ${period(low)}, the reservoir covers <b>${low.area_km2.toFixed(2)} km²</b>. By ${period(end)}, it covers <b>${end.area_km2.toFixed(2)} km²</b>.`,
    `The water reaches farther up the narrow valleys on the left. Both maps show run <b>${chosenRun}</b> on the same satellite image.`,
  ],
  [
    'Water security',
    'How could Nairobi protect its water supply?',
    '',
    'The 2035 low is one possible outcome from the simulation.',
    `<b>Protect the rivers.</b> Stop forest clearing along the streams that feed Ndakaini. Monitor how much water reaches the dam during dry spells.`,
    `<b>Harvest rainwater.</b> Recommend that developers include basement tanks in new high-rise buildings to collect rainwater from rooftops. Homes with space for tanks, schools and other institutions can also store rainwater for cleaning, flushing toilets and watering gardens.`,
  ],
];

const yearLabel = (n: number) => String(n).padStart(2, '0');
function shorelinePath(geometry: { type: string; coordinates: number[][][] | number[][][][] }) {
  const coordinates = geometry.type === 'Polygon'
    ? [geometry.coordinates as number[][][]]
    : geometry.coordinates as number[][][][];
  const [[west, north], [east], , [, south]] = data.coords;
  return coordinates
    .flatMap((poly) =>
      poly.map(
        (ring) =>
          'M' +
          ring
            .map(([x, y]) =>
              [
                ((442 * (x - west)) / (east - west)).toFixed(2),
                ((269 * (north - y)) / (north - south)).toFixed(2),
              ].join(','),
            )
            .join('L') +
          'Z',
      ),
    )
    .join('');
}
function findingsChart(i: number) {
  const bar = (v: number) => `<span class="track"><i style="width:${v}%"></i></span>`;
  const heading = (label: string) => `<h3>${label}</h3>`;
  let html = '';
  if (i === 7)
    html =
      heading('Reported reservoir storage') +
      reported
        .map(
          ([date, value]) =>
            `<div class="barRow"><span>${date}</span>${bar(parseFloat(value.replace('≈', '')))}<b>${value}</b></div>`,
        )
        .join('');
  if (i === 8)
    html =
      heading('Storage at year-end') +
      `<div id="annualReadout" aria-live="polite"></div><div class="annualBars">${quarters.map((r) => `<button data-year="${r.year}" aria-label="${r.year}, ${r.capacity.toFixed(2)}% full"><i style="height:${r.capacity}%"></i><span>${String(r.year).slice(2)}</span></button>`).join('')}</div><div id="annualChange"></div>`;
  if (i === 9)
    html =
      '<div class="reportedComparison">' +
      '<div class="compareRow"><span>Year</span><span>Reported</span><span>My estimate</span></div>' +
      comparisons.map(({year, reading, value, estimate}) =>
        `<div class="compareRow"><b>${year}</b><span>${value}<small>${reading}</small>${bar(parseFloat(value.replace('≈', '')))}</span><span>${estimate.capacity.toFixed(2)}%<small>Oct–Dec</small>${bar(estimate.capacity)}</span></div>`
      ).join('') + '</div>';
  if (i === 10) {
    const rain = [
      ['1991–2020', evidence.normal.rain_mm],
      ...evidence.years.slice(-4).map((y) => [String(y.year), y.rain_mm]),
    ] as [string, number][];
    const max = Math.ceil(Math.max(...rain.map((r) => r[1])) / 100) * 100;
    html =
      heading('Rainfall · October–November') +
      rain
        .map(
          ([name, value]) =>
            `<div class="barRow"><span>${name}</span>${bar((value / max) * 100)}<b>${value.toFixed(0)} mm</b></div>`,
        )
        .join('');
  }
  if (i === 11) {
    const years = evidence.years.filter((y) => y.reserve_ha !== null);
    const scale = Math.ceil(Math.max(...years.map((y) => y.reserve_ha!)) / 10) * 10;
    html =
      heading('Trees lost in the reserve') +
      `<div id="lossValue" aria-live="polite"></div><div class="annualBars lossBars" data-top="${scale} ha" data-mid="${scale / 2} ha">${years.map((y) => `<button data-loss="${y.year}" aria-label="${y.year}, ${y.reserve_ha!.toFixed(2)} hectares"><i style="height:${(y.reserve_ha! / scale) * 100}%"></i><span>${String(y.year).slice(2)}</span></button>`).join('')}</div><small>Records end in 2025</small>`;
  }
  if (i === 12)
    html = heading('What Nairobi Water reported') +
      '<div class="milestone"><b>In</b><span>Less water reached the dam.</span></div>' +
      '<div class="milestone"><b>Out</b><span>More water left than entered.</span></div>' +
      '<div class="deficit">Storage fell as the dam lost water.</div>';
  if (i === 13)
    html = heading('How full was Ndakaini in 2026?') +
      data.rows.slice(-2).map((r, j) =>
        `<div class="barRow"><span>${j ? 'Oct–Dec' : 'Jul–Sep'}</span>${bar(r.capacity)}<b>${r.capacity.toFixed(1)}%</b></div>`
      ).join('') + '<div class="deficit">The water level fell by about 7.4 metres.</div>';
  if (i === 14)
    html =
      heading('Nairobi · Million litres per day') +
      `<div class="barRow">Demand${bar(100)}<b>950</b></div><div class="barRow">Production${bar((710 / 950) * 100)}<b>710</b></div><div class="deficit"><strong>240</strong> million litres short each day</div>`;
  if (i === 15)
    html =
      heading('Storage and supply') +
      `<div class="milestone"><b>2017</b><span>Storage fell to 21% in April.</span></div><div class="milestone"><b>2019</b><span>Rationing continued as the dam filled in December.</span></div><div class="milestone"><b>2026</b><span>Storage fell below half and Nairobi revised its rationing schedule.</span></div>`;
  if (i === 16) {
    const x = (k: number) => 40 + (414 * k) / 107;
    const curve = (series: number[], start: number, color: string) =>
      `<polyline fill="none" stroke="${color}" stroke-width="2" points="${series.map((v, k) => x(k + start) + ',' + (147 - 1.35 * v)).join(' ')}"/>`;
    const split = x(68);
    html =
      heading('Reservoir storage · 2010–2036') +
      `<svg class="bridgePlot" viewBox="0 0 482 172" role="img" aria-label="Historical storage through 2026 and one simulated storage path for 2027 to 2036">
    ${[0, 25, 50, 75, 100].map((v) => `<text x="0" y="${151 - v * 1.35}">${v}%</text><path stroke="#34414a" d="M40 ${147 - v * 1.35}H454"/>`).join('')}
    <rect x="${split}" y="10" width="${454 - split}" height="137" fill="#69d7ee12"/>
    <path stroke="#bcd6d9" stroke-dasharray="3 3" d="M${split} 8V147"/>
    ${curve(
      data.rows.map((r) => r.capacity),
      0,
      '#ffe461',
    )}
    ${curve(
      forecast.example.capacity_pct,
      68,
      '#69d7ee',
    )}
    ${[2010, 2018, 2027, 2036].map((y) => `<text text-anchor="middle" x="${x((y - 2010) * 4)}" y="166">${y}</text>`).join('')}</svg>
    <div class="pathKey"><span>2010–2026 · Historical estimates</span><span>2027–2036 · Run ${chosenRun}</span></div>`;
  }
  if (i === 17)
    html =
      heading('From the Aberdares to Nairobi') +
      `<div class="driverPath">${drivers.map(([name], j) => `<button data-driver="${j}">${name}</button>`).join('<span>→</span>')}</div><div id="driverText" aria-live="polite"></div>`;
  if (i === 18) {
    const examples = forecast.paths.slice(0, 11);
    const points = (values: number[]) =>
      values.map((v, k) => [40 + (414 * k) / (values.length - 1), 147 - 1.35 * v].join(',')).join(' ');
    html =
      heading('Monte Carlo simulation · 12 of 10,000 runs') +
      `<svg class="bridgePlot" viewBox="0 0 482 172" role="img" aria-label="Twelve possible storage paths. Run ${chosenRun} is highlighted in blue.">
   ${[0, 25, 50, 75, 100].map((v) => `<text x="0" y="${151 - v * 1.35}">${v}%</text><path stroke="#34414a" d="M40 ${147 - v * 1.35}H454"/>`).join('')}
   ${examples.map((path, j) => `<polyline stroke="${['#fed96d', '#b7a2ff', '#83e9a6'][j % 3]}" opacity=".45" stroke-width="1.15" fill="none" points="${points(path)}"/>`).join('')}
   <polyline data-selected-run="${forecast.example.number}" stroke="#69d7ee" stroke-width="3" stroke-linejoin="round" fill="none" points="${points(forecast.example.capacity_pct)}"/>
   ${[2027, 2030, 2033, 2036].map((y) => `<text text-anchor="middle" x="${40 + (414 * (y - 2027) * 4) / 39}" y="166">${y}</text>`).join('')}</svg>
   <div class="chosenRun">Run ${chosenRun} · Selected for Chapter 17</div>`;
  }
  if (i === 19) {
    const firstYear = run.slice(0, 4);
    html = `<div class="outlook"><svg viewBox="0 0 442 269" role="img" aria-label="2027 shorelines in run ${chosenRun}"><image href="${data.image}" width="442" height="269"/>
      ${firstYear.map((row, k) => `<path data-outline="${k}" d="${shorelinePath(shore(row))}" fill-rule="evenodd"/>`).join('')}</svg>
      <div class="limits">${firstYear.map((row, k) => `<button data-limit="${k}">${period(row).split(' ')[0]}</button>`).join('')}</div>
      <div id="futureReading" aria-live="polite"></div></div>`;
  }
  if (i === 20) {
    const points = run.map((r,k) => [40 + (414 * k) / 39, 145 - 1.33 * r.capacity_pct].join(','));
    html = `<div class="mcControls"><b>Run ${chosenRun} · 2027–2036</b></div>
    <svg class="decadeChart" viewBox="0 0 482 170" role="img" aria-label="Quarterly storage in run ${chosenRun}">
    ${[0, 25, 50, 75, 100].map((v) => `<text x="0" y="${149 - v * 1.33}">${v}%</text><path stroke="#414954" d="M40 ${145 - v * 1.33}H454"/>`).join('')}
    <path d="M40 105.1H454" stroke="#ffae82" stroke-dasharray="4 4"/>
    <polyline points="${points.join(' ')}" fill="none" stroke="#69d7ee" stroke-width="2.7" stroke-linejoin="round"/>
    <path id="decadeCursor" stroke="white" stroke-dasharray="4 4"/>
    <circle id="runMarker" r="4.5" fill="#ffe461" stroke="#111"/>
    ${[2027, 2030, 2033, 2036].map((y) => `<text text-anchor="middle" x="${40 + (414 * (y - 2027) * 4) / 39}" y="165">${y}</text>`).join('')}</svg>
    <div class="decadeReadings"></div><div class="decadeYear"><b id="yearRead"></b><input type="range" id="decadeYear" aria-label="Quarter in selected run" min="0" max="39" value="39"></div>`;
  }
  if (i === 21) {
    html = `<div class="compareFuture"><div><b>${period(low)} · ${full(low)}</b><b>${period(end)} · ${full(end)}</b></div>
    <div class="swipeFrame"><div class="swipeMap">
    <svg viewBox="0 0 442 269" role="img" aria-label="Lowest storage on the left, final storage on the right"><defs><clipPath id="futureL"><rect id="clipL" width="221" height="269"/></clipPath><clipPath id="futureR"><rect id="clipR" x="221" width="221" height="269"/></clipPath></defs>
    <image href="${data.image}" width="442" height="269"/>
    <path d="${shorelinePath(shore(low))}" clip-path="url(#futureL)" stroke="#ffa565" fill="#037899cc" fill-rule="evenodd"/>
    <path d="${shorelinePath(shore(end))}" clip-path="url(#futureR)" stroke="#7ee2a2" fill="#037899cc" fill-rule="evenodd"/>
    </svg>
    <div class="swipeDivider" aria-hidden="true"><span></span></div>
    <input id="futureSplit" aria-label="Compare the lowest and final shorelines" type="range" min="0" max="100" value="50">
    </div></div></div>`;
  }
  if (i === 22) {
    html = `<div class="closingFindings">
      <h3>What I found</h3>
      <div><b>2017–2019</b><p>Ndakaini fell to 21% full in 2017. Even as the dam filled again in 2019, Nairobi still faced rationing.</p></div>
      <div><b>Late 2026</b><p>Storage fell from 67.3% to 43.7%. Rainfall was below average and Nairobi Water reported more water leaving the dam than entering it.</p></div>
      <div><b>Run ${chosenRun}</b><p>In this example, the dam falls to ${full(low)} full in late ${low.year} and recovers to ${full(end)} a year later. Households need water throughout the dry spell.</p></div>
    </div>`;
  }
  return `<div class="finding">${html}</div>`;
}
export function setupStory(
  profileImage: string,
  trendImage: string,
  change: (on: boolean, explore: boolean) => void,
) {
  const el = (id: string) => document.getElementById(id)!;
  const root = el('story');
  const historicalSwipe = `<div class="extentLabels" id="extentLabels">
  <div><strong>Left · Q4 2017</strong><span>Smallest area · 1.04 km²</span></div>
  <div><strong>Right · Q2 2024</strong><span>Largest area · 2.45 km²</span></div>
 </div>
 <div class="swipeFrame"><div class="swipeMap historicalSwipe">
   <img loading="lazy" src="story-low.jpg" alt="Q4 2017 low water" draggable="false">
   <img class="second" loading="lazy" src="story-high.jpg" alt="Q2 2024 high water" draggable="false">
   <div class="swipeDivider" aria-hidden="true"><span></span></div>
   <input id="split" type="range" aria-label="Compare historical water extents" aria-describedby="extentLabels" value="50">
 </div></div>`;
  root.innerHTML = `<div id="narrative"><div id="stage"><div><div class="partNav" role="group" aria-label="Story parts">${parts.map((part, j) => `<button data-part="${j}"><span>Part ${j + 1} · ${part.period}</span><strong>${part.name}</strong></button>`).join('')}</div><div class="chapterBar"><b id="chapterName"></b><div><button id="earlier" aria-label="Previous chapter"></button> <button id="later" aria-label="Next chapter"></button></div></div></div>
 <div id="scene">${scenes.map((s, i) => {
   const visual = i === 3 ? historicalSwipe : i >= 7 ? findingsChart(i) :
     `<div class="photo"><img loading="${i === 0 ? 'eager' : 'lazy'}" src="${s[2] || (i === 6 ? trendImage : profileImage)}" alt="${s[3]}"></div>`;
   return `<figure hidden>${visual}<figcaption><span>${s[3]}</span></figcaption></figure>`;
 }).join('')}</div>
 <div id="steps" role="group" aria-label="Story chapters">${scenes.map((s, i) => `<button aria-label="${s[0]}" data-step="${i}"></button>`).join('')}</div></div>
 <div id="chapters">${scenes.map(([k, title, , , a, b], i) => `<section><div class="kicker">${i === 0 || i === 16 ? `Part ${i === 0 ? 1 : 2} · ${parts[i === 0 ? 0 : 1].period}` : yearLabel(i + 1) + ' / ' + k}</div><h2>${title}</h2><p>${a}</p><p>${b}</p>${i === scenes.length - 1 ? `<p><b>Repair leaks early.</b> Use neighbourhood meters to find recurring leaks and repair burst pipes. Check whether households receive water for longer each day after repairs.</p>
 <p><b>Plan for dry spells.</b> Keep the Northern Collector Tunnel working when rivers have enough water to share. Agree in advance how to protect supplies for hospitals and schools when storage falls.</p>
 <button class="active" id="explore">Explore analysis →</button>` : i === 16 ? '<button id="modelLink">How the simulation works →</button>' : i === 0 ? '<button id="begin">Scroll to explore ↓</button>' : ''}</section>`).join('')}</div></div>`;
  const driverButtons = root.querySelectorAll<HTMLButtonElement>('[data-driver]');
  function selectDriver(j: number) {
    driverButtons.forEach((button, k) => button.setAttribute('aria-pressed', String(j === k)));
    el('driverText').innerHTML = `<b>${drivers[j][1]}</b><p>${drivers[j][2]}</p>`;
  }
  driverButtons.forEach((button, j) => (button.onclick = () => selectDriver(j)));
  selectDriver(0);
  function setupSwipe(id: string, left: string, right: string) {
    const slider = el(id) as HTMLInputElement;
    const swipeMap = slider.parentElement!;
    function updateSwipe() {
      const percent = slider.valueAsNumber;
      if (id === 'futureSplit') {
        const pos = (442 * percent) / 100;
        el('clipL').setAttribute('width', String(pos));
        el('clipR').setAttribute('x', String(pos));
        el('clipR').setAttribute('width', String(442 - pos));
      }
      swipeMap.style.setProperty('--divider', percent + '%');
      slider.setAttribute('aria-valuetext', `${percent}% ${left}, ${100 - percent}% ${right}`);
    }
    function moveSwipe(event: PointerEvent) {
      const bounds = swipeMap.getBoundingClientRect();
      slider.valueAsNumber = Math.round(100 * (event.clientX - bounds.left) / bounds.width);
      updateSwipe();
    }
    swipeMap.onpointerdown = (event) => {
      if (!event.isPrimary || event.button !== 0) return;
      slider.focus({ preventScroll: true });
      swipeMap.setPointerCapture(event.pointerId);
      moveSwipe(event);
    };
    swipeMap.onpointermove = (event) => {
      if (swipeMap.hasPointerCapture(event.pointerId)) moveSwipe(event);
    };
    slider.oninput = updateSwipe;
    updateSwipe();
  }
  setupSwipe('split', 'late 2017', 'mid-2024');
  setupSwipe('futureSplit', period(low), period(end));
  function selectLimit(k: number) {
    const row = run[k];
    root
      .querySelectorAll('[data-limit]')
      .forEach((button, j) => button.setAttribute('aria-pressed', String(k === j)));
    root
      .querySelectorAll('[data-outline]')
      .forEach((path, j) => path.classList.toggle('selected', k === j));
    el('futureReading').textContent =
      `${full(row)} full · ${metres(row.level_m)} m · ${row.area_km2.toFixed(2)} km²`;
  }
  root
    .querySelectorAll<HTMLButtonElement>('[data-limit]')
    .forEach((button, k) => (button.onclick = () => selectLimit(k)));
  selectLimit(0);
  const yearControl = el('decadeYear') as HTMLInputElement;
  function readYear() {
    const slot = yearControl.valueAsNumber;
    const row = run[slot];
    const x = 40 + (slot * 414) / 39;
    el('yearRead').textContent = period(row);
    yearControl.setAttribute('aria-valuetext', period(row) + ', ' + full(row) + ' full');
    el('decadeCursor').setAttribute('d', 'M' + x + ' 12V145');
    el('runMarker').setAttribute('cx', String(x));
    el('runMarker').setAttribute('cy', String(145 - 1.33 * row.capacity_pct));
    root.querySelector('.decadeReadings')!.innerHTML =
      `<span>How full<b>${full(row)}</b></span><span>Water level<b>${metres(row.level_m)} m</b></span><span>Water area<b>${row.area_km2.toFixed(2)} km²</b></span>`;
  }
  yearControl.oninput = readYear;
  readYear();
  const bars = Array.from(root.querySelectorAll<HTMLButtonElement>('[data-year]'));
  function selectYear(j: number) {
    const end = quarters[j],
      previous = data.rows.find((r) => r.year === end.year && r.q === 3)!;
    bars.forEach((button, k) => button.setAttribute('aria-pressed', String(j === k)));
    el('annualReadout').textContent = end.year + ' · ' + end.capacity.toFixed(1) + '% full';
    el('annualChange').textContent =
      'July–September ' + previous.capacity.toFixed(1) + '% → October–December ' +
      end.capacity.toFixed(1) + '%' +
      (previous.estimated || end.estimated ? ' ? Gap filled' : '');
  }
  bars.forEach((button, j) => (button.onclick = () => selectYear(j)));
  selectYear(bars.length - 1);
  const lossButtons = Array.from(root.querySelectorAll<HTMLButtonElement>('[data-loss]'));
  function showLoss(year: number) {
    const row = evidence.years.find((y) => y.year === year)!;
    lossButtons.forEach((b) =>
      b.setAttribute('aria-pressed', String(Number(b.dataset.loss) === year)),
    );
    el('lossValue').textContent =
      year +
      ' · ' +
      row.reserve_ha!.toFixed(2) +
      ' ha in the reserve / ' +
      row.basin_ha!.toFixed(2) +
      ' ha overall';
  }
  lossButtons.forEach((b) => (b.onclick = () => showLoss(Number(b.dataset.loss))));
  showLoss(evidence.peak);
  const chapters = Array.from(root.querySelectorAll('section')),
    pics = root.querySelectorAll('figure'),
    steps = root.querySelectorAll('#steps button');
  const basin = el('basinInfo');
  const quarterly = document.createElement('details');
  quarterly.innerHTML =
    '<summary>October–December 2026 · Water and flow estimates</summary><div class="quarterGrid"></div>';
  quarterly
    .querySelector('.quarterGrid')!
    .append(...Array.from(el('hydroStats').children).slice(2).map((node) => node.cloneNode(true)));
  quarterly.append(basin.querySelector(':scope > small')!.cloneNode(true));
  el('flowDetails').append(quarterly);
  let current = -1;
  const motion = matchMedia('(prefers-reduced-motion: reduce)');
  function sync() {
    if (root.hidden) return;
    const mid = (innerWidth <= 800 ? el('stage') : root).getBoundingClientRect()[
      innerWidth <= 800 ? 'bottom' : 'top'
    ];
    const target = mid + (root.getBoundingClientRect().bottom - mid) * 0.4;
    let n = chapters.findIndex((c) => c.getBoundingClientRect().bottom > target);
    if (n < 0 || root.scrollTop + root.clientHeight >= root.scrollHeight - 2)
      n = chapters.length - 1;
    if (n === current) return;
    current = n;
    root
      .querySelectorAll('[data-part]')
      .forEach((button, j) => button.setAttribute('aria-pressed', String(j === (n < 16 ? 0 : 1))));
    pics.forEach((p, i) => {
      p.hidden = i !== n;
      steps[i].setAttribute('aria-current', String(n === i));
    });
    el('chapterName').textContent =
      yearLabel(n + 1) + ' / ' + scenes.length + '     ' + scenes[n][0];
    (el('earlier') as HTMLButtonElement).disabled = n === 0;
    (el('later') as HTMLButtonElement).disabled = n === scenes.length - 1;
  }
  function go(n: number) {
    const c = chapters[n];
    if (c) {
      root.scrollBy({
        top:
          c.getBoundingClientRect().top -
          root.getBoundingClientRect().top -
          (innerWidth <= 800 ? el('stage').offsetHeight : 0),
        behavior: motion.matches ? 'instant' : 'smooth',
      });
      if (motion.matches) sync();
    }
  }
  root
    .querySelectorAll<HTMLButtonElement>('[data-part]')
    .forEach((button, j) => (button.onclick = () => go(parts[j].start)));
  steps.forEach((s, i) => s.addEventListener('click', () => go(i)));
  el('modelLink').onclick = () => go(18);
  el('earlier').onclick = () => go(current - 1);
  el('begin').onclick = el('later').onclick = () => go(current + 1);
  root.onscroll = sync;
  window.addEventListener('resize', sync);
  function mode(on: boolean, explore = false) {
    document.body.classList.toggle('reading', on);
    root.hidden = !on;
    el('storyMode').setAttribute('aria-pressed', String(on));
    el('analysisMode').setAttribute('aria-pressed', String(!on));
    change(on, explore);
    if (on) {
      root.focus({ preventScroll: true });
      sync();
    } else el('analysisMode').focus();
  }
  root.scrollTop = 0;
  sync();
  el('storyMode').onclick = () => mode(true);
  el('analysisMode').onclick = () => mode(false);
  el('explore').onclick = () => mode(false, true);
}
