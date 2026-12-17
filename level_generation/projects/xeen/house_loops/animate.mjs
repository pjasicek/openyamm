// Scene coordinates use half the source dimensions, measured from the top left.
import {execFileSync} from "node:child_process";
import {writeSync} from "node:fs";
import assert from "node:assert/strict";

const [file, scene, size] = process.argv.slice(2);
const [W,H] = size.split("x").map(Number);
const raw = execFileSync("ffmpeg", ["-v","error","-i",file,"-pix_fmt","rgb24","-f","rawvideo","-"],
    {maxBuffer: W*H*3});
assert.equal(raw.length, W*H*3);
const plate = new Uint8ClampedArray(raw);
const frame = new Uint8ClampedArray(raw.length);
const {sin, cos, exp, sqrt, min, max, floor, PI} = Math;
const tau = PI*2;
const gold = [255,170,68], white = [255,238,202], jade = [122,255,36], blue = [88,184,255];
const purple = [169,102,255], fire = [255,102,19];
const fract = v => v - floor(v);
const noise = k => fract(sin(k*456.379+1)*33783.719);
const bell = x => exp(-x*x);
const peak = (t,n=14) => max(0,cos(t))**n;
function fade(a,b,x)
{
    const v = max(0,min(1,(x-a)/(b-a)));
    return v*v*(3-2*v);
}

function area(l,u,r,b,fn)
{
    const start = max(0,floor(l*2)), end = min(W,r*2);
    for(let y=max(0,floor(u*2)); y<min(H,b*2); y++)
        for(let x=start; x<end; x++)
            fn(x/2,y/2,3*(y*W+x));
}

function sample(data,x,y,c)
{
    const xx = max(0,min(W-2,2*x)), yy = max(0,min(H-2,2*y));
    const a=xx%1, b=yy%1, i=3*(floor(yy)*W+floor(xx))+c, j=i+W*3;
    return (data[i]*(1-a)+data[i+3]*a)*(1-b)+(data[j]*(1-a)+data[j+3]*a)*b;
}

function add(i,rgb,a)
{
    frame[i]+=rgb[0]*a;
    frame[i+1]+=rgb[1]*a;
    frame[i+2]+=rgb[2]*a;
}

function glow(cx,cy,w,h,rgb,power,reflect=0)
{
    if(Math.abs(power)<0.002) return;
    area(cx-w*2.35,cy-h*2.35,cx+w*2.35,cy+h*2.35,(x,y,i)=>{
        const strength = exp(-(((x-cx)/w)**2+((y-cy)/h)**2))*power;
        add(i,rgb,strength*(1+reflect*(raw[i]+raw[i+1])/255));
    });
}

function star(x,y,power,r=1,color=white)
{
    glow(x,y,6*r,6*r,color,0.42*power);
    glow(x,y,0.65*r,5*r,color,power);
    glow(x,y,6*r,0.58*r,color,power);
}

function dust(t,x,y,w,h,count,color=white,drift=19)
{
    for(let k=0;k<count;k++)
    {
        const f=fract(t/tau+noise(k+8));
        const px=x+w*noise(k)+drift*(f-0.5)+4*sin(t*2+k);
        const py=y+h*noise(k+0.33)-f*27+2*sin(3*t+k);
        const a=sin(PI*f)**2*(0.2+0.42*peak(4*t+k,4));
        const r=0.36+noise(k+0.7)*0.66;
        glow(px,py,r,r,color,a);
        glow(px,py,3*r,3*r,color,a*0.17);
    }
}

// Resample the painted flame with its base pinned to the wick. The draft also lights nearby surfaces.
function flames(t,points)
{
    const draft=0.4*sin(4*t)+0.25*cos(9*t);
    for(const [k,[cx,cy,h,w=h*0.32]] of points.entries())
    {
        const f=draft+0.33*sin((16+k)*t+4*k)+0.22*sin(29*t+k)+0.17*cos(41*t+2*k);
        const bend=draft*0.25+0.14*sin(12*t+k*3)+0.05*cos(23*t-k);
        area(cx-2*w,cy-1.6*h,cx+2*w,cy,(x,y,i)=>{
            const v=(cy-y)/h;
            const mask=fade(0,0.2,v)*fade(1.6,1.08,v)*fade(2,0.92,Math.abs(x-cx)/w);
            const sx=x-h*v*v*(bend+0.07*sin(17*t+6*v+k))*mask;
            const sy=y+h*v*(0.19*f+0.045*sin(t*23+k))*mask;
            for(let c=0;c<3;c++)
                frame[i+c]+=(sample(raw,sx,sy,c)-raw[i+c])*mask;
        });
        glow(cx,cy-h*0.4,w*1.6,h*0.64,gold,0.19*f+0.04);
        glow(cx,cy,h*2.1,h*2.5,gold,0.029*f,0.73);
    }
}

