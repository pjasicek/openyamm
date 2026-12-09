if(parent!==window){
  const resize=()=>parent.postMessage({height:document.body.getBoundingClientRect().height, map:new URLSearchParams(location.search).get("map") || "world"},'*');
  new ResizeObserver(resize).observe(document.body);
  window.addEventListener('load',resize);
}
