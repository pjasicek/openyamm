// Deterministic motion studies. Time is in seconds so the viewer can scrub or replay a cast.
function drawEffect(canvas, slug, seconds, fatal=true) {
    const c = canvas.getContext("2d"), t = seconds, pi = Math.PI, tau = 2*pi;
    const {sin, cos, pow, exp} = Math;
    const gold = "#ffca62", ivory = "#fff4ce", blue = "#b3e8ff", violet = "#cf88ff";
    const sat = x => Math.max(0, Math.min(1, x));
    const ramp = (a,b) => sat((t-a)/(b-a));
    const ease = x => 1-pow(1-sat(x),3);
    const rand = i => (Math.sin(i*17.314+7)*12567.82 % 1 + 1) % 1;
    const many = (n, f) => Array.from({length:n}, (_,i) => f(i));
    function at(x,y,s,angle,f) {
        c.save(); c.translate(x,y); c.rotate(angle); c.scale(s,s); f(); c.restore();
    }
    function paint(fill, stroke, w, a) {
        const old = c.globalAlpha;
        c.globalAlpha *= sat(a);
        if (fill) { c.fillStyle = fill; c.fill(); }
        if (stroke) { c.strokeStyle = stroke; c.lineWidth = w; c.stroke(); }
        c.globalAlpha = old;
    }
    function path(p,fill,stroke=null,w=1,a=1) {
        c.beginPath(); c.moveTo(...p[0]);
        for (let k=1; k<p.length; ++k) c.lineTo(...p[k]);
        if (fill) c.closePath();
        paint(fill,stroke,w,a);
    }
    const line = (p,col,w=1,a=1) => path(p,null,col,w,a);
    function oval(x,y,rx,ry,col,a=1,w=0) {
        c.beginPath(); c.ellipse(x,y,rx,ry,0,0,tau);
        paint(w?null:col,w?col:null,w,a);
    }
    function light(x,y,r,col,a=1,ratio=1) {
        const g = c.createRadialGradient(x,y,0,x,y,r);
        g.addColorStop(0,col); g.addColorStop(1,col+"00");
        c.save(); c.globalCompositeOperation="lighter";
        c.translate(x,y); c.scale(1,ratio); c.translate(-x,-y);
        oval(x,y,r,r,g,a); c.restore();
    }
    function star(x,y,r,col,a=1) {
        path(many(8,i=>[x+cos(i*pi/4)*r*(i%2 ? .15 : 1),y+sin(i*pi/4)*r*(i%2 ? .2 : 1.4)]),col,null,1,a);
    }
    // Tapered strip around a sampled curve, with the half-width varying along the path.
    function strip(point,width,col,a=1,n=24) {
        const l=[], r=[];
        for (let i=0;i<=n;++i) {
            const u=i/n, [x,y]=point(u), [xx,yy]=point(u+.001);
            const k=width(u)/(Math.hypot(xx-x,yy-y)||1), dx=(yy-y)*k, dy=(x-xx)*k;
            l.push([x+dx,y+dy]); r.push([x-dx,y-dy]);
        }
        path(l.concat(r.reverse()),col,null,1,a);
    }
    function burst(x,y,age,col,n=24) {
        if (age<0 || age>.65) return;
        light(x,y,120,col,.85*exp(-age*10));
        many(n,i=>{
            const b=i*2.4, speed=120+rand(i)*380, u=age*speed;
            const pt=d=>[x+d*cos(b),y+d*sin(b)+190*age*age];
            line([pt(u*.83),pt(u)],i%3?col:ivory,1+rand(i),1-age/(.25+.4*rand(i+9)));
        });
    }
    const project = (x,h,z) => [420+590*x/z,100+590*(3.1-h)/z];
    function circle(x,z,r,col,w,a) {
        line(many(81,i=>project(x+r*cos(tau*i/80),0,z+r*sin(tau*i/80))),col,w,a);
    }
    // A masked, cloaked opponent, drawn from feet to crown.
    function enemy(x,y,s,fade=1) {
        at(x,y,s,0,()=>{
            oval(0,0,54,10,"#060910",.75);
            c.globalAlpha*=fade;
            path([[-38,0],[-26,-39],[-36,-67],[-15,-79],[15,-79],[36,-67],[26,-39],[38,0],[12,-5],[1,1],[-13,-6]],
                "#101420","#576376",1.3);
            for (const d of [-1,1]) {
                path([[0,-64],[30*d,-68],[16*d,-42],[30*d,-5],[8*d,-26]],"#242b3d");
                path([[2*d,-52],[32*d,-75],[40*d,-65],[23*d,-66]],"#958366");
                path([[0,-68],[11*d,-81],[21*d,-102],[6*d,-93],[0,-99]],"#363d51","#68768b");
            }
            path([[0,-62],[-13,-81],[0,-94],[13,-81]],"#090e19","#625c65");
            star(0,-79,4,"#e77d50");
        });
    }
    c.save(); c.setTransform(canvas.width/840,0,0,canvas.height/360,0,0);
    c.lineJoin="round"; c.lineCap="round";
    c.fillStyle="#111720"; c.fillRect(0,0,840,360);
    light(420,122,530,"#314964",.58,.44);
    many(62,i=>oval(rand(i)*840,rand(i+66)*120,.6+rand(i),.8,blue,.12+.4*rand(i+5)));
    for (const j of [0,1]) {
        const hills=many(33,i=>[i*27,106+j*13-rand(i+j*45)*42-26*cos(i*.39)]);
        path([...hills,[850,158],[0,158]],j?"#151d2b":"#1d2839");
    }
    c.fillStyle="#111720"; c.fillRect(0,138,840,222);
    for (let i=-5;i<=5;++i) line([project(i*4,0,48),project(i*4,0,6)],"#374057",1,.53);
    for (let z=8;z<48;z+=4) line([project(-36,0,z),project(36,0,z)],"#374057",1,.47);
    light(420,234,440,"#384568",.28,.25);
    if (slug==="ring-of-fire") {
        const a=ramp(0,.06)*ramp(.91,.34), r=1+5.9*ease(t/.33);
        circle(0,15,2,"#b18553",2,.5);
        light(420,248,405,"#e73808",.45*a,.32);
        circle(0,15,r,"#ff650b",14,.68*a);
        circle(0,15,r-.08,ivory,4,a);
        const angles=many(110,i=>i*tau/110).sort((p,q)=>sin(p)-sin(q));
        angles.forEach((b,i)=>{
            const h=(.6+rand(i)*2.1)*(.87+.16*sin(19*t+i))*a;
            const p=u=>{
                const k=b+.07*u+.04*sin(7*u+i+t*13)*u;
                return project((r+.4*u)*cos(k),h*u,15+(r+.4*u)*sin(k));
            };
            const w=590/(15+r*sin(b))*(.12+.18*rand(i+5));
            strip(p,u=>w*(1-u*u),"#fa3f04",a*.82,9);
            strip(p,u=>w*.68*sat(1-u*1.35),i%3?gold:ivory,a,9);
            const [x,y]=p(1.05+rand(i)*.55);
            line([[x,y],[x+2,y-5]],gold,2,a);
        });
    } else if (slug==="fire-blast" || slug==="spirit-arrow") {
        const fire=slug==="fire-blast", col=fire?"#ff761d":blue;
        const shots=fire?[-2,-1,0,1,2]:[1.55];
        for (const j of shots) enemy(420+155*j,251,1);
        for (const j of shots) {
            const x=420+155*j, y=188, start=fire?[420+12*j,343]:[70,257];
            const ray=u=>{
                const k=u/(.53+.47*u);
                return [start[0]+(x-start[0])*k,start[1]+(y-start[1])*k];
            };
            const u=t/.48, stop=sat(u), tail=sat(u-(fire ? .57 : .83));
            if (tail<stop) {
                const p=k=>ray(tail+(stop-tail)*k);
                const [hx,hy]=p(1), ang=Math.atan2(y-start[1],x-start[0]);
                const fade=ramp(.72,.48);
                strip(p,k=>15*k,col,.2*fade);
                strip(p,k=>6*k,col,.86*fade);
                strip(p,k=>2*k,ivory,fade);
                if (!fire) for (const d of [-1,1]) {
                    strip(k=>{
                        const [px,py]=p(k), wave=sin(8*k-t*9)*20*d;
                        return [px-wave*sin(ang),py+wave*cos(ang)];
                    },k=>3*sin(k*pi),"#8bacff",.95*fade);
                }
                light(hx,hy,fire?70:100,col,.65*fade);
                if (u<=1) at(hx,hy,fire ? .83 : 1.4,ang,()=>{
                    path([[21,0],[-19,-12],[-9,0],[-19,12]],fire?gold:"#5070bc",ivory,2);
                    path([[21,0],[-9,0],[-19,12]],fire?ivory:blue);
                });
            }
            burst(x,y,t-.48,col,fire?15:32);
        }
    } else if (slug==="guardian-angel") {
        const a=ramp(1.25,.62), open=ease(t/.39)*a;
        light(420,175,320,"#ffb945",.44*a,.68);
        for (const d of [-1,1]) at(420,196,1,0,()=>{
            c.scale(d,1); c.globalAlpha*=a;
            for (let i=8;i>=0;--i) {
                const reach=(335-i*23)*(.25+.75*open);
                const f=u=>[30+reach*u,18+i*6-73*sin(u*pi)-(145-i*23)*u*u*open];
                strip(f,u=>19*sin(pi*u),"#ecaa45",.91);
                strip(f,u=>13*sin(pi*u),i<3?ivory:"#ffe3a2",.95);
                line(many(25,k=>f(k/24)),ivory,2);
            }
        });
        at(420,175,1,0,()=>{
            c.globalAlpha*=a;
            const shield=[[0,-71],[62,-45],[56,20],[35,54],[0,79],[-35,54],[-56,20],[-62,-45]];
            path(shield,"#141d2e",gold,5);
            path(shield.map(([x,y])=>[.88*x,.88*y]),"#273954",ivory,1.5);
            light(0,0,70,gold,.5); star(0,0,34,ivory);
            oval(0,-95,67,13,gold,1,6); oval(0,-95,67,13,ivory,1,2);
            star(47,-104,10,ivory);
        });
    } else if (slug==="create-food") {
        const a=ramp(1.13,.53);
        light(420,202,248,"#ffc551",.42*a);
        for (let j=-2;j<=2;++j) at(420,250,1,j*.48,()=>{
            c.globalAlpha*=a;
            const h=(205-18*Math.abs(j))*ease((t-.03*Math.abs(j))/.35);
            line([[0,0],[0,-h]],gold,3);
            for (let i=0;i<6;++i) for (const d of [-1,1]) {
                at(0,-h*(.4+i*.1),h/210,d*(.86-.07*i),()=>{
                    oval(0,-19,8,21,gold); oval(-2,-21,3,14,ivory);
                    line([[0,-32],[0,-55]],gold,1.5);
                });
            }
        });
        at(420,252,.15+.85*ease(t/.46),0,()=>{
            oval(0,20,155,28,"#171c27");
            oval(0,20,155,28,gold,.8,3);
            oval(0,0,111,46,"#894328"); oval(0,-10,106,38,"#db8733");
            oval(0,-17,93,30,"#ecad4e");
            for (const x of [-51,-17,17,51]) at(x,-24,1,.61,()=>{
                oval(0,0,8,21,"#a65026"); oval(3,2,6,19,"#ffe7a4");
            });
        });
    } else if (slug==="golden-touch") {
        const u=ramp(.12,.48), sweep=245-173*u;
        light(380,190,290,"#f7ac32",.6*ramp(1,.52),.65);
        at(294,173,1-ramp(.4,.6),0,()=>{
            const outline=[[-104,-26],[-64,-76],[64,-76],[104,-26],[0,79]];
            for (const gilded of [false,true]) {
                c.save();
                if (gilded) { c.beginPath(); c.rect(-115,sweep-173,230,200); c.clip(); }
                path(outline,gilded?"#aa551a":"#493083",gilded?gold:"#bdaadb",3);
                path([[-64,-76],[64,-76],[104,-26],[-104,-26]],gilded?ivory:"#cdaeff");
                path([[-104,-26],[0,79],[-42,-26]],gilded?gold:"#8d62d2");
                path([[-42,-26],[0,-76],[42,-26],[0,79]],gilded?"#ffc12c":"#664ccc");
                path([[-42,-26],[0,-76],[42,-26]],gilded?gold:"#9f7fe5");
                c.restore();
            }
            light(0,sweep-173,155,gold,.95,.1);
            line([[-119,sweep-173],[119,sweep-173]],ivory,3);
        });
        burst(295,170,t-.39,gold);
        for (let i=0;i<8;++i) {
            const k=ramp(.13+i*.049,.61+i*.049);
            if (k===0) continue;
            at(326+256*k,187+(80-i*14)*k-115*4*k*(1-k),ease(k*5),0,()=>{
                const h=12+27*Math.abs(sin(k*3*pi));
                oval(0,9,47,h,"#99501c",1); oval(0,0,47,h,gold);
                oval(0,0,40,.84*h,"#d38721"); oval(0,0,35,.76*h,ivory,1,2);
                star(0,0,.49*h,ivory);
            });
        }
    } else if (slug==="finger-of-death" && !fatal) {
        enemy(508,291,1.68);
        const recoil=ease((t-.18)/.5), a=ramp(.72,.32);
        const thread=u=>[82+426*u*(1-recoil),267-86*u*(1-recoil)-58*sin(pi*u)+9*sin(25*u+32*t)];
        strip(thread,u=>12*(1-u)+3,"#090711",a);
        strip(thread,u=>4*(1-u)+1,violet,a);
        light(82,267,74,"#a03dff",a);
        burst(508,181,t-.18,violet,10);
    } else if (slug==="finger-of-death") {
        const a=ramp(.83,.41), rise=ease((t-.18)/.55);
        enemy(508,291+30*ramp(.36,.86),1.68,ramp(.98,.32));
        light(508,181,160,"#9128e8",.6*a);
        const thread=u=>[82+426*u,267-86*u-58*sin(pi*u)+4*sin(25*u+32*t)];
        strip(thread,u=>12*(1-u)+3,"#090711",a);
        strip(thread,u=>4*(1-u)+1,violet,a);
        light(82,267,74,"#a03dff",a);
        star(82,267,14,violet,a);
        for (const d of [-1,1]) {
            strip(u=>[508+d*(68-53*rise)*sin(pi*u),181-145*rise*u+36*sin(tau*u)*d],
                u=>sin(pi*u)*6,violet,a);
        }
        at(508,181-145*rise,1,0,()=>{
            c.globalAlpha*=a;
            light(0,0,64,violet,.68);
            strip(u=>[10*sin(u*tau),-17+u*93],u=>26*sin(pi*pow(u,.5))*(1-u),blue);
            oval(0,-15,11,15,ivory); star(0,-14,9,ivory);
        });
        burst(508,181,t-.34,violet);
    } else if (slug==="moon-ray") {
        const a=ramp(.02,.23)*ramp(1.08,.41);
        light(420,59,157,blue,.48); oval(420,59,37,37,"#e2f5ff");
        oval(434,48,33,33,"#263449");
        for (const j of [-1,1,0]) {
            const x=420+228*j,y=j?240:298,s=j?1:1.27;
            enemy(x,y,s);
            const ray=u=>[x-17+90*(1-u),y*u];
            strip(ray,u=>10+38*u,"#829fff",.31*a);
            strip(ray,u=>3+17*u,blue,.58*a);
            strip(ray,u=>1+3*u,ivory,.82*a);
            light(x,y,130,blue,.58*a,.32);
            oval(x,y,84*s,15*s,blue,a,2);
            strip(u=>[x-74*s*cos(pi*u),y+11*s*sin(pi*u)],u=>7*sin(pi*u),ivory,a);
            burst(x,y-48*s,t-.25,blue,14);
        }
    }
    c.restore();
}
