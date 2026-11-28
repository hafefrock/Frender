// engine: remotion
import React from 'react';
import {AbsoluteFill, interpolate, useCurrentFrame} from 'remotion';

export const config = {durationInFrames: 900, fps: 30, width: 720, height: 1280};

const clamp = {extrapolateLeft: 'clamp', extrapolateRight: 'clamp'};
const op = (f, a, b) => interpolate(f, [a, b], [0, 1], clamp);
const smooth = (f, a, b) => {
  const v = op(f, a, b);
  return v * v * (3 - 2 * v);
};
const mix = (f, a, b, x, y) => interpolate(f, [a, b], [x, y], clamp);

function Rain({f, amount = 72, opacity = 0.38}) {
  return <g opacity={opacity} stroke="#b9d5e7" strokeWidth="2" strokeLinecap="round">
    {Array.from({length: amount}, (_, i) => {
      const x = (i * 113 + f * (2.8 + (i % 4) * 0.55)) % 780 - 30;
      const y = (i * 79 + f * (8 + (i % 5))) % 1380 - 40;
      return <line key={i} x1={x} y1={y} x2={x - 17} y2={y + 48} opacity={0.25 + (i % 5) * 0.1} />;
    })}
  </g>;
}

function Nara({x = 360, y = 850, scale = 1, turn = 0, running = false, glow = false}) {
  const stride = running ? Math.sin(turn * 1.8) * 13 : 0;
  return <g transform={'translate(' + x + ' ' + y + ') scale(' + scale + ')'}>
    {glow && <ellipse cx="0" cy="-30" rx="100" ry="150" fill="#ffcf83" opacity=".18" filter="url(#soft)"/>}
    <ellipse cx="0" cy="215" rx="64" ry="15" fill="#020813" opacity=".6"/>
    <path d="M-34 18 Q-66 63 -54 133 L-70 207 L-22 211 L-2 128 L18 211 L68 207 L43 121 Q56 62 28 17Z" fill="#263a4a" stroke="#101e2b" strokeWidth="5"/>
    <path d="M-36 38 L-78 117 L-61 133 L-17 76 M31 37 L72 107 L56 124 L15 75" fill="none" stroke="#31495a" strokeWidth="19" strokeLinecap="round"/>
    <path d="M-22 202 L-48 253 L-14 255 L5 211 M22 205 L37 252 L70 251 L51 202" fill="#172431"/>
    <path d="M-48 250 L-14 250 L-7 266 L-57 266Z M39 248 L71 248 L88 264 L35 264Z" fill="#d7d9d5"/>
    <path d="M-24 -65 Q-42 -98 -19 -126 Q9 -148 37 -120 Q58 -91 38 -48 L29 13 Q0 37 -30 7Z" fill="#e7b99b" stroke="#9b716c" strokeWidth="2"/>
    <path d="M-33 -77 Q-61 -120 -26 -151 Q11 -176 48 -145 Q71 -119 47 -75 L39 -47 L29 -86 Q7 -69 -12 -88 L-29 -57Z" fill="#17212d" stroke="#0b1420" strokeWidth="4"/>
    <path d="M-32 -108 Q-11 -142 8 -123 Q22 -105 39 -128 L49 -100 L34 -75 L17 -91 L2 -72 L-14 -92 L-30 -79Z" fill="#263342"/>
    <path d="M-21 -44 Q-12 -51 -3 -45 M13 -45 Q23 -52 29 -43" stroke="#26313d" strokeWidth="4" fill="none" strokeLinecap="round"/>
    <ellipse cx="-11" cy="-42" rx="5" ry="8" fill="#86c3cf"/>
    <ellipse cx="21" cy="-42" rx="5" ry="8" fill="#86c3cf"/>
    <circle cx="-10" cy="-44" r="2" fill="#fff"/>
    <circle cx="22" cy="-44" r="2" fill="#fff"/>
    <path d="M1 -23 Q7 -19 13 -24" stroke="#a66b6c" strokeWidth="2.5" fill="none"/>
    <path d="M-34 3 Q0 29 35 2 L49 37 Q5 62 -48 34Z" fill="#a83e45" stroke="#6e2735" strokeWidth="3"/>
    <path d="M24 24 Q47 47 64 78 L49 87 Q30 60 12 46Z" fill="#c65b58"/>
    <path d="M-38 30 L-55 120 L-43 128 L-20 77 M34 32 L59 105 L46 113 L18 75" fill="none" stroke="#d9b89d" strokeWidth="8" strokeLinecap="round"/>
    <path d="M-54 112 L-44 133 L-31 128 L-42 107 M47 99 L63 119 L76 111 L61 91" fill="#e7b99b"/>
    {running && <path d="M-88 60 L-142 44 M-92 87 L-151 82 M-82 113 L-129 130" stroke="#c6dce7" strokeWidth="3" opacity=".45" fill="none"/>}
  </g>;
}