function embers(t,x,y,w,h,n)
{
    for(let k=0;k<n;k++)
    {
        const u=fract(t/tau*(2+k%4)+noise(k));
        const px=x+(noise(k+0.6)-0.5)*w+u*(8*sin(k)+8*sin(t*2+k+5*u));
        const py=y-h*u*(0.62+0.38*noise(k+0.7));
        const a=sin(PI*u)**1.5*(0.6+0.41*cos(k+13*t));
        glow(px,py,0.69,1.55,gold,a);
        glow(px,py,2.4,3.8,fire,a*0.42);
    }
}

// Travelling specular band, restricted to the bright ridges of the metal.
function gleam(t,x0,y0,x1,y1,color=white)
{
    const u=fract(t/tau), power=sin(PI*u)**2;
    const px=x0+(x1-x0)*u,py=y0+(y1-y0)*u;
    area(px-13,py-12,px+13,py+12,(x,y,i)=>{
        add(i,color,power*fade(54,200,raw[i+1])*bell((x-px+0.47*(y-py))/4)*bell((y-py)/6)*0.8);
    });
}

function bank_cloudside(t)
{
    const shine=sin(t*2)+0.45*sin(5*t);
    glow(370,190,70,26,gold,shine*0.06,1);
    glow(327,345,96,55,gold,0.034*shine,1);
    glow(604,387,118,48,gold,0.038*sin(t*3),1);
    for(const [k,[x,y,b]] of [[286,361,420],[321,309,420],[343,355,420],[381,333,420],
        [425,375,420],[544,383,420],[582,347,420],[608,316,420],[665,346,420],[705,396,420]].entries())
    {
        const f=fract(2*t/tau-0.065*k);
        const p=sin(PI*f)**3;
        const gx=x-20+40*f, gy=y+(b-y)*(0.5+0.46*sin(k*9+2*t));
        area(x-17,y,x+18,b,(xx,yy,i)=>{
            add(i,white,p*fade(55,189,raw[i+1])*bell((xx-gx+(yy-gy)*0.16)/4)*0.83);
        });
        star(gx,gy,p*peak(5*t+k,5),0.94);
    }
    star(453,126,peak(t-1.43),1.25);
    star(29,176,peak(t-4.9),0.9);
    star(395,198,peak(2*t+1.4),1.08);
    glow(120,136,4,3,[255,24,5],0.27*peak(2*t));
    dust(t,170,55,225,249,61);
}

function bank_darkside(t)
{
    flames(t,[[569,110,24],[838,123,27]]);
    const flicker=0.45*cos(5*t)+0.42*sin(12*t)+0.24*sin(19*t);
    glow(575,143,54,102,fire,0.089*flicker,0.7);
    glow(761,380,145,45,gold,0.04*flicker,1.3);
    glow(442,414,81,27,gold,0.05*sin(t*4),1);
    // A small flex at the feather tip, fading to zero before the stone joints.
    area(336,66,487,276,(x,y,i)=>{
        const a=fade(270,78,y)*fade(73,24,Math.abs(x-(478-(y-74)*0.69)))*fade(66,83,y);
        const dx=a*(3*sin(3*t+y*0.013)+1.4*cos(5*t));
        for(let c=0;c<3;c++) frame[i+c]=sample(raw,x-dx,y-dx*0.42,c);
    });
    glow(74,166,8,11,jade,0.38*peak(2*t-0.7,4));
    star(73,162,peak(2*t-0.65),0.76);
    star(518,346,peak(t+0.3),0.87,blue);
    gleam(t*2,730,417,850,405,gold);
    star(839,304,peak(2*t+3.1));
    dust(t,530,61,73,230,24,gold);
    embers(t,835,118,11,45,8);
}

function tavern_cloudside(t)
{
    flames(t,[[577,424,21],[347,66,31,11],[720,301,10]]);
    const f=0.47*sin(4*t)+0.3*cos(11*t)+0.32*sin(20*t);
    glow(582,480,135,17,gold,0.072*f,1);
    glow(616,421,48,31,fire,0.071*f,0.75);
    glow(304,266,47,51,gold,0.031*sin(4*t),1.25);
    gleam(t*2,258,245,342,243,gold);
    star(304,364,peak(t-2.9),0.8);
    star(151,168,peak(t-0.6),0.78);
    gleam(t*2+3,423,324,475,365);
    dust(t,326,60,135,128,45,gold);
    embers(t,346,61,11,42,7);
}

