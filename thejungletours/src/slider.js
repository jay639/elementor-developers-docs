(function(){
  document.querySelectorAll('.slider').forEach(function(s){
    var t=s.querySelector('.track'),hold=false;
    function step(d){
      var w=t.firstElementChild.getBoundingClientRect().width+16,max=t.scrollWidth-t.clientWidth;
      var x=d>0&&t.scrollLeft>=max-4?0:d<0&&t.scrollLeft<=4?max:t.scrollLeft+d*w;
      t.scrollTo({left:x,behavior:'smooth'});
    }
    s.querySelector('.prev').onclick=function(){step(-1)};
    s.querySelector('.next').onclick=function(){step(1)};
    ['mouseenter','focusin','touchstart'].forEach(function(e){s.addEventListener(e,function(){hold=true},{passive:true})});
    ['mouseleave','focusout','touchend'].forEach(function(e){s.addEventListener(e,function(){hold=false},{passive:true})});
    if(!matchMedia('(prefers-reduced-motion: reduce)').matches)setInterval(function(){if(!hold&&t.clientWidth)step(1)},3500);
  });
})();