function Coast({f, dawn = false}) {
  return <g>
    <rect width="720" height="1280" fill={dawn ? 'url(#dawnSky)' : 'url(#stormSky)'}/>
    <path d="M0 390 Q100 340 210 385 T430 370 T720 390 V680 H0Z" fill="#29384a" opacity=".76"/>
    <g fill="#354457" opacity=".6">
      <path d="M-20 460 Q80 380 180 444 Q240 395 320 453 L320 580 L-20 580Z"/>
      <path d="M400 435 Q500 365 590 428 Q660 378 750 435 L750 600 L400 600Z"/>
    </g>
    <path d="M0 610 Q130 575 250 615 T500 600 T760 625 V1280 H0Z" fill="url(#sea)"/>
    <path d="M0 715 Q110 680 220 714 T440 706 T720 718" stroke="#9bb9c8" strokeWidth="5" opacity=".26" fill="none"/>
    <path d="M0 840 Q120 800 250 842 T500 830 T720 846" stroke="#a6c5d3" strokeWidth="3" opacity=".22" fill="none"/>
    <g stroke="#c5dbe5" strokeWidth="3" opacity=".22" fill="none">
      {Array.from({length:12}, (_, i) => <path key={i} d={'M' + ((i * 73 + f * 1.7) % 760 - 30) + ' ' + (680 + (i % 5) * 88) + ' q 34 -12 72 0'}/>)}
    </g>
    <path d="M0 1000 Q120 930 245 1000 Q320 1040 390 990 L520 890 L720 930 V1280 H0Z" fill="#101e2c"/>
    <path d="M0 1080 Q110 1020 220 1080 L280 1280 H0Z" fill="#0b1724"/>
    <g fill="#1a2b39">
      <path d="M0 810 L0 720 90 680 160 715 160 850Z"/>
      <path d="M145 830 L145 740 215 705 280 740 280 870Z"/>
      <path d="M0 720 L90 665 160 715" stroke="#111e2a" strokeWidth="10" fill="none"/>
    </g>
    <g fill="#e8b97f" opacity={dawn ? .1 : .24}>
      <rect x="30" y="760" width="20" height="31"/><rect x="100" y="748" width="19" height="29"/>
      <rect x="183" y="780" width="20" height="30"/><rect x="238" y="765" width="17" height="28"/>
    </g>
    {dawn && <path d="M0 480 Q340 370 720 490 V800 Q360 650 0 790Z" fill="#ffd6a0" opacity=".12"/>}
  </g>;
}

