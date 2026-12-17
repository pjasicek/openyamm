// node oracle.mjs | ffmpeg -f rawvideo -pix_fmt rgb24 -s 1448x1086 -r 30 -i - \
//     -c:v libwebp_anim -quality 94 -compression_level 3 -loop 0 out/oracle.webp
// For the house loop, replace the output options above with
//     -f lavfi -t 8 -i anullsrc=channel_layout=stereo:sample_rate=22050 \
//     -vf fps=15,scale=460:344:flags=lanczos,format=yuv420p -c:v libtheora -q:v 9 \
//     -c:a libvorbis -q:a 2 -shortest out/oracle.ogv
// For out/oracle_30fps.ogv, omit "fps=15," to keep all 240 frames.
import {execFileSync} from "node:child_process";
import {writeSync} from "node:fs";
import assert from "node:assert/strict";

const width = 1448, height = 1086, frames = 240;
const source = import.meta.dirname + "/raw/oracle.png";
const raw = execFileSync("ffmpeg", ["-v", "error", "-i", source, "-pix_fmt", "rgb24", "-f", "rawvideo", "-"],
    {maxBuffer: width * height * 3});
assert.equal(raw.length, width * height * 3);
const plate = new Uint8ClampedArray(raw);
const pixels = new Uint8ClampedArray(raw.length);
const {sin, cos, exp, sqrt, PI} = Math;
const tau = PI * 2;
const offset = (x, y) => 3 * (y * width + x);

function ramp(a, b, x)
{
    const f = Math.max(0, Math.min(1, (x - a) / (b - a)));
    return f * f * (3 - 2 * f);
}

function sample(data, x, y, stride = 1, channel = 0)
{
    const i = (Math.floor(y) * width + Math.floor(x)) * stride + channel;
    const j = i + width * stride;
    const a = x % 1, b = y % 1;
    return (data[i] * (1 - a) + data[i + stride] * a) * (1 - b) +
        (data[j] * (1 - a) + data[j + stride] * a) * b;
}

// Gaussian light, with some of the falloff modulated by the surface's reflectance.
function light(cx, cy, w, h, r, g, b, bounce = 0)
{
    const left = Math.max(0, Math.floor(cx - 2.4 * w)), right = Math.min(width, cx + 2.4 * w);
    const top = Math.max(0, Math.floor(cy - 2.4 * h)), bottom = Math.min(height, cy + 2.4 * h);
    for (let y = top; y < bottom; y++)
    {
        const dy = (y - cy) / h;
        for (let x = left; x < right; x++)
        {
            const dx = (x - cx) / w;
            const f = exp(-dx * dx - dy * dy);
            const i = offset(x, y);
            pixels[i] += r * f * (1 + bounce * raw[i]);
            pixels[i + 1] += g * f * (1 + bounce * raw[i + 1]);
            pixels[i + 2] += b * f * (1 + bounce * raw[i + 2]);
        }
    }
}

const wicks = [[111,171,44], [184,130,51], [161,157,24], [204,175,29], [32,722,61],
    [1056,480,16], [1075,461,26], [1105,446,26], [1122,478,16]];

// Keep the painted light at the wick. Clear the old hot cores so the tips can lean and shorten.
for (const [cx, cy, h] of wicks)
{
    const w = Math.round(h * 0.3 + 3);
    for (let y = cy - h - 23; y < cy; y++)
    {
        for (let x = cx - w; x <= cx + w; x++)
        {
            const i = offset(x, y);
            const mix = ramp(1, 7, cy - y) * ramp(w, w * 0.46, Math.abs(x - cx)) *
                ramp(h + 23, h + 5, cy - y);
            if ((cx === 161 && x >= 165) || (cx === 204 && x < 201)) continue;
            for (let c = 0; c < 3; c++)
            {
                let fill = 0;
                for (let dy = -8; dy <= 8; dy++)
                {
                    const edge = raw[offset(cx + (cx === 161 ? -w : w), y+dy) + c];
                    fill += (cx === 32 || cx === 111 || cx === 184)
                        ? (edge + raw[offset(cx - w, y+dy) + c]) / 34 : edge / 17;
                }
                plate[i+c] += mix * (fill - plate[i+c]);
            }
        }
    }
}

