import React, { useEffect, useState } from "react";
import { AbsoluteFill, continueRender, delayRender, interpolate, staticFile, useCurrentFrame } from "remotion";
import { geoEquirectangular, geoPath } from "d3-geo";
import { feature } from "topojson-client";
import type { Scene } from "../Main";

let cache: any = null;
const useWorld = () => {
  const [world, setWorld] = useState<any>(cache);
  const [h] = useState(() => (cache ? null : delayRender("world")));
  useEffect(() => {
    if (cache) return;
    fetch(staticFile("static/countries-50m.json")).then((r) => r.json()).then((topo) => {
      cache = feature(topo, topo.objects.countries);
      setWorld(cache);
      if (h) continueRender(h);
    });
  }, [h]);
  return world;
};

const P: Record<string, [number, number]> = {
  "ЛОНДОН": [-0.13, 51.5], "РИМ": [12.5, 41.9], "ГЕНУЯ": [8.93, 44.4], "БУЕНОС-АЙРЕС": [-58.4, -34.6],
  "МАДРИД": [-3.7, 40.4], "БЕРН": [7.45, 46.95], "ОСТРІВ УЕМУЛЬ": [-71.35, -41.1], "НІМЕЧЧИНА": [10.4, 51.1],
  "ВАШИНГТОН": [-77.0, 38.9], "МОСКВА": [37.6, 55.75], "КОРДОВА": [-64.18, -31.4], "ВІДЕНЬ": [16.37, 48.2],
  "БАРІЛОЧЕ": [-71.3, -41.13], "РОСАРІО": [-60.65, -32.95], "МЕНДОСА": [-68.83, -32.89], "ТУКУМАН": [-65.2, -26.8],
  "БАЇЯ-БЛАНКА": [-62.27, -38.72], "САНТА-ФЕ": [-60.7, -31.63],
  "АСУНСЬЙОН": [-57.58, -25.26], "САН-ПАУЛУ": [-46.63, -23.55], "КАЇР": [31.24, 30.04], "ТЕЛЬ-АВІВ": [34.78, 32.08],
  "ЛЕНІНГРАД": [30.32, 59.94], "ГЕЛЬСІНКІ": [24.94, 60.17], "ТАЛЛІНН": [24.75, 59.44], "КІРУНА": [20.23, 67.86],
  "ПЕТСАМО": [31.18, 69.55], "ВИБОРГ": [28.75, 60.71], "РИГА": [24.1, 56.95], "НАРВІК": [17.43, 68.44],
  "КИЇВ": [30.52, 50.45], "БАКУ": [49.87, 40.41], "ТОКІО": [139.69, 35.69], "БАТАВІЯ": [106.85, -6.2], "ПЕРЛ-ГАРБОР": [-157.95, 21.36],
  "СЕУЛ": [126.98, 37.57], "БЕРЛІН": [13.4, 52.52], "ГАМБУРГ": [9.99, 53.55], "ГАННОВЕР": [9.73, 52.37], "ФРАНКФУРТ": [8.68, 50.11],
  "MOSCOW": [37.6, 55.75], "MINSK": [27.56, 53.9], "TEL AVIV": [34.78, 32.08], "BIROBIDZHAN": [132.93, 48.79], "PRAGUE": [14.42, 50.09], "VALDAI": [33.24, 57.98],
  "ROME": [12.48, 41.89], "MILAN": [9.19, 45.46], "TURIN": [7.69, 45.07], "TRIESTE": [13.77, 45.65], "FLORENCE": [11.25, 43.77], "VENICE": [12.33, 45.44], "FERRARA": [11.62, 44.84], "NICE": [7.26, 43.70], "RAB": [14.76, 44.76], "THESSALONIKI": [22.94, 40.64], "ATHENS": [23.73, 37.98], "FERRAMONTI": [16.25, 39.57], "GIADO": [12.02, 31.96], "SALÒ": [10.52, 45.61], "VERONA": [10.99, 45.44], "FOSSOLI": [10.89, 44.79], "AUSCHWITZ": [19.20, 50.03], "ADDIS ABABA": [38.74, 9.03],
  "CRIMEA": [34.1, 44.95], "KYIV": [30.52, 50.45], "LONDON": [-0.13, 51.5], "NEW YORK": [-74.0, 40.71],
  "AUGSBURG": [10.85, 48.33], "EAGLESHAM": [-4.28, 55.74], "DUNGAVEL": [-4.10, 55.64], "BERLIN": [13.4, 52.52], "NUREMBERG": [11.08, 49.45], "SPANDAU": [13.2, 52.53],
  "ШТЕТТІН": [14.55, 53.43], "ТРІЄСТ": [13.77, 45.65], "ЛОНДОН ": [-0.13, 51.5],
};
const EAST = ["643", "616", "203", "348", "642", "100", "804", "112", "233", "428", "440", "498", "008"];
const MARSHALL = ["826", "250", "380", "276", "040", "056", "528", "208", "578", "752", "620", "300", "792", "372", "352", "756", "442"];
const USSR = ["643", "804", "112", "233", "428", "440", "498", "268", "051", "031", "398", "860", "795", "417", "762"];
const paint = (ids: string[], c: string) => Object.fromEntries(ids.map((i) => [i, c]));
const IGB: [number, number][] = [[10.9, 53.96], [10.6, 53.4], [11.3, 53.1], [11.6, 52.9], [10.95, 52.6], [10.6, 52.1], [10.5, 51.6], [10.0, 51.3], [10.1, 50.9], [10.4, 50.6], [11.0, 50.4], [11.9, 50.4], [12.1, 50.3]];

