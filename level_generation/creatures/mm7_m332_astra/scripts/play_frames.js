      const views=clip==='Standing' && speed===1 ? ['front','quarter','right','rear','back','front'] : null;
      // Sample at the end of real animation frames. Polling over the debug
      // socket can miss most of the half-second Hit when rendering in software.
      const frames=await evaluate(`new Promise(resolve=>{
        const views=${JSON.stringify(views)}, shots=[];
        function turn(i){
          if (views) document.querySelector('[data-view='+views[i]+']').click();
        }
        turn(0);
        document.getElementById('play').click();
        function sample(){
          const s=window.reviewState, i=shots.length;
          const target=s.clip==='Hit' ? s.duration*i/5 : s.duration*(i+.35)/6;
          if(i<6 && s.time_seconds>=target-.000001) {
            shots.push({time:s.time_seconds,view:s.view,clip:s.clip,model:s.model_id,
              png:document.querySelector('#model').toDataURL('image/png').split(',')[1]});
            if(i<5) turn(i+1);
          }
          if(shots.length===6 && s.time_seconds>=s.duration-.00001) resolve(shots);
          else requestAnimationFrame(sample);
        }
        requestAnimationFrame(sample);
      })`);
      for(const [i,state] of frames.entries()) {
        if(state.clip!==clip || state.model!=='m332_a3_lod0' || (views && views[i]!==state.view))
          throw Error(JSON.stringify({...state,png:undefined}));
        state.file=`${clip}-${speed}-${i}.png`;
        await writeFile(`${output}/${state.file}`,Buffer.from(state.png,'base64'));
        delete state.png;
      }
      if(new Set(frames.map(f=>f.time)).size<5)throw Error('Insufficient playback samples '+clip);
      console.log(clip,speed,frames.map(f=>f.time));