function tavern_darkside(t)
{
    flames(t,[[412,41,12],[430,40,15],[440,20,16],[453,38,14],[470,44,15]]);
    const f=sin(4*t)*0.46+cos(9*t)*0.3+sin(21*t)*0.19;
    glow(455,70,89,65,gold,0.064*f,0.65);
    glow(495,278,96,12,gold,0.057*f,1.3);
    glow(266,430,92,16,gold,0.042*f,0.8);
    // Bubbles follow the green glass belly and disappear at the liquid line.
    for(let k=0;k<15;k++)
    {
        const u=fract((2+k%3)*t/tau+noise(k));
        const x=255+34*(noise(k+0.4)-0.5)+1.4*sin(5*t+k);
        const y=412-36*u;
        const r=0.5+noise(k+0.2)*0.64;
        glow(x,y,r,r,[234,255,115],0.86*sin(PI*u));
    }
    glow(252,396,20,18,jade,0.1+0.09*sin(3*t));
    glow(251,424,29,6,jade,0.06+0.06*sin(3*t));
    gleam(t*2,176,369,207,404);
    star(263,376,peak(2*t),0.9);
    star(349,186,peak(t+1.3),0.85);
    star(322,247,peak(t-1.2),0.9);
    dust(t,294,53,176,105,50,gold);
}

// Keep only the coloured emission in the moving layer so shelves and hands can't drift.
const brew=scene==="mageguild_darkside";
const vapor=new Uint8ClampedArray(raw.length);
if(brew || scene==="temple")
{
    area(...(brew?[365,250,518,366]:[552,250,724,387]),(x,y,i)=>{
        const red=raw[i], green=raw[i+1], b=raw[i+2];
        const mask=brew
            ? fade(280,294,y+25*fade(458,481,x))*fade(366,356,y)*fade(365,395,x)*fade(518,500,x)
            : fade(250,295,y)*fade(387,369,y)*fade(552,572,x)*fade(724,696,x)*
                fade(391,332,y+(x-615)*0.84)*fade(585,601,x+max(0,346-y));
        const strength=mask*max(fade(4,48,green-red)*fade(35,106,green),fade(134,219,green));
        const violet=mask*max(0,min(b-red-6,(green-17)*0.81));
        for(let c=0;c<3;c++)
        {
            vapor[i+c]=brew ? max(0,raw[i+c]-[46,31,20][c])*strength : violet*[0.65,0.68,1.52][c];
            plate[i+c]-=vapor[i+c];
        }
    });
}

function plume(t,cx,cy,color)
{
    area(...(brew?[348,233,538,367]:[534,234,724,389]),(x,y,i)=>{
        const h=cy-y, a=fade(0,58,h);
        const wave=5*t-h*0.18+x*0.036;
        const dx=a*(7*sin(2*t-h*0.051)+3*sin(wave)+2.5*cos(3*t-h*0.12));
        const dy=a*(4*cos(2*t-h*0.048-x*0.055)+1.4*sin(wave));
        for(let c=0;c<3;c++)
            frame[i+c]+=sample(vapor,x-dx,y-dy,c)*(1+0.22*sin(wave)+0.13*cos(3*t-h*0.07));
    });
    for(let k=0;k<6;k++)
    {
        const phase=tau*k/6;
        for(let h=0;h<106;h+=0.65)
        {
            const u=h/106, wave=4*t-h*0.19;
            const x=cx+(brew?61:31)*u+(2+11*u)*sin(2*t-h*0.08+phase*0.61)
                +(2+5*u)*sin(wave+phase)+(brew?11:3)*cos(phase);
            glow(x,cy-h,0.84+u*1.1,0.68,color,(1-u)**1.35*(0.022+0.017*sin(wave+phase)));
        }
    }
}

