// engine: remotion
import React from 'react';
import {AbsoluteFill, interpolate, useCurrentFrame, useVideoConfig} from 'remotion';

export const config = {durationInFrames: 900, fps: 30, width: 720, height: 1280};

const clamp = {extrapolateLeft: 'clamp' as const, extrapolateRight: 'clamp' as const};
const fade = (f: number, a: number, b: number) => interpolate(f, [a, a + 18, b - 18, b], [0, 1, 1, 0], clamp);
const drift = (f: number, a: number, b: number, x: number, y: number) => ({
  transform: `translate(${interpolate(f, [a, b], [x, 0], clamp)}px,${interpolate(f, [a, b], [y, 0], clamp)}px)`,
});

function Figure({x, y, scale = 1, coat = '#283342', hair = '#382b2a', glow = false}: any) {
  return <g transform={`translate(${x} ${y}) scale(${scale})`}>
    {glow && <ellipse cx="0" cy="-20" rx="70" ry="115" fill="#ffd78b" opacity=".14" filter="url(#blur)"/>}
    <path d="M-28 2 Q-58 55 -42 115 L-58 215 L-12 215 L0 122 L16 215 L61 215 L38 105 Q55 43 25 2Z" fill={coat}/>
    <path d="M-24 22 L-52 95 L-34 108 L-7 54 M25 22 L52 93 L35 108 L8 54" fill={coat}/>
    <path d="M-27 -50 Q-34 -94 0 -99 Q39 -94 30 -48 L24 0 Q0 22 -26 0Z" fill="#e8b995"/>
    <path d="M-32 -58 Q-47 -104 -4 -115 Q39 -115 40 -72 L28 -48 L20 -68 Q-2 -54 -28 -69Z" fill={hair}/>
    <path d="M-27 -70 Q-13 -90 -3 -75 Q8 -57 16 -78 L34 -85 L26 -49 L13 -54 L3 -37 L-8 -57 L-23 -46Z" fill={hair}/>
    <path d="M-15 -42 Q-8 -47 -2 -43 M10 -43 Q17 -47 22 -42" stroke="#493a37" strokeWidth="3" fill="none"/>
    <path d="M-7 -25 Q0 -20 8 -25" stroke="#9d625a" strokeWidth="2" fill="none"/>
    {glow && <circle cx="45" cy="83" r="17" fill="#ffd56d" stroke="#fff1bb" strokeWidth="5"/>}
  </g>;
}

function Landscape({f, dawn = false}: {f:number; dawn?:boolean}) {
  const sky = dawn ? 'url(#dawn)' : 'url(#night)';
  return <svg viewBox="0 0 720 1280" preserveAspectRatio="xMidYMid slice" style={{position:'absolute',inset:0,width:'100%',height:'100%'}}>
    <defs>
      <linearGradient id="night" x2="0" y2="1"><stop stopColor="#111b31"/><stop offset=".62" stopColor="#38465a"/><stop offset="1" stopColor="#8b655c"/></linearGradient>
      <linearGradient id="dawn" x2="0" y2="1"><stop stopColor="#52617a"/><stop offset=".5" stopColor="#e19a79"/><stop offset="1" stopColor="#f5cf9b"/></linearGradient>
      <linearGradient id="beam" x2="0" y2="1"><stop stopColor="#fff2bd" stopOpacity=".0"/><stop offset="1" stopColor="#ffe8a6" stopOpacity=".5"/></linearGradient>
      <filter id="blur"><feGaussianBlur stdDeviation="22"/></filter>
    </defs>
    <rect width="720" height="1280" fill={sky}/>
    {Array.from({length:34},(_,i)=><circle key={i} cx={(i*137)%720} cy={(i*83)%470} r={(i%3)+1} fill="#fff1cf" opacity={dawn?.18:.65}/>)}
    <path d="M0 680 L100 520 190 650 300 480 430 650 550 500 720 680V1280H0Z" fill="#273447"/>
    <path d="M0 790 L100 680 205 765 330 620 470 790 590 650 720 780V1280H0Z" fill="#1b2938"/>
    <g fill="#202a35" stroke="#101b29" strokeWidth="9">
      <path d="M-30 760 L-30 565 105 495 245 570 245 800Z"/>
      <path d="M390 790 L390 600 520 520 675 590 675 830Z"/>
      <path d="M80 560 L105 430 130 560 M485 570 L520 420 548 570"/>
    </g>
    <g fill="#f5b77a" opacity={dawn?.08:.23}>
      <rect x="40" y="635" width="44" height="65"/><rect x="150" y="640" width="42" height="62"/><rect x="470" y="640" width="45" height="70"/><rect x="570" y="650" width="42" height="65"/>
    </g>
    <path d="M0 840 Q170 770 360 850 T720 825V1280H0Z" fill="#111b28"/>
    {dawn && <path d="M300 420 L620 420 720 1150 0 1150Z" fill="url(#beam)"/>}
    <g opacity=".5" fill="#090f19">
      {Array.from({length:9},(_,i)=><path key={i} d={`M${i*92-20} 880 l18 -70 15 70Z`}/>)}
    </g>
  </svg>;
}