function Lighthouse({f, lit = false}) {
  const beamAngle = mix(f, 700, 830, -24, 22);
  return <g>
    <path d="M475 1030 L493 410 L590 410 L618 1030Z" fill="#d0d2cd" stroke="#687582" strokeWidth="8"/>
    <path d="M493 430 L520 410 L540 1030 L475 1030Z" fill="#f0e8d9" opacity=".72"/>
    <path d="M485 510 L600 510 M481 640 L605 640 M478 770 L610 770 M475 900 L615 900" stroke="#8d9ba3" strokeWidth="8" opacity=".7"/>
    <path d="M472 415 L610 415 L598 375 L486 375Z" fill="#273747" stroke="#0d1b28" strokeWidth="8"/>
    <rect x="490" y="328" width="105" height="48" rx="5" fill="#263848" stroke="#0c1723" strokeWidth="8"/>
    <path d="M480 330 L605 330 L588 300 L500 300Z" fill="#b8c3c7" stroke="#233747" strokeWidth="7"/>
    <path d="M494 302 L510 260 L578 260 L594 302Z" fill="#263c4a" stroke="#101e2a" strokeWidth="7"/>
    <path d="M514 265 L514 235 L574 235 L574 265Z" fill="#a9d8df" opacity=".6"/>
    <path d="M506 235 L582 235 L575 218 L514 218Z" fill="#202f3e"/>
    <path d="M508 218 L544 184 L580 218Z" fill="#273746" stroke="#111e2a" strokeWidth="6"/>
    <path d="M542 184 L544 158" stroke="#d3d6d1" strokeWidth="5"/>
    <rect x="518" y="270" width="58" height="28" rx="4" fill={lit ? '#fff0b4' : '#344b5b'} opacity=".9"/>
    {lit && <g transform={'rotate(' + beamAngle + ' 548 285)'}>
      <path d="M548 285 L-20 -20 L-20 570Z" fill="url(#lightBeam)" opacity=".32"/>
      <path d="M548 285 L-20 95 L-20 440Z" fill="#ffe9b1" opacity=".12"/>
    </g>}
    <path d="M462 1032 L633 1032" stroke="#0b1723" strokeWidth="16"/>
  </g>;
}

function Boat({f, x = 300, y = 700, scale = 1, warm = false}) {
  const bob = Math.sin(f / 9) * 7;
  return <g transform={'translate(' + x + ' ' + (y + bob) + ') scale(' + scale + ')'}>
    <path d="M-75 0 L80 0 L55 35 Q0 53 -54 35Z" fill="#182b3b" stroke="#91a6b2" strokeWidth="4"/>
    <path d="M-12 -2 L-12 -70 L30 -70 L30 -2Z" fill="#273d4b"/>
    <path d="M-4 -67 L-4 -115 L25 -115 L25 -67Z" fill="#b5c4c5" opacity=".7"/>
    <path d="M-3 -114 L-3 -150" stroke="#d4dce0" strokeWidth="4"/>
    <path d="M-3 -145 L-60 -90 L-3 -90Z" fill="#d3dce0" opacity=".5"/>
    <circle cx="10" cy="-85" r="7" fill={warm ? '#ffdf9a' : '#718b9a'} opacity=".95"/>
    {warm && <circle cx="10" cy="-85" r="26" fill="#ffd68a" opacity=".25" filter="url(#soft)"/>}
  </g>;
}

function Caption({f, start, end, children}) {
  const alpha = Math.min(op(f, start, start + 8), 1 - op(f, end - 9, end));
  return <div style={{
    position:'absolute', left:42, right:42, bottom:150, textAlign:'center',
    opacity:Math.max(0, alpha), color:'#f6f0e6', fontFamily:'Arial, sans-serif',
    fontSize:27, fontWeight:600, letterSpacing:1.1, lineHeight:1.35,
    textShadow:'0 3px 14px rgba(0,0,0,.95)', padding:'0 12px'
  }}>{children}</div>;
}