type View = { box: [[number, number], [number, number]]; hi: Record<string, string>; pins: string[]; routes?: string[][]; title: string;
  labels?: [string, number, number][]; lines?: [number, number][][]; rotate?: number };
const VIEWS: Record<string, View> = {
  south_america: { box: [[-95, 14], [-30, -58]], hi: { "032": "#a3141c" }, pins: ["БУЕНОС-АЙРЕС"], title: "Південна Америка" },
  atlantic_uk: { box: [[-85, 62], [25, -58]], hi: { "032": "#a3141c", "826": "#c9a254" }, pins: ["БУЕНОС-АЙРЕС", "ЛОНДОН"], routes: [["БУЕНОС-АЙРЕС", "ЛОНДОН"]], title: "Атлантика" },
  italy: { box: [[-2, 50], [22, 36]], hi: { "380": "#a3141c" }, pins: [], title: "Італія" },
  north_atlantic: { box: [[-130, 62], [30, -58]], hi: { "840": "#3d5f8f", "826": "#c9a254", "032": "#a3141c" }, pins: ["ВАШИНГТОН", "ЛОНДОН", "БУЕНОС-АЙРЕС"], title: "Атлантика" },
  argentina_rail: { box: [[-76, -21], [-50, -44]], hi: { "032": "#3a3a3a" }, pins: ["БУЕНОС-АЙРЕС"],
    routes: [["КОРДОВА", "БУЕНОС-АЙРЕС"], ["МЕНДОСА", "БУЕНОС-АЙРЕС"], ["ТУКУМАН", "БУЕНОС-АЙРЕС"], ["БАЇЯ-БЛАНКА", "БУЕНОС-АЙРЕС"], ["САНТА-ФЕ", "БУЕНОС-АЙРЕС"]], title: "Залізниці → порт" },
  world_coldwar: { box: [[-170, 78], [180, -58]], hi: { "840": "#3d5f8f", "643": "#a3141c", "032": "#e8e2d2" }, pins: ["ВАШИНГТОН", "МОСКВА", "БУЕНОС-АЙРЕС"], title: "Холодна війна" },
  europe: { box: [[-12, 62], [32, 35]], hi: { "276": "#a3141c" }, pins: [], title: "Європа" },
  atlantic_route: { box: [[-75, 52], [25, -42]], hi: { "032": "#a3141c", "380": "#c9a254" }, pins: ["ГЕНУЯ", "БУЕНОС-АЙРЕС"], routes: [["ГЕНУЯ", "БУЕНОС-АЙРЕС"]], title: "Маршрут" },
  europe_routes: { box: [[-12, 56], [22, 34]], hi: { "724": "#5a4a3a", "380": "#5a4a3a", "756": "#5a4a3a" }, pins: ["МАДРИД", "ГЕНУЯ", "БЕРН"], routes: [["МАДРИД", "ГЕНУЯ"], ["БЕРН", "ГЕНУЯ"]], title: "Мережа" },
  ratline: { box: [[2, 52], [22, 39]], hi: { "040": "#5a4a3a", "380": "#a3141c" }, pins: ["ВІДЕНЬ", "ГЕНУЯ", "РИМ"], routes: [["ВІДЕНЬ", "ГЕНУЯ"]], title: "«Щурячі стежки»" },
  south_america_paraguay: { box: [[-82, -5], [-40, -45]], hi: { "600": "#a3141c", "032": "#3a3a3a" }, pins: ["БУЕНОС-АЙРЕС", "АСУНСЬЙОН"],
    routes: [["БУЕНОС-АЙРЕС", "АСУНСЬЙОН"]], title: "Парагвай · 1959" },
  brazil: { box: [[-76, 6], [-33, -36]], hi: { "076": "#a3141c", "600": "#3a3a3a" }, pins: ["АСУНСЬЙОН", "САН-ПАУЛУ"],
    routes: [["АСУНСЬЙОН", "САН-ПАУЛУ"]], title: "Бразилія · 1960" },
  middle_east_1962: { box: [[22, 38], [42, 21]], hi: { "818": "#a3141c", "376": "#c9a254" }, pins: ["КАЇР", "ТЕЛЬ-АВІВ"], title: "Близький Схід · 1962" },
  europe_east: { box: [[2, 60], [52, 38]], hi: { "804": "#c9a254", "276": "#a3141c" }, pins: ["БЕРЛІН"], routes: [["БЕРЛІН", "КИЇВ"]], title: "Схід · 1941" },
  pacific_1941: { rotate: -180, box: [[95, 50], [-150, -12]], hi: { "392": "#a3141c", "360": "#c9a254", "840": "#3d5f8f" }, pins: [], title: "Тихий океан · 1941" },
  finland_1939: { box: [[16, 71], [40, 58]], hi: { "246": "#3d5f8f", "643": "#a3141c" }, pins: ["ГЕЛЬСІНКІ", "ЛЕНІНГРАД"], title: "Фінляндія · 1939" },
  baltics_1939: { box: [[14, 62], [36, 53]], hi: { "233": "#c9a254", "428": "#c9a254", "440": "#c9a254", "643": "#a3141c" }, pins: ["ТАЛЛІНН", "РИГА", "ЛЕНІНГРАД"], title: "Балтія · 1939" },
  nordic_ore: { box: [[2, 71], [36, 56]], hi: { "752": "#c9a254", "246": "#3d5f8f", "578": "#5a4a3a" }, pins: ["КІРУНА", "НАРВІК", "ГЕЛЬСІНКІ"], routes: [["КІРУНА", "НАРВІК"]], title: "Шведська руда" },
  petsamo: { box: [[18, 71.5], [36, 64]], hi: { "246": "#3d5f8f", "643": "#a3141c", "578": "#5a4a3a" }, pins: ["ПЕТСАМО"], title: "Петсамо" },
  europe_1944: { box: [[-6, 66], [42, 42]], hi: { "276": "#a3141c", "246": "#3d5f8f" }, pins: ["БЕРЛІН", "ГЕЛЬСІНКІ", "ЛЕНІНГРАД"], routes: [["ЛЕНІНГРАД", "БЕРЛІН"]], title: "Літо 1944" },
  korea: { box: [[116, 46], [138, 31]], hi: { "408": "#a3141c", "410": "#c9a254" }, pins: ["СЕУЛ"], title: "Корея · 1950",
    lines: [[[124.3, 38], [129.6, 38]]], labels: [["38-МА ПАРАЛЕЛЬ", 129.8, 38.6]] },
  germany_zones: { box: [[3, 56], [19, 46]], hi: { "276": "#3a3a3a" }, pins: ["БЕРЛІН"], title: "Окупаційні зони · 1945",
    labels: [["США", 10.6, 49.2], ["БРИТАНІЯ", 8.4, 52.4], ["ФРАНЦІЯ", 7.0, 48.6], ["СРСР", 12.9, 51.4]], lines: [IGB] },
  germany_bizone: { box: [[3, 56], [19, 46]], hi: { "276": "#5a4a3a" }, pins: [], title: "Бізонія · 1947",
    labels: [["БІЗОНІЯ", 9.0, 51.0], ["СРСР", 12.9, 51.4], ["ФРАНЦІЯ", 7.0, 48.6]], lines: [IGB] },
  germany_split: { box: [[3, 56], [19, 46]], hi: { "276": "#3a3a3a" }, pins: ["БЕРЛІН"], title: "Дві Німеччини",
    labels: [["ФРН", 8.6, 50.4], ["НДР", 12.6, 51.7]], lines: [IGB] },
  berlin_blockade: { box: [[7.5, 55], [15.5, 49.5]], hi: { "276": "#3a3a3a" }, pins: ["БЕРЛІН", "ГАМБУРГ", "ГАННОВЕР", "ФРАНКФУРТ"],
    routes: [["ГАМБУРГ", "БЕРЛІН"], ["ГАННОВЕР", "БЕРЛІН"], ["ФРАНКФУРТ", "БЕРЛІН"]], title: "Повітряні коридори", lines: [IGB] },
  europe_coldwar: { box: [[-11, 63], [42, 35]], hi: paint(EAST, "#a3141c"), pins: [], title: "Залізна завіса",
    lines: [[[14.55, 53.9], [14.3, 52.0], [12.5, 50.3], [13.8, 48.7], [16.9, 48.0], [16.2, 46.8], [13.77, 45.65]]],
    labels: [["ШТЕТТІН", 14.9, 54.2], ["ТРІЄСТ", 14.2, 45.3]] },
  europe_marshall: { box: [[-11, 63], [42, 35]], hi: { ...paint(MARSHALL, "#3d5f8f"), ...paint(EAST, "#a3141c") }, pins: [], title: "План Маршалла",
    labels: [["ПЛАН МАРШАЛЛА", 2.0, 47.0], ["БЕЗ ПЛАНУ", 30.0, 52.0]] },
  world_moscow: { box: [[-12, 70], [95, 30]], hi: paint(USSR, "#a3141c"), pins: ["MOSCOW"], title: "The Soviet Union · 1948" },
  moscow_telaviv: { box: [[10, 62], [55, 27]], hi: { ...paint(USSR, "#a3141c"), "376": "#c9a254" }, pins: ["MOSCOW", "TEL AVIV"],
    routes: [["TEL AVIV", "MOSCOW"]], title: "Moscow · Tel Aviv · 1948" },
  birobidzhan: { box: [[20, 72], [145, 35]], hi: paint(USSR, "#5a1a1c"), pins: ["MOSCOW", "CRIMEA", "BIROBIDZHAN"],
    routes: [["MOSCOW", "BIROBIDZHAN"]], title: "Birobidzhan and Crimea" },
  prague_moscow: { box: [[5, 60], [45, 44]], hi: { "203": "#a3141c", "643": "#5a1a1c" }, pins: ["PRAGUE", "MOSCOW"], routes: [["PRAGUE", "MOSCOW"]], title: "Prague · Moscow · 1952" },
  moscow_birobidzhan: { box: [[25, 70], [158, 38]], hi: paint(USSR, "#5a1a1c"), pins: ["MOSCOW", "BIROBIDZHAN"], routes: [["MOSCOW", "BIROBIDZHAN"]], title: "The rumour · 1953" },
  telaviv_1953: { box: [[10, 62], [55, 27]], hi: { ...paint(USSR, "#a3141c"), "376": "#c9a254" }, pins: ["MOSCOW", "TEL AVIV"], title: "February 1953" },
  valdai_1948: { box: [[24, 62], [44, 53]], hi: { "643": "#5a1a1c" }, pins: ["VALDAI", "MOSCOW"], title: "Valdai · August 1948" },
  minsk_moscow: { box: [[18, 60], [45, 48]], hi: { "112": "#a3141c", "643": "#5a1a1c" }, pins: ["MINSK", "MOSCOW"], title: "Minsk · January 1948" },
  rome_1943: { box: [[4, 53], [26, 37]], hi: { "380": "#a3141c", "616": "#5a1a1c" }, pins: ["ROME", "AUSCHWITZ"], routes: [["ROME", "AUSCHWITZ"]], title: "Rome · Auschwitz · October 1943" },
  italy_jews: { box: [[5, 48], [20, 36]], hi: { "380": "#a3141c" }, pins: ["ROME", "MILAN", "TURIN", "TRIESTE", "FLORENCE", "VENICE", "FERRARA"], title: "Italy's Jewish communities" },
  ethiopia_1937: { box: [[2, 48], [52, 0]], hi: { "380": "#a3141c", "231": "#5a1a1c", "232": "#5a1a1c", "706": "#5a1a1c" }, pins: ["ROME", "ADDIS ABABA"], routes: [["ROME", "ADDIS ABABA"]], title: "Italian East Africa · 1937" },
  italy_zones: { box: [[0, 50], [28, 34]], hi: { "380": "#a3141c", "191": "#c9a254", "499": "#c9a254", "008": "#c9a254", "300": "#c9a254", "705": "#c9a254", "250": "#5a1a1c" }, pins: ["NICE", "RAB", "ATHENS"], title: "Italian-occupied zones · 1942–43" },
  italy_france: { box: [[1, 48], [15, 40.5]], hi: { "380": "#a3141c", "250": "#5a1a1c" }, pins: ["NICE", "TURIN"], title: "Nice · 1943" },
  italy_greece: { box: [[12, 44], [29, 35]], hi: { "380": "#a3141c", "300": "#c9a254" }, pins: ["THESSALONIKI", "ATHENS"], title: "Greece · 1943" },
  ferramonti: { box: [[7, 47], [21, 37]], hi: { "380": "#a3141c" }, pins: ["FERRAMONTI", "ROME"], title: "Ferramonti di Tarsia · 1940–1943" },
  libya_giado: { box: [[4, 43], [27, 28]], hi: { "380": "#a3141c", "434": "#5a1a1c" }, pins: ["GIADO", "ROME"], title: "Giado, Libya · 1942" },
  salo_1943: { box: [[6, 47.5], [16.5, 42]], hi: { "380": "#a3141c" }, pins: ["SALÒ", "VERONA", "MILAN"], title: "Italian Social Republic · 1943" },
  fossoli: { box: [[5, 53], [24, 40]], hi: { "380": "#a3141c", "616": "#5a1a1c" }, pins: ["FOSSOLI", "AUSCHWITZ"], routes: [["FOSSOLI", "AUSCHWITZ"]], title: "Fossoli · Auschwitz · 1944" },
  hess_flight: { box: [[-9, 59], [17, 46]], hi: { "276": "#a3141c", "826": "#5a4a3a" }, pins: ["AUGSBURG", "EAGLESHAM"],
    lines: [[[10.85, 48.33], [7.1, 50.73], [5.2, 54.2], [2.5, 55.5], [-1.7, 55.6], [-4.28, 55.74]]], labels: [["NORTH SEA", 3.5, 56.6]], title: "10 May 1941" },
  hess_scotland: { box: [[-7.5, 57.2], [-1, 54.6]], hi: { "826": "#5a4a3a" }, pins: ["EAGLESHAM"], labels: [["GLASGOW", -4.25, 56.0], ["DUNGAVEL HOUSE", -3.95, 55.5]], title: "Scotland · 10 May 1941, 11 p.m." },
  patagonia: { box: [[-76, -36], [-62, -46]], hi: { "032": "#3a3a3a" }, pins: ["ОСТРІВ УЕМУЛЬ"], title: "Патагонія" },
};