function Caption({f, start, end, children}: any) {
  const op = fade(f,start,end);
  return <div style={{position:'absolute',left:42,right:42,bottom:145,textAlign:'center',opacity:op,color:'#fff6e8',fontFamily:'Arial, sans-serif',fontWeight:800,fontSize:32,lineHeight:1.25,letterSpacing:1,textShadow:'0 3px 12px #080d18, 2px 2px 0 #111827'}}>
    {children}
  </div>;
}

export default function Scene() {
  const f = useCurrentFrame();
  const {fps} = useVideoConfig();
  const scene = Math.floor(f/180);
  const title = fade(f,0,170);
  const pulse = .5 + .5*Math.sin(f/8);
  const heroineX = interpolate(f,[0,180,360,540,720,899],[390,350,300,330,360,360],clamp);
  const heroineY = interpolate(f,[0,180,360,540,720,899],[820,820,825,820,825,825],clamp);
  const dawn = f>=720;
  const flash = interpolate(f,[700,760,790],[0,.65,0],clamp);
  const threatOpacity = f<540 ? .95 : interpolate(f,[540,620],[.95,0],clamp);

  return <AbsoluteFill style={{background:'#111b2a',overflow:'hidden'}}>
    <Landscape f={f} dawn={dawn}/>
    <div style={{position:'absolute',inset:0,background:'linear-gradient(180deg,rgba(5,10,20,.1),rgba(5,10,20,.38) 55%,rgba(5,10,20,.8))'}}/>
    {/* distant smoke and drifting ash */}
    {Array.from({length:18},(_,i)=>{
      const x=(i*97 + f*(i%2?-.18:.12))%820-50;
      const y=390+((i*61+f*.35)%520);
      return <div key={i} style={{position:'absolute',left:x,top:y,width:5+i%4*2,height:5+i%4*2,borderRadius:20,background:'#d7c5b2',opacity:.18+(i%3)*.07,filter:'blur(1px)'}}/>;
    })}
    {/* scene 1: the warning */}
    {f<180 && <div style={{position:'absolute',inset:0,opacity:title}}>
      <div style={{position:'absolute',top:190,left:0,right:0,textAlign:'center',color:'#f7e6ce',fontSize:22,letterSpacing:8,fontFamily:'Arial',fontWeight:700}}>A SHORT ANIME STORY</div>
      <div style={{position:'absolute',top:270,left:30,right:30,textAlign:'center',fontSize:76,lineHeight:1.02,fontWeight:900,letterSpacing:3,color:'#fff1d7',fontFamily:'Georgia,serif',textShadow:'0 5px 25px #050b17'}}>THE LAST<br/><span style={{color:'#f4bd7e'}}>LIGHT</span></div>
      <div style={{position:'absolute',top:500,left:0,right:0,textAlign:'center',color:'#e9d5bf',fontSize:21,letterSpacing:4}}>WHEN HOPE BECOMES A CHOICE</div>
      <div style={{position:'absolute',left:0,right:0,bottom:260,textAlign:'center',fontSize:20,color:'#f7d9ad',opacity:.8}}>A village. A silence. One final promise.</div>
    </div>}
    {/* heroine */}
    {f>=150 && <svg viewBox="0 0 720 1280" style={{position:'absolute',inset:0,width:'100%',height:'100%'}}>
      <g transform={`translate(${heroineX} ${heroineY})`}>
        <ellipse cx="0" cy="210" rx="75" ry="16" fill="#050a12" opacity=".65"/>
        <path d="M-32 12 L-48 170 L-68 212 L-15 212 L0 112 L18 212 L66 212 L35 158 L28 12Z" fill="#1a2938"/>
        <path d="M-29 10 Q-45 -28 -26 -66 Q-2 -100 27 -65 Q44 -35 28 12Z" fill="#d9a987"/>
        <path d="M-34 -42 Q-53 -93 -11 -111 Q34 -117 43 -70 L30 -35 15 -58 -2 -39 -18 -55Z" fill="#332a2a"/>
        <path d="M-25 -12 Q-4 1 21 -12" stroke="#6b4a42" strokeWidth="4" fill="none"/>
        <path d="M-40 28 L-83 120 L-65 135 L-15 70 M30 28 L70 98 L55 115 L14 68" fill="#1a2938"/>
        {f>600 && <><path d="M68 112 L94 128" stroke="#d8a977" strokeWidth="10" strokeLinecap="round"/><circle cx="108" cy="145" r="20" fill="#ffdb86" opacity={.65+.3*pulse}/><circle cx="108" cy="145" r="42" fill="#ffd17a" opacity={.14+.1*pulse}/></>}
      </g>
    </svg>}
    {/* infected silhouettes emerge */}
    {f>=250 && f<650 && <div style={{position:'absolute',inset:0,opacity:threatOpacity}}>
      {[{x:95,y:760,s:.75},{x:575,y:730,s:.92},{x:500,y:900,s:.58}].map((p,i)=><svg key={i} viewBox="0 0 100 220" style={{position:'absolute',left:p.x,top:p.y,width:100*p.s,height:220*p.s,filter:'blur(.5px)'}}>
        <path d="M22 75 Q10 35 40 22 Q70 12 80 52 L72 90 86 210 55 210 47 130 35 210 5 210 24 92Z" fill="#10141b"/>
        <circle cx="42" cy="55" r="3" fill="#d98b77"/><circle cx="60" cy="55" r="3" fill="#d98b77"/>
        <path d="M33 70 Q46 78 61 68" stroke="#8b4e4c" strokeWidth="4" fill="none"/>
      </svg>)}
    </div>}
    {/* lantern glow */}
    {f>=600 && <div style={{position:'absolute',left:heroineX/720*100+10+'%',top:'70%',width:150,height:150,borderRadius:'50%',background:'radial-gradient(circle,rgba(255,213,126,.34),rgba(255,213,126,0) 70%)',transform:'translate(-50%,-50%)',opacity:.65+.25*pulse}}/>}
    {/* scene light overlays */}
    {flash>0 && <div style={{position:'absolute',inset:0,background:'#fff1d4',opacity:flash}}/>}
    {f>=720 && <div style={{position:'absolute',inset:0,background:'linear-gradient(110deg,transparent 20%,rgba(255,224,172,.12),transparent 80%)',opacity:.8}}/>}
    {/* narrative captions */}
    <Caption f={f} start={180} end={350}>THE NIGHT THE SICKNESS CAME…</Caption>
    <Caption f={f} start={350} end={520}>THE VILLAGE FELL SILENT.</Caption>
    <Caption f={f} start={520} end={690}>SHE COULD RUN. BUT SHE WOULDN’T.</Caption>
    <Caption f={f} start={690} end={820}>ONE SMALL LIGHT…</Caption>
    <Caption f={f} start={820} end={899}>…WAS ENOUGH TO LEAD THEM HOME.</Caption>
    {f>=840 && <div style={{position:'absolute',top:250,left:0,right:0,textAlign:'center',fontFamily:'Georgia,serif',fontSize:35,color:'#fff0d4',letterSpacing:3,opacity:fade(f,835,899)}}>HOPE IS STILL ALIVE</div>}
    <div style={{position:'absolute',top:0,left:0,right:0,height:90,background:'linear-gradient(#050912aa,transparent)'}}/>
    <div style={{position:'absolute',bottom:0,left:0,right:0,height:90,background:'linear-gradient(transparent,#050912cc)'}}/>
  </AbsoluteFill>;
}