export default function Scene() {
  const f = useCurrentFrame();
  const storm = f < 820;
  const dawn = smooth(f, 790, 899);
  const opening = 1 - smooth(f, 78, 104);
  const portrait = smooth(f, 84, 112) * (1 - smooth(f, 198, 226));
  const run = smooth(f, 205, 232) * (1 - smooth(f, 340, 368));
  const stairs = smooth(f, 345, 372) * (1 - smooth(f, 515, 545));
  const lamp = smooth(f, 510, 540) * (1 - smooth(f, 670, 700));
  const finale = smooth(f, 675, 710);
  const beamPulse = 0.78 + 0.22 * Math.sin(f / 4);
  const runX = mix(f, 210, 360, 760, 340);
  const climbY = mix(f, 365, 520, 880, 500);
  const lightning = Math.max(0, 1 - Math.abs(f - 37) / 5) * .62 + Math.max(0, 1 - Math.abs(f - 288) / 4) * .42;

  return <AbsoluteFill style={{background:'#081421', overflow:'hidden'}}>
    <svg viewBox="0 0 720 1280" width="100%" height="100%" preserveAspectRatio="xMidYMid slice" style={{position:'absolute', inset:0}}>
      <defs>
        <linearGradient id="stormSky" x1="0" y1="0" x2="0" y2="1">
          <stop stopColor="#101d31"/><stop offset=".48" stopColor="#34485a"/><stop offset="1" stopColor="#526170"/>
        </linearGradient>
        <linearGradient id="dawnSky" x1="0" y1="0" x2="0" y2="1">
          <stop stopColor="#34485f"/><stop offset=".42" stopColor="#d18c7c"/><stop offset="1" stopColor="#f3c99b"/>
        </linearGradient>
        <linearGradient id="sea" x1="0" y1="0" x2="0" y2="1">
          <stop stopColor="#40586a"/><stop offset=".42" stopColor="#1d3447"/><stop offset="1" stopColor="#091725"/>
        </linearGradient>
        <linearGradient id="lightBeam" x1="0" y1="0" x2="1" y2="1">
          <stop stopColor="#fff5d2" stopOpacity=".95"/><stop offset="1" stopColor="#ffe3a2" stopOpacity="0"/>
        </linearGradient>
        <radialGradient id="lantern">
          <stop stopColor="#fff9d8"/><stop offset=".28" stopColor="#ffd98e" stopOpacity=".8"/><stop offset="1" stopColor="#ffc86d" stopOpacity="0"/>
        </radialGradient>
        <filter id="soft"><feGaussianBlur stdDeviation="18"/></filter>
        <filter id="glow"><feGaussianBlur stdDeviation="7"/></filter>
        <linearGradient id="vignette" x1="0" y1="0" x2="0" y2="1">
          <stop stopColor="#020914" stopOpacity=".18"/><stop offset=".5" stopColor="#020914" stopOpacity="0"/><stop offset="1" stopColor="#020914" stopOpacity=".72"/>
        </linearGradient>
      </defs>

      {/* Establishing shot: storm over the fishing village */}
      <g opacity={opening}>
        <Coast f={f} dawn={false}/>
        <g fill="#172738" opacity=".82">
          <path d="M-30 390 Q70 300 170 368 Q260 310 350 372 L350 470 L-30 470Z"/>
          <path d="M340 350 Q455 278 555 345 Q650 285 760 360 L760 460 L340 460Z"/>
        </g>
        <g fill="#b6c6ce" opacity=".12" filter="url(#soft)">
          <ellipse cx="180" cy="420" rx="210" ry="65"/><ellipse cx="590" cy="380" rx="190" ry="70"/>
        </g>
        <Lighthouse f={f} lit={false}/>
        <Boat f={f} x={155} y={790} scale={.64}/>
        <Boat f={f} x={315} y={865} scale={.48}/>
        <path d="M0 950 Q120 870 245 960 T480 950 T720 925" stroke="#d2e0e6" strokeWidth="8" opacity=".16" fill="none"/>
        <Rain f={f} amount={82} opacity={.48}/>
        <g opacity={lightning}>
          <rect width="720" height="1280" fill="#d7e7ee" opacity=".26"/>
          <path d="M400 40 L365 175 L405 164 L360 290" stroke="#f4f4ed" strokeWidth="8" fill="none" opacity=".9"/>
        </g>
        <Nara x={360} y={930} scale={.76} turn={f} glow={false}/>
        <rect width="720" height="1280" fill="url(#vignette)"/>
      </g>

      {/* Close-up: Nara sees the boats out at sea */}
      <g opacity={portrait}>
        <rect width="720" height="1280" fill="#17283a"/>
        <path d="M0 0 L720 0 L720 1280 L0 1280Z" fill="url(#stormSky)"/>
        <g opacity=".36" filter="url(#soft)" fill="#9ab1bd">
          <ellipse cx="520" cy="330" rx="230" ry="90"/><ellipse cx="160" cy="540" rx="200" ry="110"/>
        </g>
        <path d="M0 800 Q170 710 350 810 T720 790 V1280 H0Z" fill="#142a3b"/>
        <g opacity=".5" stroke="#a8c5d0" strokeWidth="3">
          <path d="M30 850 h170 M420 900 h220 M100 1010 h240"/>
        </g>
        <g transform="translate(375 700) scale(2.55)">
          <path d="M-140 380 Q-120 170 -65 105 Q-20 70 55 100 Q125 150 150 380Z" fill="#20394b"/>
          <path d="M-58 100 Q-90 20 -58 -60 Q-20 -120 52 -70 Q90 -25 65 105 L35 175 L-50 165Z" fill="#e6b89b" stroke="#946d6c" strokeWidth="3"/>
          <path d="M-72 35 Q-110 -65 -58 -122 Q0 -180 75 -125 Q115 -80 74 20 L58 52 L44 -36 Q6 -4 -18 -38 L-50 5Z" fill="#121e2b" stroke="#09131f" strokeWidth="5"/>
          <path d="M-62 -77 Q-35 -125 -6 -100 Q20 -74 48 -113 L76 -80 L57 -37 L35 -59 L9 -33 L-17 -61 L-49 -30Z" fill="#2a3c4d"/>
          <path d="M-47 34 Q-28 17 -8 34 M20 34 Q40 14 58 32" stroke="#2a3440" strokeWidth="6" fill="none" strokeLinecap="round"/>
          <ellipse cx="-27" cy="38" rx="12" ry="18" fill="#8cc9d1"/>
          <ellipse cx="38" cy="38" rx="12" ry="18" fill="#8cc9d1"/>
          <ellipse cx="-27" cy="39" rx="5" ry="10" fill="#182b40"/>
          <ellipse cx="38" cy="39" rx="5" ry="10" fill="#182b40"/>
          <circle cx="-30" cy="32" r="4" fill="#fff"/>
          <circle cx="35" cy="32" r="4" fill="#fff"/>
          <path d="M-2 77 Q10 84 20 76" stroke="#a66c6a" strokeWidth="3" fill="none"/>
          <path d="M-78 132 Q0 185 80 130 L102 190 Q0 245 -103 190Z" fill="#b94c50"/>
          <path d="M30 166 Q100 205 125 280 L96 300 Q58 225 10 197Z" fill="#d15e60"/>
          <path d="M-38 95 L-120 230" stroke="#f2c7aa" strokeWidth="13" strokeLinecap="round"/>
        </g>
        <path d="M0 0 L720 0 L720 1280 L0 1280Z" fill="url(#vignette)"/>
        <Rain f={f} amount={36} opacity={.22}/>
      </g>

      {/* Running along the cliff path */}
      <g opacity={run}>
        <rect width="720" height="1280" fill="#17293a"/>
        <path d="M0 0 H720 V680 Q500 600 330 680 T0 650Z" fill="url(#stormSky)"/>
        <g fill="#405263" opacity=".45">
          <path d="M-80 540 L140 300 L320 560Z"/><path d="M310 570 L510 290 L780 600Z"/>
        </g>
        <path d="M0 760 L720 620 V1280 H0Z" fill="#1d2e3d"/>
        <path d="M0 930 Q200 850 400 900 T720 820 V1280 H0Z" fill="#0b1926"/>
        <path d="M0 1000 L720 835" stroke="#8b9ca6" strokeWidth="8" opacity=".24"/>
        <path d="M0 1040 L720 875" stroke="#c2d2d7" strokeWidth="3" opacity=".16"/>
        <g transform={'translate(' + runX + ' 870)'}>
          <Nara x={0} y={0} scale={1.28} turn={f} running={true}/>
        </g>
        <g fill="#a8bdc7" opacity=".16">
          {Array.from({length:10}, (_, i) => <path key={i} d={'M' + ((i * 97 + f * 8) % 820 - 40) + ' ' + (500 + i * 54) + ' h' + (50 + i * 4) + ' l-18 3 h-42Z'}/>)}
        </g>
        <Rain f={f} amount={70} opacity={.3}/>
      </g>

      {/* Inside the lighthouse: a spiral stairwell, tight camera movement */}
      <g opacity={stairs}>
        <rect width="720" height="1280" fill="#101c29"/>
        <path d="M0 0 H720 V1280 H0Z" fill="#243746"/>
        <path d="M360 -80 Q-20 260 360 600 Q740 940 360 1360" stroke="#0a1420" strokeWidth="170" fill="none"/>
        <path d="M360 -80 Q-20 260 360 600 Q740 940 360 1360" stroke="#81909a" strokeWidth="5" fill="none" opacity=".4"/>
        <g stroke="#a7aeb0" strokeWidth="9" opacity=".62">
          {Array.from({length:13}, (_, i) => <path key={i} d={'M' + (40 + i * 45) + ' ' + (180 + i * 75) + ' L' + (350 + i * 5) + ' ' + (150 + i * 75)}/>)}
        </g>
        <path d="M0 0 L260 0 L720 1280 L470 1280Z" fill="#0b1723" opacity=".36"/>
        <g transform={'translate(350 ' + climbY + ') scale(1.08)'}>
          <Nara x={0} y={0} scale={1.12} turn={f} running={true} glow={true}/>
        </g>
        <path d="M0 1110 Q340 1010 720 1080" stroke="#e5b879" strokeWidth="5" opacity=".25" fill="none"/>
        <Rain f={f} amount={18} opacity={.08}/>
      </g>

      {/* Close-up of the old mechanism and her trembling hand */}
      <g opacity={lamp}>
        <rect width="720" height="1280" fill="#152838"/>
        <circle cx="540" cy="340" r="250" fill="url(#lantern)" opacity=".35"/>
        <path d="M0 0 H720 V1280 H0Z" fill="#101c29" opacity=".46"/>
        <path d="M90 180 L630 180 L590 1010 L130 1010Z" fill="#354b58" stroke="#81929a" strokeWidth="12"/>
        <circle cx="360" cy="580" r="210" fill="#1a2b38" stroke="#b1a99a" strokeWidth="18"/>
        <circle cx="360" cy="580" r="166" fill="#263b49" stroke="#637987" strokeWidth="10"/>
        <circle cx="360" cy="580" r="58" fill="#d5c7a9" stroke="#7c7a6b" strokeWidth="12"/>
        <g stroke="#d5c7a9" strokeWidth="18" strokeLinecap="round">
          <path d="M360 370 V520 M360 640 V790 M150 580 H300 M420 580 H570"/>
          <path d="M212 432 L302 522 M418 638 L508 728 M508 432 L418 522 M302 638 L212 728"/>
        </g>
        <g transform={'translate(' + mix(f, 520, 680, 650, 360) + ' ' + mix(f, 520, 680, 760, 570) + ') rotate(' + mix(f, 520, 680, -22, 0) + ')'}>
          <path d="M-10 80 Q-30 20 -8 -45 Q15 -80 46 -54 L80 0 Q95 25 65 40 L35 5 L24 80Z" fill="#e5b99b" stroke="#9b716c" strokeWidth="5"/>
          <path d="M4 -20 Q20 -48 42 -30 L78 5" stroke="#f1cfb4" strokeWidth="12" fill="none" strokeLinecap="round"/>
        </g>
        <path d="M0 1080 Q360 980 720 1080 V1280 H0Z" fill="#091521" opacity=".5"/>
        <g fill="#ffdb99" opacity={.4 + .25 * Math.sin(f / 3)}>
          <circle cx="180" cy="250" r="5"/><circle cx="590" cy="880" r="4"/><circle cx="240" cy="930" r="3"/>
        </g>
      </g>

      {/* The lamp ignites; its beam sweeps across the water */}
      <g opacity={finale}>
        <Coast f={f} dawn={dawn > .55}/>
        <Lighthouse f={f} lit={true}/>
        <circle cx="548" cy="280" r={110 * beamPulse} fill="url(#lantern)" opacity=".8"/>
        <path d="M548 282 L-60 130 L-60 580Z" fill="#fff0c2" opacity={.2 * beamPulse}/>
        <path d="M548 282 L-40 245 L-40 470Z" fill="#fff8dd" opacity={.12 * beamPulse}/>
        <Boat f={f} x={mix(f, 700, 870, 170, 350)} y={mix(f, 700, 870, 770, 740)} scale={.7} warm={true}/>
        <Boat f={f} x={mix(f, 720, 870, 80, 230)} y={mix(f, 720, 870, 870, 815)} scale={.48} warm={true}/>
        <path d="M0 940 Q130 885 260 940 T520 935 T720 930" stroke="#ffdfa5" strokeWidth="6" opacity=".34" fill="none"/>
        <Nara x={365} y={990} scale={.78} turn={f} glow={true}/>
        <Rain f={f} amount={44} opacity={.13 * (1 - dawn)}/>
        <rect width="720" height="1280" fill="#f7c998" opacity={.08 * dawn}/>
      </g>
      <rect width="720" height="1280" fill="url(#vignette)"/>
    </svg>

    {/* Filmic camera framing and subtle grain */}
    <div style={{position:'absolute', inset:0, background:'linear-gradient(180deg,rgba(3,10,19,.28),transparent 22%,transparent 72%,rgba(3,10,19,.58))', pointerEvents:'none'}}/>
    <div style={{position:'absolute', inset:0, opacity:.08, backgroundImage:'repeating-linear-gradient(0deg,rgba(255,255,255,.12) 0px,rgba(255,255,255,.12) 1px,transparent 1px,transparent 4px)', mixBlendMode:'overlay', pointerEvents:'none'}}/>
    <div style={{position:'absolute', top:0, left:0, right:0, height:52, borderBottom:'1px solid rgba(255,255,255,.08)'}}/>
    <div style={{position:'absolute', bottom:0, left:0, right:0, height:52, borderTop:'1px solid rgba(255,255,255,.08)'}}/>

    <div style={{position:'absolute', top:86, left:0, right:0, textAlign:'center', opacity:opening * smooth(f, 5, 24)}}>
      <div style={{fontSize:15, letterSpacing:7, color:'#d7e0e2', fontFamily:'Arial', fontWeight:700}}>SEBUAH FILM PENDEK ANIME</div>
      <div style={{fontSize:58, fontWeight:900, letterSpacing:3, color:'#f3e8d7', fontFamily:'Georgia,serif', textShadow:'0 5px 20px #07111d'}}>SEBELUM FAJAR</div>
      <div style={{fontSize:14, letterSpacing:5, color:'#d5c5b4', marginTop:12}}>KETIKA CAHAYA MENJADI HARAPAN</div>
    </div>

    <Caption f={f} start={24} end={96}>MALAM ITU, BADAI MEMADAMKAN MERCUSUAR.</Caption>
    <Caption f={f} start={104} end={204}>AYAH NARA MASIH TERJEBAK DI LAUT.</Caption>
    <Caption f={f} start={218} end={352}>IA HANYA PUNYA SATU CARA...</Caption>
    <Caption f={f} start={378} end={520}>MENYALAKAN CAHAYA ITU KEMBALI.</Caption>
    <Caption f={f} start={540} end={680}>MESKI BADAI BERUSAHA MEMATAHKANNYA.</Caption>
    <Caption f={f} start={720} end={858}>DAN CAHAYA ITU MENEMUKAN JALAN PULANG.</Caption>

    <div style={{
      position:'absolute', top:'42%', left:0, right:0, textAlign:'center',
      opacity:smooth(f, 842, 890), transform:'translateY(' + mix(f, 842, 890, 24, 0) + 'px)'
    }}>
      <div style={{fontFamily:'Georgia,serif', fontSize:54, fontWeight:800, letterSpacing:5, color:'#fff0d4', textShadow:'0 4px 24px #132332'}}>SEBELUM FAJAR</div>
      <div style={{fontFamily:'Arial', fontSize:16, letterSpacing:6, color:'#f7d7ac', marginTop:16}}>SELALU ADA JALAN UNTUK PULANG</div>
    </div>
  </AbsoluteFill>;
}