export const MapScene: React.FC<{ scene: Scene; durF: number }> = ({ scene, durF }) => {
  const world = useWorld();
  const f = useCurrentFrame();
  if (!world) return null;
  const v = VIEWS[scene.params.v] || VIEWS.south_america;
  const W = 1920, H = 1080;
  const zoom = interpolate(f, [0, durF], [1, 1.1]);
  const proj = geoEquirectangular().rotate([v.rotate || 0, 0]).fitExtent([[120, 90], [W - 120, H - 90]], {
    type: "Feature", properties: {}, geometry: { type: "MultiPoint", coordinates: [v.box[0], v.box[1]] },
  } as any);
  const path = geoPath(proj);
  const [x0, y0] = proj([-180, 90])!; const [x1, y1] = proj([180, -90])!;
  const extraPin = scene.params.pin && P[scene.params.pin] ? [scene.params.pin] : [];
  const pins = Array.from(new Set([...v.pins, ...extraPin]));
  const routeT = interpolate(f, [10, 70], [0, 1], { extrapolateLeft: "clamp", extrapolateRight: "clamp" });
  return (
    <AbsoluteFill style={{ background: "#06101c" }}>
      <svg width={W} height={H} style={{ transform: `scale(${zoom})`, transformOrigin: "50% 50%" }}>
        <defs>
          <filter id="glow"><feGaussianBlur stdDeviation="4" /></filter>
          <radialGradient id="vig" cx="50%" cy="50%" r="70%">
            <stop offset="55%" stopColor="#000" stopOpacity="0" /><stop offset="100%" stopColor="#000" stopOpacity="0.75" />
          </radialGradient>
        </defs>
        {v.rotate ? null : <image href={staticFile("static/earth-blue-marble.jpg")} x={x0} y={y0} width={x1 - x0} height={y1 - y0}
          preserveAspectRatio="none" style={{ filter: "grayscale(0.7) brightness(0.5) contrast(1.2) sepia(0.3) hue-rotate(180deg)" }} />}
        {world.features.map((c: any) => {
          const hi = v.hi[c.id];
          return <path key={c.id + (c.properties?.name || "")} d={path(c) || ""}
            fill={hi ? hi : "rgba(30,45,70,0.35)"} fillOpacity={hi ? 0.55 : 1}
            stroke={hi ? "#f0e6cc" : "rgba(170,190,220,0.45)"} strokeWidth={hi ? 1.6 : 0.8} />;
        })}
        {(v.routes || []).map(([a, b], i) => {
          const pa = proj(P[a])!, pb = proj(P[b])!;
          const mx = (pa[0] + pb[0]) / 2, my = (pa[1] + pb[1]) / 2 - Math.hypot(pb[0] - pa[0], pb[1] - pa[1]) * 0.18;
          const d = `M${pa[0]},${pa[1]} Q${mx},${my} ${pb[0]},${pb[1]}`;
          return <path key={i} d={d} fill="none" stroke="#f3e3b5" strokeWidth={3} strokeDasharray="12 10"
            pathLength={1000} style={{ strokeDashoffset: 0 }}
            strokeOpacity={0.9} clipPath={undefined}
            {...{ strokeDasharray: `${routeT * 1000} 1000` }} />;
        })}
        {pins.map((n) => {
          const [x, y] = proj(P[n])!;
          const pop = interpolate(f, [8, 20], [0, 1], { extrapolateLeft: "clamp", extrapolateRight: "clamp" });
          return (
            <g key={n} opacity={pop}>
              <circle cx={x} cy={y} r={18} fill="#c9302c" opacity={0.35} filter="url(#glow)" />
              <circle cx={x} cy={y} r={7} fill="#e04a3f" stroke="#fff" strokeWidth={2} />
              <rect x={x + 14} y={y - 25} width={n.length * 21 + 30} height={46} fill="rgba(240,233,214,0.95)" />
              <text x={x + 28} y={y + 9} fontFamily="PTMono" fontSize={30} fill="#1d1b17" letterSpacing={2}>{n}</text>
            </g>
          );
        })}
        {(v.lines || []).map((ln, i) => {
          const d = ln.map((c, k) => { const q = proj(c)!; return `${k ? "L" : "M"}${q[0]},${q[1]}`; }).join(" ");
          return <path key={`l${i}`} d={d} fill="none" stroke="#f3e3b5" strokeWidth={3} strokeDasharray="10 8" opacity={0.9} />;
        })}
        {(v.labels || []).map(([t, lo, la], i) => {
          const [x, y] = proj([lo, la])!;
          const op = interpolate(f, [10 + i * 6, 22 + i * 6], [0, 1], { extrapolateLeft: "clamp", extrapolateRight: "clamp" });
          return <text key={`t${i}`} x={x} y={y} opacity={op} textAnchor="middle" fontFamily="PTSerif" fontSize={34} fill="#f1ede4"
            letterSpacing={3} style={{ paintOrder: "stroke", stroke: "rgba(0,0,0,0.7)", strokeWidth: 6 }}>{t}</text>;
        })}
        <rect x={0} y={0} width={W} height={H} fill="url(#vig)" />
      </svg>
      <div style={{ position: "absolute", left: 70, top: 56, fontFamily: "PTSerif", fontStyle: "italic", fontSize: 46, color: "rgba(240,235,222,0.92)", textShadow: "0 2px 14px #000" }}>{v.title}</div>
    </AbsoluteFill>
  );
};