function mageguild_darkside(t)
{
    flames(t,[[77.5,232,34]]);
    const p=0.56+0.31*cos(3*t)+0.13*sin(5*t);
    plume(t,421,363,jade);
    glow(423,357,64,16,jade,p*0.43);
    glow(433,315,50,45,jade,(p-0.45)*0.24);
    glow(445,270,37,11,jade,p*0.17);
    glow(421,470,44,9,jade,p*0.32,0.49);
    for(let k=0;k<11;k++)
    {
        const f=fract((2+k%3)*t/tau+noise(k));
        const x=385+85*noise(k+0.78)+7*sin(k+4*t)+11*f, y=363-f*(46+43*noise(k+0.3));
        const r=(1.1+3.1*noise(k+0.6))*(1-0.5*f), a=sin(PI*f);
        glow(x,y,r*1.9,r*1.9,jade,a*0.23);
        area(x-r-1,y-r-1,x+r+1,y+r+1,(px,py,i)=>{
            const d=sqrt((px-x)**2+(py-y)**2);
            add(i,jade,bell((d-r)/0.58)*a*0.52);
        });
        glow(x-r*0.55,y-r*0.63,0.84,0.84,white,a);
    }
    glow(107,418,34,32,blue,0.16*(1+sin(2*t)));
    glow(226,89,16,14,jade,0.14*(1+cos(3*t+0.8)));
    star(357,315,peak(2*t+2),0.92);
    star(477,80,peak(t),0.96,blue);
    dust(t,30,111,113,97,30,gold);
}

function temple(t)
{
    flames(t,[[19,307,33],[52,344,26],[74,230,9],[84,221,13],[100,233,11],
        [150,206,8],[159,196,13],[168,205,10],[366,234,6],[376,225,10],[385,237,6],
        [410,237,6],[418,231,9],[433.5,221,12],[635.5,237,10],[649,225,13],[660,237,9]]);
    plume(t,600,382,purple);
    const p=0.5+0.5*cos(2*t);
    glow(685,397,38,34,purple,p*0.25,0.48);
    glow(663,462,44,12,purple,p*0.23);
    glow(397,234,15,16,blue,0.35*(1-p));
    glow(389,110,66,54,purple,0.12*(1-p));
    glow(94,450,86,48,gold,0.041*sin(4*t),1.2);
    star(695,349,peak(2*t-0.3),0.94);
    star(670,374,peak(2*t-0.77),0.84);
    star(368,440,peak(t+2.7),0.93);
    dust(t,370,76,108,143,45,[242,184,255]);
}

function blacksmith_cloudside(t)
{
    const f=sin(4*t)*0.48+0.3*sin(13*t)+0.22*cos(24*t);
    area(65,118,184,269,(x,y,i)=>{
        const h=262-y;
        const a=fade(0,44,h)*fade(145,102,h)*fade(65,88,x)*fade(184,134,x);
        const wave=5*t-0.137*h+0.065*x;
        const dx=a*(6*sin(wave)+3*cos(3*t-0.06*h));
        const dy=a*(6*cos(4*t-0.093*h+0.08*x)+3*sin(wave*2));
        for(let c=0;c<3;c++)
            frame[i+c]+=a*(sample(raw,x+dx,y+dy,c)-raw[i+c]);
    });
    glow(112,209,59,71,fire,0.29*f,0.35);
    glow(239,217,89,53,gold,0.049*f,1);
    glow(36,452,38,6,fire,0.093*f);
    embers(t,118,244,76,149,50);
    // Fade the painted sparks between strikes, then send hot streaks away from the contact point.
    const impact=fract(5*t/tau);
    area(158,304,339,366,(x,y,i)=>{
        const spark=fade(42,112,raw[i]);
        const mask=fade(366,358,y)*fade(304,322,y)*fade(339,327,x)*fade(260,244,x)+
            fade(305,319,x)*fade(335,322,x)*fade(363,350,y);
        const heat=exp(-impact*20)+exp((impact-1)*58);
        for(let c=0;c<3;c++) frame[i+c]+=([49,25,17][c]-raw[i+c])*spark*mask*(1-heat);
    });
    const flash=exp(-impact*18)+exp((impact-1)*58);
    glow(267,366,52,15,fire,0.73*flash);
    glow(291,369,46,5,gold,0.19+0.18*sin(5*t));
    glow(245,325,45,43,gold,0.12*flash,0.92);
    for(let k=0;k<49;k++)
    {
        const u=(impact-noise(k)*0.06)/(0.22+noise(k+0.8)*0.28);
        if(u<=0 || u>=1) continue;
        const vx=(noise(k+0.63)-0.58)*197, vy=-28-84*noise(k+0.17);
        const x=262+vx*u, y=366+vy*u+u*u*61, p=fade(0,0.08,u)*fade(1,0.32,u);
        if(y>366) continue;
        for(let z=0;z<8;z++)
            glow(x-vx*z/116,y-(vy+122*u)*z/116,0.69,0.69,gold,p*(1-z/8));
        glow(x,y,2,2,fire,0.45*p);
    }
    star(398,228,peak(2*t+1.9),0.75,blue);
}