function candles(t)
{
    const draft = sin(4*t) * 0.6 + sin(9*t + 1.7) * 0.4;
    for (const [k, [cx, cy, h]] of wicks.entries())
    {
        const p = k * 4.77;
        const f = 0.42*sin((12+k)*t + p) + 0.23*sin(27*t - p) + 0.14*cos(41*t + p) + 0.34*draft;
        const lean = h * (0.105*draft + 0.08*sin(10*t+p) + 0.035*cos(32*t-p));
        const length = h * (0.9 + 0.21*f + 0.065*cos(22*t+p));
        const power = 1 + f * 0.14;
        const w = h * 0.088 + 0.48;
        const glow = 1 + f * 0.68;
        light(cx, cy - h*0.39, h*0.49, h*0.65, 47*glow, 21*glow, 5*glow);
        light(cx, cy, h*1.95, h*2.15, 4*f, 3*f, f, 0.015);
        if (k < 2)
            glint(cx + lean*0.63, cy - length*0.84, 0.55*glow, 152, 100, 54);
        for (let y = 0; y < length; y++)
        {
            const u = y / length;
            const center = cx + lean*u*u + w*0.32*u*sin(6*u + 17*t + p);
            const radius = w * (0.46 + 0.62*sin(Math.min(1, 1.65*u)*PI) + 0.24*sin(PI*u)) * (1 - u**3);
            for (let x = Math.floor(center - w*3); x <= center + w*3; x++)
            {
                const i = offset(x, cy - y);
                const d = (x - center) / (radius + 0.25);
                const fire = power * ramp(-2, 6, y) * ramp(1, 0.6, u);
                const core = fire * exp(-d*d);
                const glow = fire * exp(-0.15*d*d);
                pixels[i] += 205*core + 90*glow;
                pixels[i+1] += 212*core + 47*glow;
                pixels[i+2] += 184*core + 12*glow;
            }
        }
        if (k === 4)
            light(132, 829, 215, 164, 7*f, 5*f, 2*f, 0.028);
    }
    light(81, 169, 210, 235, 8*draft, 5*draft, draft, 0.019);
    light(1062, 469, 126, 118, 7*draft, 4*draft, draft, 0.015);
}

// Extract the violet emission. Leave the leading of the window, the statue and the censer in the plate.
const vapor = new Float32Array(width * height);
for (let y = 366; y < 671; y++)
{
    for (let x = 1135; x < 1370; x++)
    {
        const i = offset(x,y);
        const left = ramp(1140, 1170, x) * ramp(643, 604, y) + ramp(1222, 1241, x) * ramp(604, 643, y);
        const right = ramp(1365, 1341, x) * ramp(451, 523, y) + ramp(1294, 1252, x) * ramp(523, 451, y);
        const blue = raw[i+2] - raw[i];
        const background = 13 + 36*ramp(510, 438, y);
        const density = Math.max(0, Math.min(blue - background, (raw[i+1]-19)*0.84));
        const s = density * left * right * ramp(366, 455, y) * ramp(671, 665, y);
        vapor[i/3] = s;
        plate[i] -= s * 0.65;
        plate[i+1] -= s * 0.69;
        plate[i+2] -= s * 1.53;
    }
}

function incense(t)
{
    for (let y = 334; y < 674; y++)
    {
        const age = 669 - y;
        const spread = ramp(0, 94, age);
        const wind = sin(2*t - age*0.026) * 13 + sin(3*t - age*0.061) * 5;
        for (let x = 1100; x < 1404; x++)
        {
            const wave = 5*t - age*0.115 + x*0.037;
            const dx = spread * (wind + 3.8*sin(wave)) + ramp(0, 30, age)*3*cos(4*t - age*0.08);
            const dy = spread * (8*cos(2*t - age*0.04 - x*0.038) + 2.4*sin(wave));
            const s = sample(vapor, x-dx, y-dy) * (0.89 + 0.21*sin(wave) + 0.13*cos(3*t - age*0.06));
            const i = offset(x, y);
            pixels[i] += s*0.75;
            pixels[i+1] += s*0.81;
            pixels[i+2] += s*1.72;
        }
    }

    // Thin strands travel up from the mouth, spreading out and curling back in the draft.
    for (let j = 0; j < 6; j++)
    {
        const phase = tau*j/6;
        for (let age = 0; age < 236; age += 0.7)
        {
            const u = age/236;
            const flow = 4*t - age*0.099;
            const drift = 2*t - age*0.041;
            const x = 1249 + 65*sin(4.84*u)*ramp(0, 0.38, u) + (5+u*13)*cos(phase+drift)
                + (7+u*18)*sin(drift) + (2+u*9)*sin(flow+phase*0.48);
            const y = 668 - age + u*16*cos(flow + phase*0.48);
            const a = (1 - u)**1.4 * (0.6 + 0.35*cos(flow+phase));
            light(x, y, 1.35+u*1.6, 1.3, a*3.1, a*3.7, a*8.6);
        }
    }
}

function glint(x, y, a, r, g, b)
{
    light(x, y, 8, 8, a*r*0.3, a*g*0.3, a*b*0.3);
    light(x, y, 1.3, 5, a*r, a*g, a*b);
    light(x, y, 5, 1.1, a*r, a*g, a*b);
}

function orb(t)
{
    const pulse = 0.54 + 0.32*sin(2*t) + 0.14*cos(3*t+0.9);
    for (let y = 654; y < 820; y++)
    {
        for (let x = 1028; x < 1197; x++)
        {
            const dx = x - 1112, dy = y - 741;
            const r = sqrt(dx*dx+dy*dy);
            const inside = ramp(85, 59, r) * ramp(820, 793, y) * ramp(654, 681, y);
            if (!inside) continue;
            const angle = t + 0.017*r + 0.38*sin(2*t-r*0.065) + 0.17*cos(t+dx*0.067);
            const size = 0.79 + 0.07*cos(3*t-r*0.11) + 0.06*sin(t+dy*0.09);
            const sx = 1110 + (dx*cos(angle) - dy*sin(angle))*size;
            const sy = 748 + (dy*cos(angle) + dx*sin(angle))*size;
            const i = offset(x,y);
            for (let c = 0; c < 3; c++)
            {
                const cloud = sample(raw, sx, sy, 3, c);
                pixels[i+c] += inside * ramp(804, 793, sy) * (cloud * (0.52 + pulse*0.43) - 0.71*raw[i+c]);
            }
        }
    }
    light(1110, 751, 46, 50, 45*pulse, 29*pulse, 69*pulse);
    light(1111, 745, 131, 118, 10*pulse, 6*pulse, 25*pulse, 0.008);
    light(1116, 954, 154, 31, 14*pulse, 8*pulse, 37*pulse, 0.009);
    light(974, 834, 101, 75, 4*pulse, 3*pulse, 10*pulse, 0.022);
    light(1412, 803, 60, 82, 12*pulse, 10*pulse, 30*pulse);
    for (let k = 0; k < 23; k++)
    {
        const a = k*2.4 - (1+k%2)*t;
        const r = 42 + 24*sin(17*k+t);
        const s = (0.5+0.5*sin(3*t+k*5))**4;
        const x = 1111 + r*cos(a), y = 741 + r*sin(a);
        light(x, y, 1.4, 1.4, 185*s, 155*s, 235*s);
        light(x, y, 5, 5, 33*s, 24*s, 56*s);
    }
    glint(1408, 706, Math.max(0, cos(t+2))**16, 158, 177, 235);
    glint(1356, 722, Math.max(0, cos(t+2.42))**22, 126, 149, 225);
    glint(779, 806, Math.max(0, cos(2*t-1.6))**26, 124, 87, 67);
}

function render(frame)
{
    const t = tau * frame / frames;
    pixels.set(plate);
    incense(t);
    orb(t);
    candles(t);
    return pixels;
}

// Allow a single rounding level at the wrap.
const start = render(0).slice();
assert(render(frames).every((v, i) => Math.abs(v - start[i]) <= 1));
for (let frame = 0; frame < frames; frame++)
{
    const data = render(frame);
    for (let pos = 0; pos < data.length;)
        pos += writeSync(1, data, pos, data.length - pos);
}