function blacksmith_darkside(t)
{
    const f=0.47*sin(4*t)+0.36*sin(12*t)+0.17*cos(21*t);
    glow(282,188,23,48,fire,0.21*f,0.47);
    glow(323,225,59,17,gold,0.12*f,0.83);
    glow(373,258,58,18,gold,0.067*f,0.82);
    embers(t,277,215,16,96,23);
    for(const [k,x] of [468,515,558,604,657].entries())
    {
        const a=t-k*0.27;
        const lean=(k-2)*5;
        gleam(a+PI,x-lean,289,x+lean,325,blue);
        star(x-lean,289,peak(a+0.29,38),0.89);
    }
    glow(164,63,8,12,blue,0.24*(1+sin(2*t)));
    glow(657,62,7,10,purple,0.22*(1+cos(3*t)));
    star(399,123,peak(t+0.63),0.83,blue);
    star(580,55,peak(t-2.33),1.02);
    dust(t,300,146,123,169,48,gold);
}

// Two offset passes keep the clouds travelling in one direction through the loop.
function sky(t,dark)
{
    const f=fract(t/tau), g=fract(f+0.5), weight=sin(PI*f)**2;
    area(0,0,W/2,188,(x,y,i)=>{
        let mask;
        if(dark)
        {
            const horizon=173-4*fade(410,500,x)-31*fade(522,537,x)-13*fade(562,583,x);
            mask=fade(274,307,x)*fade(horizon,horizon-22,y)*fade(84,166,raw[i])*
                fade(22,39,Math.abs(x-365)+max(0,126-y))*fade(143,102,y)*fade(15,31,Math.abs(x-657));
            if(x>588) mask*=fade(59,29,y);
        }
        else
        {
            mask=fade(184,142,y)*fade(0,28,x)*fade(724,694,x)*fade(20,47,Math.abs(x-201));
            mask*=fade(110,133,sqrt((x-550)**2+(y-159)**2));
            mask*=fade(21,46,sqrt((x-464)**2+(y-35)**2))*fade(42,64,sqrt((x-635)**2+(y-44)**2));
        }
        if(!mask) return;
        const span=14+7*cos(y*0.046)+3*sin(2*t+x*0.017);
        const sy=y+mask*(1.9*sin(2*t+x*0.022+y*0.045)+sin(3*t-x*0.038));
        for(let c=0;c<3;c++)
        {
            const a=sample(raw,x+(0.5-f)*span,sy,c);
            const b=sample(raw,x+(0.5-g)*span,sy,c);
            frame[i+c]+=mask*(a*weight+b*(1-weight)-raw[i+c]);
        }
    });
}

function traininghall_cloudside(t)
{
    sky(t,false);
    glow(463,35,32,31,white,0.12+0.1*sin(2*t));
    glow(635,45,58,50,white,0.11+0.1*cos(t));
    glow(356,111,113,51,gold,0.054*sin(t*2));
    glow(289,342,153,23,gold,0.032*cos(t),1);
    dust(t,105,317,232,69,104,gold,82);
    dust(t,226,194,163,120,43,gold,39);
    star(161,292,peak(2*t-1.6,26),1.2);
    gleam(2*t+1,158,282,186,371);
    star(215,160,peak(2*t+0.5,26),0.94);
    star(259,181,peak(t+2.6,17),0.93);
    star(420,354,peak(t+2.28),0.82);
}

function traininghall_darkside(t)
{
    sky(t,true);
    flames(t,[[387,331,41,12]]);
    embers(t,388,329,15,68,22);
    glow(390,347,39,64,gold,0.044*sin(4*t)+0.029*cos(12*t),0.73);
    glow(577,76,125,51,gold,0.062*sin(2*t));
    glow(324,272,17,15,gold,0.09*cos(2*t),0.4);
    star(324,270,peak(2*t+1.6),1.25);
    star(62,258,peak(t-0.8),0.8);
    dust(t,301,172,211,149,54,gold,47);
}

const draw={bank_cloudside,bank_darkside,tavern_cloudside,tavern_darkside,
    mageguild_darkside,temple,blacksmith_cloudside,blacksmith_darkside,
    traininghall_cloudside,traininghall_darkside}[scene];
function render(index)
{
    frame.set(plate);
    draw(tau*(index/240));
    return frame;
}

const first=render(0).slice();
assert(render(240).every((v,i)=>Math.abs(v-first[i])<=1),scene+" has a visible seam");
for(let index=0;index<240;index++)
{
    const pixels=render(index);
    for(let written=0;written<pixels.length;)
        written+=writeSync(1,pixels,written,pixels.length-written);
}
